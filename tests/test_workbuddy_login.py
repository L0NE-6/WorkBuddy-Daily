import base64
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "workbuddy_login", ROOT / "workbuddy_login.py"
)
LOGIN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LOGIN)


def make_jwt(typ, issuer="https://copilot.tencent.com/auth/realms/copilot"):
    def enc(value):
        raw = json.dumps(value, separators=(",", ":")).encode()
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    return "%s.%s.sig" % (
        enc({"alg": "HS512", "typ": "JWT"}),
        enc({
            "typ": typ,
            "iss": issuer,
            "sub": "uid-test",
            "preferred_username": "13800000000",
            "exp": 2_000_000_000,
        }),
    )


class LoginTokenValidationTests(unittest.TestCase):
    def test_valid_cn_tokens_pass_structure_check(self):
        at = make_jwt("Bearer")
        rt = make_jwt("Offline")
        self.assertEqual([], LOGIN.validate_credentials(at, rt))
        self.assertTrue(LOGIN._token_report(at)["jwt"])
        self.assertEqual("Bearer", LOGIN._token_report(at)["typ"])
        self.assertEqual("Offline", LOGIN._token_report(rt)["typ"])

    def test_opaque_refresh_token_is_rejected_before_output(self):
        errors = LOGIN.validate_credentials(make_jwt("Bearer"), "x" * 2713)
        self.assertTrue(any("RT" in row and "2713" in row for row in errors))

    def test_swapped_at_rt_are_rejected(self):
        errors = LOGIN.validate_credentials(
            make_jwt("Offline"),
            make_jwt("Bearer"),
        )
        self.assertTrue(any("AT 的 typ=Offline" in row for row in errors))
        self.assertTrue(any("RT 的 typ=Bearer" in row for row in errors))

    def test_verify_returns_rotated_tokens(self):
        at = make_jwt("Bearer")
        rt = make_jwt("Offline")
        new_at = make_jwt("Bearer")
        new_rt = make_jwt("Offline")

        class Response:
            def json(self):
                return {
                    "code": 0,
                    "data": {
                        "accessToken": new_at,
                        "refreshToken": new_rt,
                    },
                }

        with mock.patch.object(LOGIN.requests, "post", return_value=Response()) as post:
            ok, got_at, got_rt = LOGIN.verify_rt(rt, at)

        self.assertTrue(ok)
        self.assertEqual(new_at, got_at)
        self.assertEqual(new_rt, got_rt)
        headers = post.call_args.kwargs["headers"]
        self.assertEqual("Bearer " + at, headers["Authorization"])
        self.assertEqual("uid-test", headers["X-User-Id"])


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def json(self):
        return self.payload


class SendSmsRateLimitTests(unittest.TestCase):
    def test_12155_explains_egress_ip_limit_and_points_to_browser(self):
        resp = FakeResponse(
            {"code": 12155, "msg": "12155:验证码请求频繁，请稍后再试"},
            status_code=429,
        )
        buf = io.StringIO()
        with mock.patch.object(LOGIN.requests, "post", return_value=resp), \
                mock.patch.object(LOGIN.time, "sleep") as sleep, \
                contextlib.redirect_stdout(buf):
            ok, msg = LOGIN.send_sms("13800000000", retry=0)
        out = buf.getvalue()
        self.assertFalse(ok)
        self.assertIn("12155", msg)
        self.assertIn("出口 IP", out)
        self.assertIn("不是这个手机号", out)
        self.assertIn("--browser", out)
        self.assertIn("HTTP 429", out)
        sleep.assert_not_called()

    def test_12155_waits_and_retries_then_succeeds(self):
        limited = FakeResponse(
            {"code": 12155, "msg": "12155:验证码请求频繁，请稍后再试"},
            status_code=429,
        )
        ok_resp = FakeResponse({"code": 0, "data": {"expires_in": 300}})
        buf = io.StringIO()
        with mock.patch.object(LOGIN.requests, "post", side_effect=[limited, ok_resp]) as post, \
                mock.patch.object(LOGIN.time, "sleep") as sleep, \
                contextlib.redirect_stdout(buf):
            ok, msg = LOGIN.send_sms("13800000000", retry=1, retry_wait=60)
        self.assertTrue(ok)
        self.assertEqual("", msg)
        self.assertEqual(2, post.call_count)
        sleep.assert_called_once_with(60)
        self.assertIn("等待 60 秒后自动重试", buf.getvalue())

    def test_http_429_without_12155_is_still_treated_as_rate_limit(self):
        resp = FakeResponse({"code": 999, "msg": "Too Many Requests"}, status_code=429)
        buf = io.StringIO()
        with mock.patch.object(LOGIN.requests, "post", return_value=resp), \
                mock.patch.object(LOGIN.time, "sleep") as sleep, \
                contextlib.redirect_stdout(buf):
            ok, _ = LOGIN.send_sms("13800000000", retry=0)
        self.assertFalse(ok)
        self.assertIn("出口 IP", buf.getvalue())
        sleep.assert_not_called()

    def test_keycloak_400_still_reports_phone_format_hint(self):
        resp = FakeResponse(
            {"code": 10000, "msg": "10000:keycloak SPI returned status=400: "},
            status_code=500,
        )
        buf = io.StringIO()
        with mock.patch.object(LOGIN.requests, "post", return_value=resp), \
                contextlib.redirect_stdout(buf):
            ok, _ = LOGIN.send_sms("13800000000", retry=0)
        self.assertFalse(ok)
        self.assertIn("手机号可能格式有误", buf.getvalue())


class BrowserLoginTests(unittest.TestCase):
    def _state_resp(self):
        return FakeResponse({
            "code": 0,
            "data": {
                "state": "st-123",
                "authUrl": "https://www.workbuddy.cn/login?platform=workbuddy&state=st-123",
            },
        })

    def test_browser_login_polls_pending_then_saves_tokens(self):
        at = make_jwt("Bearer")
        rt = make_jwt("Offline")
        phone = LOGIN._jwt(at)["preferred_username"]
        pending = FakeResponse({"code": 11217, "msg": "login ing..."})
        done = FakeResponse({
            "code": 0,
            "data": {"accessToken": at, "refreshToken": rt},
        })
        with tempfile.TemporaryDirectory() as tmp:
            result_file = os.path.join(tmp, "wb_login_result.json")
            buf = io.StringIO()
            with mock.patch.object(LOGIN.requests, "post", return_value=self._state_resp()) as post, \
                    mock.patch.object(LOGIN.requests, "get", side_effect=[pending, done]) as get, \
                    mock.patch.object(LOGIN.time, "sleep") as sleep, \
                    mock.patch.object(LOGIN, "RESULT_FILE", result_file), \
                    contextlib.redirect_stdout(buf):
                rc = LOGIN.browser_login(no_open=True, timeout_s=5)
            self.assertEqual(0, rc)
            self.assertEqual(2, get.call_count)
            self.assertEqual(1, sleep.call_count)
            self.assertIn("state=st-123", get.call_args_list[0].args[0])
            self.assertTrue(
                get.call_args_list[0].args[0].startswith(
                    "https://www.workbuddy.cn/v2/plugin/auth/token?state=st-123"
                )
            )
            self.assertEqual("true", get.call_args_list[0].kwargs["headers"]["X-No-Authorization"])
            self.assertEqual(LOGIN.AUTH_STATE_URL, post.call_args.args[0])
            saved = json.load(open(result_file, encoding="utf-8"))
            self.assertEqual(1, len(saved))
            self.assertEqual("browser", saved[0]["method"])
            self.assertEqual(at, saved[0]["access_token"])
            self.assertEqual(rt, saved[0]["refresh_token"])
            self.assertEqual("%s:%s:%s" % (phone, at, rt), saved[0]["env_line"])
            out = buf.getvalue()
            self.assertIn("已生成授权链接", out)
            self.assertIn("已获取令牌", out)
            self.assertIn("校验凭据结构", out)

    def test_browser_login_rejects_invalid_token_before_writing(self):
        at = make_jwt("Bearer")
        done = FakeResponse({
            "code": 0,
            "data": {"accessToken": at, "refreshToken": "x" * 2713},
        })
        with tempfile.TemporaryDirectory() as tmp:
            result_file = os.path.join(tmp, "wb_login_result.json")
            buf = io.StringIO()
            with mock.patch.object(LOGIN.requests, "post", return_value=self._state_resp()), \
                    mock.patch.object(LOGIN.requests, "get", return_value=done), \
                    mock.patch.object(LOGIN.time, "sleep"), \
                    mock.patch.object(LOGIN, "RESULT_FILE", result_file), \
                    contextlib.redirect_stdout(buf):
                rc = LOGIN.browser_login(no_open=True, timeout_s=5)
            self.assertEqual(1, rc)
            self.assertFalse(os.path.exists(result_file))
            self.assertIn("未生成环境变量行", buf.getvalue())

    def test_browser_login_state_failure_returns_1(self):
        resp = FakeResponse({"code": 500, "msg": "服务暂时不可用"})
        buf = io.StringIO()
        with mock.patch.object(LOGIN.requests, "post", return_value=resp), \
                contextlib.redirect_stdout(buf):
            rc = LOGIN.browser_login(no_open=True, timeout_s=5)
        self.assertEqual(1, rc)
        self.assertIn("申请授权会话失败", buf.getvalue())

    def test_poll_raises_on_non_pending_business_error(self):
        resp = FakeResponse({"code": 12153, "msg": "token format error"})
        with mock.patch.object(LOGIN.requests, "get", return_value=resp), \
                mock.patch.object(LOGIN.time, "sleep"):
            with self.assertRaises(RuntimeError):
                LOGIN.poll_browser_token("st-123", timeout_s=5)


if __name__ == "__main__":
    unittest.main()
