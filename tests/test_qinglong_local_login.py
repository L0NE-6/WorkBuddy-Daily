import base64
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from test_workbuddy_core import jwt_token, load_functions

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "qinglong_local_login", ROOT / "qinglong_local_login.py"
)
QL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(QL)


def make_jwt(typ, sub="uid-test", iat=1_000_000_000):
    def enc(value):
        raw = json.dumps(value, separators=(",", ":")).encode()
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    return "%s.%s.sig" % (
        enc({"alg": "HS512", "typ": "JWT"}),
        enc({
            "typ": typ,
            "iss": "https://copilot.tencent.com/auth/realms/copilot",
            "sub": sub,
            "preferred_username": "13800138000",
            "exp": 4_000_000_000,
            "iat": iat,
        }),
    )


class FakeResp:
    def __init__(self, payload):
        self.payload = payload
        self.status_code = 200

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self):
        self.puts = []
        self.posts = []

    def put(self, url, **kwargs):
        self.puts.append((url, kwargs))
        return FakeResp({"code": 200})

    def post(self, url, **kwargs):
        self.posts.append((url, kwargs))
        return FakeResp({"code": 200})


class MaskTests(unittest.TestCase):
    def test_mask_tail_zero_does_not_leak_full_string(self):
        secret = "this-is-a-very-long-error-message-with-sensitive-data"
        out = QL.mask(secret, 6, 0)
        self.assertNotIn(secret, out)
        self.assertTrue(out.startswith(secret[:6]))

    def test_mask_phone(self):
        self.assertEqual("138******00", QL.mask_phone("13800138000"))


class ParseEnvValueTests(unittest.TestCase):
    def test_supports_at_and_newline_separators(self):
        raw = "acctA:a1:r1@acctB:a2:r2\nacctC:a3:r3"
        items = QL._parse_env_value(raw)
        self.assertEqual(3, len(items))
        self.assertEqual("acctA:a1:r1", items[0])
        self.assertEqual("acctB:a2:r2", items[1])
        self.assertEqual("acctC:a3:r3", items[2])

    def test_supports_qinglong_ampersand_join(self):
        raw = "acctA:a1:r1&acctB:a2:r2"
        self.assertEqual(
            ["acctA:a1:r1", "acctB:a2:r2"],
            QL._parse_env_value(raw),
        )

    def test_main_parser_also_accepts_qinglong_ampersand_join(self):
        parse = load_functions("_parse_env_tokens")["_parse_env_tokens"]
        rows = parse("acctA:a1:r1&acctB:a2:r2")
        self.assertEqual(
            [("acctA", "a1", "r1"), ("acctB", "a2", "r2")],
            rows,
        )


class MergePanelEnvTests(unittest.TestCase):
    def test_delete_only_target_phone_keeps_at_separated_others(self):
        s = FakeSession()
        envs = [{"id": 1, "name": "WORKBUDDY_REFRESH_TOKEN", "status": 0,
                 "value": "acctA:a1:r1@acctB:a2:r2"}]
        with mock.patch.object(QL, "_cleanup_cred_file"), mock.patch.object(QL, "log"):
            ok = QL._merge_panel_env(s, "http://127.0.0.1:5700", envs,
                                     "acctA:newA:newR", "5700")
        self.assertTrue(ok)
        self.assertEqual(1, len(s.puts))
        lines = QL._parse_env_value(s.puts[0][1]["json"]["value"])
        self.assertEqual(2, len(lines))
        self.assertIn("acctA:newA:newR", lines)
        self.assertIn("acctB:a2:r2", lines)
        self.assertNotIn("acctA:a1:r1", lines)

    def test_disabled_variable_is_not_written(self):
        s = FakeSession()
        envs = [{"id": 1, "name": "WORKBUDDY_REFRESH_TOKEN", "status": 1,
                 "value": "acctA:a1:r1"}]
        with mock.patch.object(QL, "_cleanup_cred_file"), mock.patch.object(QL, "log"):
            ok = QL._merge_panel_env(s, "http://127.0.0.1:5700", envs,
                                     "acctB:a2:r2", "5700")
        self.assertFalse(ok)
        self.assertEqual(0, len(s.puts))

    def test_multiple_active_vars_append_new_value_only_once(self):
        s = FakeSession()
        envs = [
            {"id": 1, "name": "WORKBUDDY_REFRESH_TOKEN", "status": 0,
             "value": "acctA:a1:r1"},
            {"id": 2, "name": "WORKBUDDY_REFRESH_TOKEN", "status": 0,
             "value": "acctB:a2:r2"},
        ]
        with mock.patch.object(QL, "_cleanup_cred_file"), mock.patch.object(QL, "log"):
            ok = QL._merge_panel_env(s, "http://127.0.0.1:5700", envs,
                                     "acctA:newA:newR", "5700")
        self.assertTrue(ok)
        self.assertEqual(2, len(s.puts))
        first = QL._parse_env_value(s.puts[0][1]["json"]["value"])
        self.assertEqual(["acctA:newA:newR"], first)
        second = QL._parse_env_value(s.puts[1][1]["json"]["value"])
        self.assertEqual(["acctB:a2:r2"], second)

    def test_partial_active_var_failure_keeps_credential_file(self):
        class PartialSession(FakeSession):
            def put(self, url, **kwargs):
                self.puts.append((url, kwargs))
                return FakeResp({"code": 200 if len(self.puts) == 1 else 500})

        s = PartialSession()
        envs = [
            {"id": 1, "name": "WORKBUDDY_REFRESH_TOKEN", "status": 0,
             "value": "acctA:a1:r1"},
            {"id": 2, "name": "WORKBUDDY_REFRESH_TOKEN", "status": 0,
             "value": "acctB:a2:r2"},
        ]
        with mock.patch.object(QL, "_cleanup_cred_file") as cleanup:
            with mock.patch.object(QL, "log"):
                ok = QL._merge_panel_env(s, "http://127.0.0.1:5700", envs,
                                         "acctA:newA:newR", "5700")
        self.assertFalse(ok)
        cleanup.assert_not_called()

    def test_panel_auth_uses_session_without_proxy(self):
        class Session:
            def __init__(self):
                self.trust_env = True
                self.headers = {}
                self.urls = []

            def get(self, url, **kwargs):
                self.urls.append(url)
                if url.endswith("/open/auth/token"):
                    return FakeResp({"code": 200, "data": {"token": "panel-token"}})
                return FakeResp({"code": 200, "data": []})

        session = Session()
        with mock.patch.dict(os.environ, {
            "QL_CLIENT_ID": "cid",
            "QL_CLIENT_SECRET": "secret",
        }):
            with mock.patch.object(QL.requests, "Session", return_value=session):
                with mock.patch.object(QL, "_merge_panel_env", return_value=True):
                    ok = QL.try_update_panel_env("acct:at:rt")
        self.assertTrue(ok)
        self.assertFalse(session.trust_env)
        self.assertTrue(session.urls[0].endswith("/open/auth/token"))
        self.assertTrue(session.urls[1].endswith("/open/envs"))


class CleanupTests(unittest.TestCase):
    def test_cleanup_reports_error_instead_of_silent_pass(self):
        with mock.patch.object(QL, "CRED_FILE", "/nonexistent/path/wb_credential.txt"):
            with mock.patch.object(QL, "log") as mlog:
                ok = QL._cleanup_cred_file()
        self.assertFalse(ok)
        self.assertTrue(any("删除本地凭据文件失败" in str(c) for c in mlog.call_args_list))


class CmdLoginTests(unittest.TestCase):
    def test_login_writes_credential_file_with_0600(self):
        at = make_jwt("Bearer")
        rt = make_jwt("Offline")
        login_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": rt}})
        refresh_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": rt}})
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "wb_credential.txt"
            with mock.patch.object(QL, "CRED_FILE", str(cred)):
                with mock.patch.object(QL.requests, "post", side_effect=[login_resp, refresh_resp]):
                    with mock.patch.object(QL, "try_update_panel_env", return_value=False):
                        with contextlib.redirect_stdout(io.StringIO()):
                            code = QL.cmd_login("13800138000", "123456")
            self.assertEqual(0, code)
            self.assertTrue(cred.exists())
            if os.name != "nt":  # Windows 无 0600 语义
                self.assertEqual(0o600, os.stat(cred).st_mode & 0o777)

    def test_login_tightens_existing_credential_file_permissions(self):
        if os.name == "nt":
            self.skipTest("Windows 无 POSIX 权限语义")
        at = make_jwt("Bearer")
        rt = make_jwt("Offline")
        login_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": rt}})
        refresh_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": rt}})
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "wb_credential.txt"
            cred.write_text("old\n", encoding="utf-8")
            os.chmod(cred, 0o644)
            with mock.patch.object(QL, "CRED_FILE", str(cred)):
                with mock.patch.object(QL.requests, "post", side_effect=[login_resp, refresh_resp]):
                    with mock.patch.object(QL, "try_update_panel_env", return_value=False):
                        with contextlib.redirect_stdout(io.StringIO()):
                            code = QL.cmd_login("13800138000", "123456")
            self.assertEqual(0, code)
            self.assertEqual(0o600, os.stat(cred).st_mode & 0o777)

    def test_login_rejects_token_with_missing_iss(self):
        at = make_jwt("Bearer")
        bad_rt = jwt_token({"sub": "uid-test", "typ": "Offline", "exp": 4_000_000_000})
        login_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": bad_rt}})
        with mock.patch.object(QL.requests, "post", return_value=login_resp):
            with contextlib.redirect_stdout(io.StringIO()):
                code = QL.cmd_login("13800138000", "123456")
        self.assertEqual(1, code)

    def test_login_refresh_failure_does_not_write_or_update_panel(self):
        at = make_jwt("Bearer")
        rt = make_jwt("Offline")
        login_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": rt}})
        refresh_resp = FakeResp({"code": 401, "message": "revoked"})
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "wb_credential.txt"
            with mock.patch.object(QL, "CRED_FILE", str(cred)):
                with mock.patch.object(QL.requests, "post", side_effect=[login_resp, refresh_resp]):
                    with mock.patch.object(QL, "try_update_panel_env") as update:
                        with contextlib.redirect_stdout(io.StringIO()):
                            code = QL.cmd_login("13800138000", "123456")
            self.assertEqual(1, code)
            self.assertFalse(cred.exists())
            update.assert_not_called()

    def test_login_uses_rotated_tokens_after_refresh(self):
        at = make_jwt("Bearer", iat=1_000_000_000)
        rt = make_jwt("Offline", iat=1_000_000_000)
        new_at = make_jwt("Bearer", iat=1_000_000_100)
        new_rt = make_jwt("Offline", iat=1_000_000_100)
        login_resp = FakeResp({"code": 0, "data": {"accessToken": at, "refreshToken": rt}})
        refresh_resp = FakeResp({
            "code": 0,
            "data": {"accessToken": new_at, "refreshToken": new_rt},
        })
        captured = []
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "wb_credential.txt"
            with mock.patch.object(QL, "CRED_FILE", str(cred)):
                with mock.patch.object(QL.requests, "post", side_effect=[login_resp, refresh_resp]):
                    with mock.patch.object(
                        QL, "try_update_panel_env",
                        side_effect=lambda value: captured.append(value) or False,
                    ):
                        with contextlib.redirect_stdout(io.StringIO()):
                            code = QL.cmd_login("13800138000", "123456")
            self.assertEqual(0, code)
            self.assertEqual(["13800138000:%s:%s" % (new_at, new_rt)], captured)


class PhoneInputTests(unittest.TestCase):
    def test_read_phone_from_env(self):
        with mock.patch.dict(os.environ, {"WORKBUDDY_PHONE": "13800138000"}):
            self.assertEqual("13800138000", QL._read_phone())

    def test_read_phone_empty_when_not_set(self):
        with mock.patch.dict(os.environ, {"WORKBUDDY_PHONE": ""}):
            self.assertEqual("", QL._read_phone())


class TokenPoolOverwriteTests(unittest.TestCase):
    def test_auto_refresh_overwrites_stale_rt_for_same_identity(self):
        def tok(sub, typ, iat):
            return jwt_token({"sub": sub, "typ": typ,
                              "iss": "https://copilot.tencent.com/auth/realms/copilot",
                              "iat": iat, "exp": 4_000_000_000})

        old_rt = tok("uid-1", "Offline", 1000)
        old_at = tok("uid-1", "Bearer", 1000)
        new_rt = tok("uid-1", "Offline", 2000)
        new_at = tok("uid-1", "Bearer", 2000)
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "tokens.json"
            path.write_text(json.dumps({
                "phone1": {"access_token": old_at, "refresh_token": old_rt,
                           "updated": "2099-01-01 00:00"}
            }), encoding="utf-8")
            rebuild = mock.Mock()
            module = load_functions(
                "auto_refresh", "_account_identity", "_token_issued_at", "_jwt_claims",
                os=os, json=json, base64=base64, time=time, REFRESH_STORE=str(path),
                _parse_env_tokens=lambda raw: [("phone1", new_at, new_rt)],
                _token_user=lambda at: "phone1",
                _rebuild_token_file=rebuild, refresh_one=mock.Mock())
            with mock.patch.dict(os.environ, {"WORKBUDDY_REFRESH_TOKEN": "phone1:at:rt"}):
                with contextlib.redirect_stdout(io.StringIO()):
                    module["auto_refresh"]()
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(new_rt, saved["phone1"]["refresh_token"])
            rebuild.assert_called_once()

    def test_auto_refresh_keeps_newer_rotated_rt_when_env_is_older(self):
        def tok(sub, typ, iat):
            return jwt_token({"sub": sub, "typ": typ,
                              "iss": "https://copilot.tencent.com/auth/realms/copilot",
                              "iat": iat, "exp": 4_000_000_000})

        new_rotated_rt = tok("uid-1", "Offline", 3000)
        new_rotated_at = tok("uid-1", "Bearer", 3000)
        old_env_rt = tok("uid-1", "Offline", 1000)
        old_env_at = tok("uid-1", "Bearer", 1000)
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "tokens.json"
            path.write_text(json.dumps({
                "phone1": {"access_token": new_rotated_at, "refresh_token": new_rotated_rt,
                           "updated": "2099-01-01 00:00"}
            }), encoding="utf-8")
            module = load_functions(
                "auto_refresh", "_account_identity", "_token_issued_at", "_jwt_claims",
                os=os, json=json, base64=base64, time=time, REFRESH_STORE=str(path),
                _parse_env_tokens=lambda raw: [("phone1", old_env_at, old_env_rt)],
                _token_user=lambda at: "phone1",
                _rebuild_token_file=mock.Mock(), refresh_one=mock.Mock())
            with mock.patch.dict(os.environ, {"WORKBUDDY_REFRESH_TOKEN": "phone1:at:rt"}):
                with contextlib.redirect_stdout(io.StringIO()):
                    module["auto_refresh"]()
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(new_rotated_rt, saved["phone1"]["refresh_token"])


class CmdSendRateLimitTests(unittest.TestCase):
    def test_12155_hint_mentions_egress_ip_and_browser_login(self):
        resp = FakeResp({"code": 12155, "msg": "12155:验证码请求频繁，请稍后再试"})
        resp.status_code = 429
        buf = io.StringIO()
        with mock.patch.object(QL.requests, "post", return_value=resp), \
                contextlib.redirect_stdout(buf):
            rc = QL.cmd_send("13800138000")
        out = buf.getvalue()
        self.assertEqual(1, rc)
        self.assertIn("出口 IP", out)
        self.assertIn("12155", out)
        self.assertIn("--browser", out)
        self.assertNotIn("13800138000", out)


if __name__ == "__main__":
    unittest.main()
