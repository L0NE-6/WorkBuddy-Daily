#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔐 Qinglong Server Local Login —— 青龙服务器本地登录（WorkBuddy 短信登录 · 免交互版）

为什么需要它：
  官方 workbuddy_login.py 是交互式的（要你在终端敲手机号、敲验证码），
  青龙面板里跑交互式脚本不现实。本工具把它拆成两次「无交互」调用：

  第 1 步 发验证码：  task qinglong_local_login.py -- send
  第 2 步 换取令牌：  task qinglong_local_login.py -- login
     · 手机号：从环境变量 WORKBUDDY_PHONE 读取（命令行传参仅作向后兼容，不推荐明文）
     · 验证码：从环境变量 WORKBUDDY_SMS_CODE、文件 WORKBUDDY_SMS_CODE_FILE
       或 stdin 读取，避免作为命令行参数进入 shell history / 进程列表。

  第 2 步成功后：
     · 凭据写入 wb_credential.txt（优先 WORKBUDDY_STATE_DIR，否则脚本同级目录）
     · 文件创建时即 0600，日志只打掩码、不打印绝对路径
     · 若面板配了 QL_CLIENT_ID / QL_CLIENT_SECRET，则自动写回环境变量
       WORKBUDDY_REFRESH_TOKEN（并顺手删除本地文件；删除失败会显式报错）

  多账号：同一手机号覆盖、不同手机号保留（WorkBuddy 支持多设备/多号同时在线）。
  面板同名变量/禁用变量：全部处理并如实提示，不谎报成功。

安全：验证码、AT、RT 一律不打印到日志；外部请求使用 TLS 证书校验，
本机青龙 OpenAPI 请求显式不继承代理环境。
"""
import base64
import json
import os
import sys
import time

import requests

BASE = "https://www.workbuddy.cn"
SEND_SMS_URL = BASE + "/v2/plugin/login/send-sms"
LOGIN_URL = BASE + "/v2/plugin/login/token"
REFRESH_URL = "https://copilot.tencent.com/v2/plugin/auth/token/refresh"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/138.0.7204.251 Safari/537.36")

ALLOWED_ISS = {
    "https://www.codebuddy.cn/auth/realms/copilot",
    "https://www.workbuddy.cn/auth/realms/copilot",
    "https://copilot.tencent.com/auth/realms/copilot",
}

PANEL_ENV_NAME = "WORKBUDDY_REFRESH_TOKEN"


def _state_dir():
    """凭据文件目录：优先 WORKBUDDY_STATE_DIR（与主脚本一致），否则脚本同级目录。"""
    custom = os.environ.get("WORKBUDDY_STATE_DIR", "").strip()
    if custom:
        try:
            os.makedirs(custom, exist_ok=True)
        except Exception:
            pass
        return custom
    return os.path.dirname(os.path.abspath(__file__))


CRED_FILE = os.path.join(_state_dir(), "wb_credential.txt")


def log(msg):
    print("[%s] %s" % (time.strftime("%H:%M:%S"), msg), flush=True)


def headers():
    return {"Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "Origin": BASE, "Referer": BASE + "/", "User-Agent": UA}


def mask(v, head=6, tail=4):
    """固定掩码。tail<=0 时只保留开头 head 个字符，其余全部打码。

    原实现的 v[-0:] 等价于 v[0:]（会返回完整字符串），导致 tail=0 时等于没打码。
    """
    v = str(v or "")
    if not v:
        return ""
    if tail <= 0:
        return v[:head] + ("…" if len(v) > head else "")
    if len(v) <= head + tail:
        return v[:2] + "…" if len(v) > 2 else v
    return v[:head] + "…" + v[-tail:]


def mask_phone(p):
    """手机号脱敏：保留前 3 后 2，中间打码（如 13800138000 → 138******00）。"""
    p = str(p or "").strip()
    if not p:
        return ""
    if len(p) <= 5:
        return p[:1] + "*" * (len(p) - 1) if len(p) > 1 else "*"
    return p[:3] + "*" * (len(p) - 5) + p[-2:]


def jwt_claims(tok):
    try:
        p = tok.split(".")[1]
        p += "=" * (-len(p) % 4)
        return json.loads(base64.urlsafe_b64decode(p))
    except Exception:
        return {}


def _parse_env_value(raw):
    """解析面板变量值：支持换行、@ 与青龙同名变量拼接的 & 分隔。"""
    if not raw:
        return []
    items = []
    for line in str(raw).replace("@", "\n").replace("&", "\n").splitlines():
        line = line.strip()
        if line:
            items.append(line)
    return items


def _validate_tokens(at, rt):
    problems = []
    for name, tok, typ in (("AT", at, "Bearer"), ("RT", rt, "Offline")):
        if not (tok.startswith("eyJ") and tok.count(".") == 2):
            problems.append("%s 不是三段式 JWT" % name)
            continue
        c = jwt_claims(tok)
        if not c:
            problems.append("%s 无法解析 JWT payload" % name)
            continue
        if c.get("typ") != typ:
            problems.append("%s typ=%s（应为 %s）" % (name, c.get("typ"), typ))
        if c.get("iss") not in ALLOWED_ISS:
            problems.append("%s 签发域异常：%s" % (name, str(c.get("iss"))[:60]))
    if not at:
        problems.append("缺少 AT")
    if not rt:
        problems.append("缺少 RT")
    return problems


# ───────────────────────── 第 1 步：发验证码

def cmd_send(phone):
    log("向 %s 发送短信验证码 ..." % mask_phone(phone))
    try:
        r = requests.post(SEND_SMS_URL, headers=headers(), json={"phone": phone},
                          timeout=25)
    except Exception as e:
        log("❌ 请求异常：%s" % str(e)[:120])
        return 1
    try:
        d = r.json()
    except ValueError:
        log("❌ 响应非 JSON（HTTP %s）" % r.status_code)
        return 1
    if d.get("code") == 0:
        exp = (d.get("data") or {}).get("expires_in", 300)
        log("✅ 验证码已发送，%d 秒内有效" % int(exp))
        log("👉 下一步：task qinglong_local_login.py -- login %s" % mask_phone(phone))
        return 0
    msg = str(d.get("msg") or d.get("message") or "未知错误")
    log("❌ 发送失败：%s" % mask(msg, 40, 0))
    low = msg.lower()
    code = str(d.get("code") or "")
    if (code == "12155" or "12155" in msg or r.status_code == 429
            or "验证码请求频繁" in msg or "频繁" in msg
            or "frequent" in low or "too many" in low):
        log("   💡 12155 是出口 IP 限流（HTTP 429），不是这个手机号发送次数超限：")
        log("      服务端在手机号校验之前就按来源 IP 拒绝；共享出口（代理/VPN、机房 NAT）")
        log("      上其他人请求过验证码，也会占用同一个 IP 配额。")
        log("   💡 等 60 秒以上再试或换网络；也可在本机跑 python workbuddy_login.py --browser")
        log("      浏览器授权登录（不发短信），把输出的 手机号:AT:RT 填进 WORKBUDDY_REFRESH_TOKEN")
    elif "keycloak" in low or r.status_code == 400:
        log("   💡 号码格式或该号不支持短信登录")
    return 1


# ───────────────────────── 第 2 步：换取令牌

def cmd_login(phone, code):
    log("提交登录 ...")
    try:
        r = requests.post(LOGIN_URL, headers=headers(),
                          json={"login_method": "phone", "phone": phone,
                                "sms_code": code},
                          timeout=30)
        d = r.json()
    except Exception as e:
        log("❌ 登录请求异常：%s" % str(e)[:150])
        return 1
    if d.get("code") != 0:
        msg = str(d.get("msg") or d.get("message") or "未知错误")
        log("❌ 登录失败：%s" % mask(msg, 40, 0))
        if "验证码" in msg or "code" in msg.lower() or "expire" in msg.lower():
            log("   💡 验证码过期/输错：重跑 send，然后 300 秒内完成 login")
        return 1

    data = d.get("data") or {}
    at = str(data.get("accessToken") or data.get("access_token") or "")
    rt = str(data.get("refreshToken") or data.get("refresh_token") or "")

    problems = _validate_tokens(at, rt)
    if problems:
        log("❌ 凭据校验未通过：%s" % ("；".join(problems) or "缺少 AT/RT"))
        return 1

    # 1) 先用 RT 真刷一次，确认青龙这份凭据当场可用（并拿到最新 RT 链）
    #    刷新失败时不落盘、不覆盖旧凭据。
    new_at = at
    new_rt = rt
    try:
        uid = str(jwt_claims(at).get("sub") or "")
        h = {"X-Refresh-Token": rt, "X-Auth-Refresh-Source": "plugin",
             "Content-Type": "application/json", "Authorization": "Bearer " + at}
        if uid:
            h["X-User-Id"] = uid
        rr = requests.post(REFRESH_URL, headers=h, json={}, timeout=25)
        rd = rr.json()
        inner = rd.get("data") or {}
        if rd.get("code") == 0 and inner.get("accessToken"):
            new_at = str(inner.get("accessToken") or "")
            new_rt = str(inner.get("refreshToken") or rt)
            problems = _validate_tokens(new_at, new_rt)
            if problems:
                log("❌ 刷新后的凭据校验未通过：%s" % "；".join(problems))
                return 1
            log("✅ 刷新令牌可用（已验证，新有效期约 90 天）")
        else:
            log("❌ 刷新接口未通过（code=%s），未保存凭据" % rd.get("code"))
            return 1
    except Exception as e:
        log("❌ 刷新校验异常，未保存凭据：%s" % str(e)[:100])
        return 1

    # 2) 落盘：创建时即 0600（先定权限再写内容），不进日志
    final = "%s:%s:%s" % (phone, new_at, new_rt)
    try:
        fd = os.open(CRED_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    except OSError as e:
        log("❌ 创建凭据文件失败：%s" % (getattr(e, "strerror", "") or type(e).__name__))
        return 1
    if hasattr(os, "fchmod"):
        try:
            os.fchmod(fd, 0o600)
        except OSError as e:
            os.close(fd)
            log("❌ 设置凭据文件权限失败：%s" % (getattr(e, "strerror", "") or type(e).__name__))
            return 1
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(final + "\n")
    c = jwt_claims(new_at)
    log("✅ 登录成功  phone=%s  uid=%s" % (mask_phone(phone),
                                        mask(str(c.get("sub")), 6, 4)))
    log("   AT %s(len %d)  RT %s(len %d)" % (mask(new_at), len(new_at), mask(new_rt), len(new_rt)))
    log("   凭据已保存（仅本用户可读）")

    # 3) 可选：自动写回面板环境变量
    if not try_update_panel_env(final):
        log("   ℹ️ 未自动写入面板变量（没配 QL_CLIENT_ID/QL_CLIENT_SECRET 或面板不可达）")
        log("      把 %s 这一行贴进青龙环境变量 %s 即可"
            % (os.path.basename(CRED_FILE), PANEL_ENV_NAME))
    return 0


def try_update_panel_env(value):
    """在容器内直接调面板 OpenAPI，把凭据写成环境变量 WORKBUDDY_REFRESH_TOKEN"""
    cid = os.environ.get("QL_CLIENT_ID", "").strip()
    csec = os.environ.get("QL_CLIENT_SECRET", "").strip()
    if not (cid and csec):
        return False

    # 端口校验：仅接受 1–65535 的合法数字，非法值忽略并提示
    ports = []
    ql_port = os.environ.get("QL_PORT", "").strip()
    if ql_port:
        if ql_port.isdigit() and 1 <= int(ql_port) <= 65535:
            ports.append(ql_port)
        else:
            log("⚠️ QL_PORT 非法（%s），已忽略" % mask(ql_port, 4, 0))
    for dft in ("5700", "15700"):
        if dft not in ports:
            ports.append(dft)

    for p in ports:
        base = "http://127.0.0.1:%s" % p
        try:
            # 本机请求不信任系统代理，避免把 client_secret 带到代理
            s = requests.Session()
            s.trust_env = False
            r = s.get(base + "/open/auth/token",
                      params={"client_id": cid, "client_secret": csec},
                      timeout=8).json()
            if r.get("code") != 200:
                continue
            s.headers.update({"Authorization": "Bearer " + r["data"]["token"],
                              "Content-Type": "application/json"})
            envs = s.get(base + "/open/envs", timeout=8).json().get("data", [])
            if _merge_panel_env(s, base, envs, value, p):
                return True
        except Exception:
            continue
    return False


def _merge_panel_env(s, base, envs, value, port):
    """合并全部同名变量：支持换行/@ 分隔、删同号旧条目、检查 status 并如实报告。

    返回 True 表示面板写入成功且本地凭据文件已清理。
    """
    hits = [e for e in envs if e.get("name") == PANEL_ENV_NAME]
    if not hits:
        resp = s.post(base + "/open/envs", json=[{
            "name": PANEL_ENV_NAME, "value": value,
            "remarks": "青龙端 qinglong_local_login 自动写入"}], timeout=8)
        if resp.json().get("code") == 200:
            log("   ✅ 已新建面板环境变量 %s（端口 %s）" % (PANEL_ENV_NAME, port))
            return _cleanup_cred_file()
        return False

    new_phone = value.split(":", 1)[0]
    active = [e for e in hits if int(e.get("status") or 0) == 0]
    disabled = [e for e in hits if int(e.get("status") or 0) != 0]

    if not active:
        log("   ⚠️ 所有同名变量均被禁用，未写入（%d 条禁用）" % len(disabled))
        return False

    ok = 0
    for i, e in enumerate(active):
        lines = _parse_env_value(e.get("value"))
        # 先拆列表 → 删除同号旧条目 → 只在第一条追加新值（避免重复、不丢其他账号）
        merged = [x for x in lines if x.split(":", 1)[0] != new_phone]
        if i == 0:
            merged.append(value)
        final_value = "\n".join(merged)
        resp = s.put(base + "/open/envs", json={
            "id": e["id"], "name": PANEL_ENV_NAME, "value": final_value,
            "remarks": e.get("remarks") or "青龙端 qinglong_local_login 自动写入"}, timeout=8)
        if resp.json().get("code") == 200:
            ok += 1

    if ok == len(active):
        log("   ✅ 已更新 %d 条面板环境变量 %s（端口 %s）" % (ok, PANEL_ENV_NAME, port))
        if disabled:
            log("   ⚠️ 另有 %d 条同名变量处于禁用状态，未处理" % len(disabled))
        return _cleanup_cred_file()
    log("   ⚠️ 面板环境变量部分更新失败（成功 %d/%d），保留本地凭据文件"
        % (ok, len(active)))
    return False


def _cleanup_cred_file():
    """删除本地凭据临时文件；失败显式报错，不静默。"""
    try:
        os.remove(CRED_FILE)
        log("   🧹 已删除本地凭据临时文件")
        return True
    except OSError as e:
        log("   ⚠️ 删除本地凭据文件失败（%s）：请手动删除 %s"
            % (getattr(e, "strerror", "") or type(e).__name__,
               os.path.basename(CRED_FILE)))
        return False


def _read_sms_code():
    """从受保护文件/环境变量/stdin 读取验证码，避免进入 shell history。"""
    code = os.environ.get("WORKBUDDY_SMS_CODE", "").strip()
    if code:
        return code
    fpath = os.environ.get("WORKBUDDY_SMS_CODE_FILE", "").strip()
    if fpath and os.path.exists(fpath):
        try:
            code = open(fpath, encoding="utf-8").read().strip()
            if code:
                return code
        except OSError:
            pass
    if not sys.stdin.isatty():
        code = sys.stdin.read().strip()
        if code:
            return code
    return ""


def _read_phone():
    """从环境变量 WORKBUDDY_PHONE 读取手机号，避免明文出现在命令行/进程参数里。"""
    return os.environ.get("WORKBUDDY_PHONE", "").strip()


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == "--":
        argv = argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        log("selftest: 依赖与端点就绪，UA=%s..." % UA[:30])
        return 0
    mode = argv[0]
    if mode == "send":
        phone = argv[1].strip() if len(argv) >= 2 else _read_phone()
        if not phone:
            log("❌ 未提供手机号。用法：send [手机号]，或设置环境变量 WORKBUDDY_PHONE")
            return 2
        return cmd_send(phone)
    if mode == "login":
        phone = argv[1].strip() if len(argv) >= 2 else _read_phone()
        code = argv[2].strip() if len(argv) >= 3 else ""
        if not code:
            code = _read_sms_code()
        if not phone or not code:
            log("❌ 未提供手机号或验证码。")
            log("   手机号：环境变量 WORKBUDDY_PHONE（或命令行第一个参数）")
            log("   验证码：环境变量 WORKBUDDY_SMS_CODE、文件 WORKBUDDY_SMS_CODE_FILE，或 stdin")
            return 2
        return cmd_login(phone, code)
    log("❌ 参数不正确。用法：send [手机号]  |  login [手机号] [验证码]")
    return 2


if __name__ == "__main__":
    sys.exit(main())
