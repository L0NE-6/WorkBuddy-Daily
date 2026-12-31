#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔐 WorkBuddy 登录工具 (v2.2 · 插件接口版：短信 / 浏览器授权)
════════════════════════════════════════════════════════════════
输入手机号 → 自动发送验证码 → 输入收到的验证码 → 直接拿到 AT + RT
短信被出口 IP 限流（12155）时，改用浏览器授权登录，不发短信。

用法:
  python workbuddy_login.py                    # 交互式短信登录
  python workbuddy_login.py <手机号>            # 指定手机号
  python workbuddy_login.py <手机号> 123456     # 指定手机号和验证码
  python workbuddy_login.py --browser          # 浏览器授权登录（不发短信）
  python workbuddy_login.py --verify           # 登录后用 RT 试刷新一次，验证可用性

输出格式（可直接用于 WORKBUDDY_REFRESH_TOKEN 环境变量）:
  手机号:AT:RT

说明:
  · 短信登录走官方插件登录接口 /v2/plugin/login/*，由服务端直接下发 accessToken / refreshToken。
  · 浏览器登录走官方插件设备授权：POST /v2/plugin/auth/state?platform=workbuddy → 打开 authUrl →
    轮询 GET /v2/plugin/auth/token?state=...；不经过短信接口，不受短信出口 IP 限流影响。
  · 12155 是出口 IP 限流（HTTP 429）：服务端在手机号校验之前就按来源 IP 拒绝，
    不是这个手机号最近发过验证码。共享出口（代理/VPN、公司/校园网 NAT、GitHub Actions）
    上其他人请求过验证码，也会占用同一个 IP 配额。
  · 输出前校验 AT/RT 结构；RT 不是合法 JWT 时拒绝生成环境变量行，避免把坏凭据带进主脚本。
  · 仅依赖 requests。
"""
import sys, os, json, time, base64, datetime
import requests

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
try:
    from requests.packages.urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
except Exception:
    pass

BASE = "https://www.workbuddy.cn"
SEND_SMS_URL = BASE + "/v2/plugin/login/send-sms"
LOGIN_URL = BASE + "/v2/plugin/login/token"
REFRESH_URL = "https://copilot.tencent.com/v2/plugin/auth/token/refresh"
AUTH_STATE_URL = BASE + "/v2/plugin/auth/state?platform=workbuddy"
AUTH_TOKEN_URL = BASE + "/v2/plugin/auth/token"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/138.0.7204.251 Safari/537.36")
RESULT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wb_login_result.json")

RATE_LIMIT_CODE = 12155
PENDING_CODE = 11217


def _headers():
    return {"Content-Type": "application/json", "Accept": "application/json, text/plain, */*",
            "Origin": BASE, "Referer": BASE + "/", "User-Agent": UA}


def _anon_headers():
    """插件匿名请求头：浏览器授权流程不带任何既有凭证。"""
    h = _headers()
    h.update({
        "X-Domain": "www.workbuddy.cn",
        "X-No-Authorization": "true",
        "X-No-User-Id": "true",
        "X-No-Enterprise-Id": "true",
        "X-No-Department-Info": "true",
    })
    return h


def _is_rate_limited(code, msg, status=0):
    """判断是否为出口 IP 限流（12155 / HTTP 429）。"""
    text = str(msg or "")
    low = text.lower()
    return (str(code) == str(RATE_LIMIT_CODE)
            or str(RATE_LIMIT_CODE) in text
            or int(status or 0) == 429
            or "验证码请求频繁" in text
            or "too many" in low
            or "frequent" in low
            or "rate limit" in low)


def send_sms(phone, retry=0, retry_wait=60):
    """发送短信验证码。返回 (ok, 提示信息)

    12155 / HTTP 429 = 出口 IP 限流（不是该手机号发送次数超限）：
    服务端在手机号校验之前就按来源 IP 拒绝。可传 retry / retry_wait 做有限次等待重试。
    """
    attempts = max(0, int(retry or 0)) + 1
    msg = ""
    for attempt in range(1, attempts + 1):
        print("[2/5] 发送短信验证码到 %s ..." % phone)
        try:
            r = requests.post(SEND_SMS_URL, headers=_headers(), json={"phone": phone},
                              timeout=20, verify=False)
            status = int(getattr(r, "status_code", 0) or 0)
            d = r.json()
        except Exception as e:
            print("  ⚠️ 发送请求异常: %s" % str(e)[:80])
            return False, str(e)[:80]
        if not isinstance(d, dict):
            print("  ❌ 发送失败: 响应格式异常")
            return False, "响应格式异常"
        if d.get("code") == 0:
            exp = (d.get("data") or {}).get("expires_in", 300)
            print("  ✅ 验证码已发送 (有效期 %s 秒)" % exp)
            return True, ""
        msg = d.get("msg", "未知错误")
        print("  ❌ 发送失败: %s%s" % (msg, " (HTTP %d)" % status if status and status != 200 else ""))
        low = str(msg).lower()
        if _is_rate_limited(d.get("code"), msg, status):
            print("  💡 12155 是出口 IP 限流（HTTP 429），不是这个手机号发送次数超限：")
            print("     服务端在手机号校验之前就按来源 IP 拒绝；共享出口（代理/VPN、公司/校园网 NAT、")
            print("     GitHub Actions 共享 IP）上其他人请求过验证码，也会占用同一个 IP 配额。")
            print("  💡 处理：关掉代理/VPN 或换网络（手机热点）后重试；或等 60 秒以上，别连续点。")
            print("  💡 不想发短信：python workbuddy_login.py --browser（浏览器授权/扫码登录，不受短信限流影响）")
            if attempt < attempts:
                wait = max(0, int(retry_wait or 0))
                print("  ⏳ 等待 %d 秒后自动重试（剩余 %d 次，Ctrl+C 可取消）..."
                      % (wait, attempts - attempt))
                time.sleep(wait)
                continue
            return False, msg
        if "keycloak spi" in low or status == 400:
            print("  💡 手机号可能格式有误，或该号码暂不支持短信登录")
        return False, msg
    return False, msg


def start_browser_login():
    """申请浏览器授权会话，返回 {state, authUrl}；失败返回 None。"""
    print("[1/5] 申请浏览器授权会话...")
    try:
        r = requests.post(AUTH_STATE_URL, headers=_anon_headers(), json={},
                          timeout=25, verify=False)
        d = r.json()
    except Exception as e:
        print("  ❌ 申请授权会话异常: %s" % str(e)[:100])
        return None
    data = d.get("data") if isinstance(d, dict) else None
    if (not isinstance(d, dict) or d.get("code") != 0 or not isinstance(data, dict)
            or not data.get("state") or not data.get("authUrl")):
        msg = d.get("msg") if isinstance(d, dict) else "响应格式异常"
        print("  ❌ 申请授权会话失败: %s" % str(msg)[:120])
        return None
    print("  ✅ 已生成授权链接")
    return data


def poll_browser_token(state, timeout_s=300, interval=2.0, on_tick=None):
    """轮询浏览器授权结果；返回含 accessToken / refreshToken 的字典。"""
    url = AUTH_TOKEN_URL + "?state=" + str(state)
    deadline = time.time() + max(1, int(timeout_s or 300))
    while time.time() < deadline:
        try:
            r = requests.get(url, headers=_anon_headers(), timeout=20, verify=False)
            d = r.json()
        except Exception:
            time.sleep(interval)
            continue
        data = d.get("data") if isinstance(d, dict) else None
        if isinstance(data, dict):
            at = data.get("accessToken") or data.get("access_token") or ""
            rt = data.get("refreshToken") or data.get("refresh_token") or ""
            if at:
                return {"accessToken": at, "refreshToken": rt, "raw": data}
        code = d.get("code") if isinstance(d, dict) else None
        if code not in (PENDING_CODE, 0, None):
            msg = str(d.get("msg") or "")[:120]
            if msg and "login ing" not in msg.lower():
                raise RuntimeError("轮询失败：%s" % msg)
        if on_tick:
            on_tick()
        time.sleep(interval)
    raise TimeoutError("等待浏览器登录超时（%d 秒）。请重新运行并尽快完成登录。" % timeout_s)


def browser_login(no_open=False, timeout_s=300, phone="", do_verify=False):
    """浏览器授权登录（不发短信）。返回进程退出码。"""
    started = start_browser_login()
    if not started:
        return 1
    state = started["state"]
    auth_url = started["authUrl"]
    print("[2/5] 请在浏览器完成登录（不发短信；可直接微信扫码，页面内短信由官方处理）...")
    print("  👉 打开链接: %s" % auth_url)
    if not no_open:
        try:
            import webbrowser
            webbrowser.open(auth_url, new=2)
            print("  （已尝试自动打开浏览器）")
        except Exception:
            pass

    print("  ⏳ 等待授权", end="", flush=True)

    def tick():
        sys.stdout.write(".")
        sys.stdout.flush()

    try:
        auth = poll_browser_token(state, timeout_s, on_tick=tick)
    except Exception as e:
        print("\n  ❌ %s" % str(e)[:160])
        return 1
    print("\n  ✅ 已获取令牌")
    print("[3/5] 解析凭据...")
    at = auth["accessToken"]
    rt = auth.get("refreshToken") or ""
    if not rt:
        print("  ❌ 授权响应缺少 refreshToken")
        return 1
    if not phone:
        phone = str(_jwt(at).get("preferred_username") or "browser")
    return finish_login(phone, at, rt, do_verify=do_verify, method="browser")


def login(phone, sms_code):
    """用手机号+验证码登录，返回 dict 或 None"""
    print("[3/5] 提交登录...")
    try:
        r = requests.post(LOGIN_URL, headers=_headers(),
                          json={"login_method": "phone", "phone": phone, "sms_code": sms_code},
                          timeout=30, verify=False)
        d = r.json()
    except Exception as e:
        print("  ❌ 登录请求异常: %s" % str(e)[:80])
        return None
    if d.get("code") != 0:
        msg = d.get("msg", "未知错误")
        print("  ❌ 登录失败: %s" % msg)
        low = str(msg).lower()
        if "code" in low or "验证码" in str(msg) or "expire" in low:
            print("  💡 验证码可能已过期或输入有误，请重新发送后尽快输入")
        return None
    data = d.get("data") or {}
    at = data.get("accessToken") or data.get("access_token") or ""
    rt = data.get("refreshToken") or data.get("refresh_token") or ""
    if not at or not rt:
        print("  ❌ 响应缺少 accessToken / refreshToken: %s" % json.dumps(data, ensure_ascii=False)[:200])
        return None
    print("  ✅ 登录成功!")
    return {"phone": phone, "accessToken": at, "refreshToken": rt, "raw": data}


def _jwt(tok):
    try:
        pay = tok.split(".")[1]
        pay += "=" * (4 - len(pay) % 4)
        return json.loads(base64.urlsafe_b64decode(pay))
    except Exception:
        return {}


def _token_report(tok):
    """返回凭据的安全结构摘要，不包含 token 原文。"""
    tok = str(tok or "").strip()
    report = {
        "length": len(tok),
        "jwt": bool(tok.startswith("eyJ") and tok.count(".") == 2),
        "typ": "",
        "iss": "",
    }
    if not report["jwt"]:
        return report
    payload = _jwt(tok)
    report["typ"] = str(payload.get("typ") or "")
    report["iss"] = str(payload.get("iss") or "")
    return report


def validate_credentials(at, rt):
    """校验登录工具拿到的 AT/RT，返回可执行的错误列表。"""
    allowed_issuers = {
        "https://www.codebuddy.cn/auth/realms/copilot",
        "https://www.workbuddy.cn/auth/realms/copilot",
        "https://copilot.tencent.com/auth/realms/copilot",
    }
    errors = []
    for name, tok, expected_typ in (("AT", at, "Bearer"), ("RT", rt, "Offline")):
        report = _token_report(tok)
        if not report["jwt"]:
            errors.append(
                "%s 不是 eyJ 开头的三段式 JWT（长度 %d）；"
                "登录接口返回了错误字段或被截断，拒绝输出环境变量"
                % (name, report["length"])
            )
            continue
        if report["typ"] and report["typ"] != expected_typ:
            errors.append(
                "%s 的 typ=%s（应为 %s）；AT/RT 可能写反或粘错字段"
                % (name, report["typ"], expected_typ)
            )
        if report["iss"] and report["iss"] not in allowed_issuers:
            errors.append(
                "%s 的签发域是 %s，不是已知国内 WorkBuddy 签发域"
                % (name, report["iss"][:100])
            )
    return errors


def verify_rt(rt, at=""):
    """用 RT 调一次刷新接口，返回 (成功, 新 AT, 新 RT)。"""
    print("[5/5] 验证刷新令牌...")
    try:
        headers = {"X-Refresh-Token": rt,
                   "X-Auth-Refresh-Source": "plugin",
                   "Content-Type": "application/json"}
        at = str(at or "").strip()
        if at:
            headers["Authorization"] = "Bearer " + at
            uid = str(_jwt(at).get("sub") or "").strip()
            if uid:
                headers["X-User-Id"] = uid
        r = requests.post(REFRESH_URL, headers=headers,
                          json={}, timeout=20, verify=False)
        d = r.json()
        inner = d.get("data") or {}
        if d.get("code") == 0 and inner.get("accessToken"):
            print("  ✅ 刷新令牌可用（已成功换发新 AT）")
            return True, inner["accessToken"], inner.get("refreshToken") or rt
        print("  ⚠️ 刷新验证未通过: %s" % str(d.get("msg", ""))[:80])
    except Exception as e:
        print("  ⚠️ 刷新验证异常: %s" % str(e)[:80])
    return False, "", ""


def finish_login(phone, at, rt, do_verify=False, method="sms"):
    """校验凭据、输出环境变量行并落盘。返回进程退出码。"""
    print("[4/5] 校验凭据结构...")
    errors = validate_credentials(at, rt)
    if errors:
        for error in errors:
            print("  ❌ %s" % error)
        print("  ⛔ 未生成环境变量行，也未保存 wb_login_result.json；请重新登录或反馈登录接口响应字段")
        return 1
    at_report = _token_report(at)
    rt_report = _token_report(rt)
    print("  ✅ AT: JWT typ=%s length=%d" % (at_report["typ"] or "?", at_report["length"]))
    print("  ✅ RT: JWT typ=%s length=%d" % (rt_report["typ"] or "?", rt_report["length"]))

    if do_verify:
        ok, new_at, new_rt = verify_rt(rt, at)
        if not ok:
            print("  ⛔ 刷新验证失败，未生成环境变量行")
            return 1
        at, rt = new_at, new_rt
        errors = validate_credentials(at, rt)
        if errors:
            for error in errors:
                print("  ❌ %s" % error)
            print("  ⛔ 刷新后的凭据结构仍无效，未生成环境变量行")
            return 1
    else:
        print("[5/5] 完成!")

    j = _jwt(at)
    exp = j.get("exp", 0)
    exp_str = datetime.datetime.fromtimestamp(exp).strftime("%Y-%m-%d %H:%M") if exp else "?"
    print("  ✅ 身份: %s | AT 过期: %s" % (j.get("preferred_username", phone), exp_str))

    env_line = "%s:%s:%s" % (phone, at, rt)
    print("\n" + "═" * 60)
    print("✅ 将下面的值追加到 WORKBUDDY_REFRESH_TOKEN 变量")
    print("═" * 60)
    print(env_line)
    print("═" * 60)

    result = {"phone": phone, "access_token": at, "refresh_token": rt,
              "env_line": env_line, "method": method,
              "login_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    results = []
    if os.path.exists(RESULT_FILE):
        try:
            results = json.load(open(RESULT_FILE, encoding="utf-8"))
        except Exception:
            results = []
    results.append(result)
    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("📁 结果已保存到: %s" % RESULT_FILE)
    return 0


def main():
    import argparse

    parser = argparse.ArgumentParser(description="WorkBuddy 登录工具（短信 / 浏览器授权）")
    parser.add_argument("phone", nargs="?", default="", help="手机号（浏览器授权可省略）")
    parser.add_argument("sms_code", nargs="?", default=None, help="短信验证码（跳过等待）")
    parser.add_argument("--verify", action="store_true", help="登录后用 RT 试刷新一次")
    parser.add_argument("--browser", "--web", dest="browser", action="store_true",
                        help="浏览器授权登录（不发短信；12155 限流时使用）")
    parser.add_argument("--no-open", action="store_true", help="浏览器登录只打印链接，不自动打开")
    parser.add_argument("--timeout", type=int, default=300, help="浏览器登录等待秒数（默认 300）")
    parser.add_argument("--retry", type=int, default=1,
                        help="短信接口 12155/429 时自动重试次数（默认 1，0 关闭）")
    parser.add_argument("--retry-wait", type=int, default=60,
                        help="短信限流重试等待秒数（默认 60）")
    args = parser.parse_args()

    print("╔══════════════════════════════════════════════╗")
    print("║ 🔐 WorkBuddy 登录工具（短信 / 浏览器授权）     ║")
    print("║ 输入手机号 → 收验证码 → 获取 Token            ║")
    print("╚══════════════════════════════════════════════╝")

    if args.browser:
        print("  ✅ 目标: %s" % BASE)
        return browser_login(args.no_open, args.timeout, args.phone, args.verify)

    phone = args.phone
    sms_code = args.sms_code
    if not phone:
        phone = input("📱 请输入手机号: ").strip()
    if not phone:
        print("❌ 手机号不能为空")
        return 1

    print("[1/5] 准备登录...")
    print("  ✅ 目标: %s" % BASE)

    if not sms_code:
        ok, _ = send_sms(phone, retry=args.retry, retry_wait=args.retry_wait)
        if not ok:
            return 1
        sms_code = input("  📱 请输入收到的验证码: ").strip()
        if not sms_code:
            print("  ❌ 验证码不能为空")
            return 1
    else:
        print("[2/5] 使用命令行提供的验证码")

    res = login(phone, sms_code)
    if not res:
        print("\n❌ 登录失败")
        return 1

    return finish_login(phone, res["accessToken"], res["refreshToken"],
                        do_verify=args.verify, method="sms")


if __name__ == "__main__":
    sys.exit(main())
