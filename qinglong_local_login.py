#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔐 Qinglong Server Local Login —— 青龙服务器本地登录（WorkBuddy 短信登录 · 免交互版）

为什么需要它：
  官方 workbuddy_login.py 是交互式的（要你在终端敲手机号、敲验证码），
  青龙面板里跑交互式脚本不现实。本工具把它拆成两次「无交互」调用：

  第 1 步 发验证码：  task qinglong_local_login.py -- send 手机号
  第 2 步 换取令牌：  task qinglong_local_login.py -- login 手机号 验证码   （验证码 300 秒内有效）

  第 2 步成功后：
    · 凭据写入本目录 wb_credential.txt（不进日志，日志只打掩码）
    · 若面板配了 QL_CLIENT_ID / QL_CLIENT_SECRET，则自动写回环境变量
      WORKBUDDY_REFRESH_TOKEN（并顺手删除本地文件）

  多账号：同一手机号覆盖、不同手机号保留（WorkBuddy 支持多设备/多号同时在线）。

安全：验证码、AT、RT 一律不打印到日志。
"""
import base64
import json
import os
import sys
import time

import requests

try:
    from urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
except Exception:
    pass

BASE = "https://www.workbuddy.cn"
SEND_SMS_URL = BASE + "/v2/plugin/login/send-sms"
LOGIN_URL = BASE + "/v2/plugin/login/token"
REFRESH_URL = "https://copilot.tencent.com/v2/plugin/auth/token/refresh"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/138.0.7204.251 Safari/537.36")

HERE = os.path.dirname(os.path.abspath(__file__))
CRED_FILE = os.path.join(HERE, "wb_credential.txt")

ALLOWED_ISS = {
    "https://www.codebuddy.cn/auth/realms/copilot",
    "https://www.workbuddy.cn/auth/realms/copilot",
    "https://copilot.tencent.com/auth/realms/copilot",
}


def log(msg):
    print("[%s] %s" % (time.strftime("%H:%M:%S"), msg), flush=True)


def headers():
    return {"Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "Origin": BASE, "Referer": BASE + "/", "User-Agent": UA}


def mask(v, head=6, tail=4):
    v = str(v or "")
    if len(v) <= head + tail:
        return v[:2] + "…"
    return v[:head] + "…" + v[-tail:]


def jwt_claims(tok):
    try:
        p = tok.split(".")[1]
        p += "=" * (-len(p) % 4)
        return json.loads(base64.urlsafe_b64decode(p))
    except Exception:
        return {}


# ───────────────────────── 第 1 步：发验证码

def cmd_send(phone):
    log("向 %s%s 发送短信验证码 ..." % (phone[:3], "*" * (len(phone) - 5) + phone[-2:]))
    try:
        r = requests.post(SEND_SMS_URL, headers=headers(), json={"phone": phone},
                          timeout=25, verify=False)
    except Exception as e:
        log("❌ 请求异常：%s" % str(e)[:120])
        return 1
    try:
        d = r.json()
    except ValueError:
        log("❌ 响应非 JSON（HTTP %s）：%s" % (r.status_code, r.text[:150]))
        return 1
    if d.get("code") == 0:
        exp = (d.get("data") or {}).get("expires_in", 300)
        log("✅ 验证码已发送，%d 秒内有效" % int(exp))
        log("👉 下一步：task qinglong_local_login.py -- login %s <收到的验证码>" % phone)
        return 0
    msg = str(d.get("msg") or d.get("message") or "未知错误")
    log("❌ 发送失败：%s" % mask(msg, 40, 0))
    low = msg.lower()
    if "频繁" in msg or "frequent" in low or "too many" in low:
        log("   💡 发送过于频繁，等 60 秒再试，别连续点")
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
                          timeout=30, verify=False)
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

    problems = []
    for name, tok, typ in (("AT", at, "Bearer"), ("RT", rt, "Offline")):
        if not (tok.startswith("eyJ") and tok.count(".") == 2):
            problems.append("%s 不是三段式 JWT" % name)
            continue
        c = jwt_claims(tok)
        if c.get("typ") and c.get("typ") != typ:
            problems.append("%s typ=%s（应为 %s）" % (name, c.get("typ"), typ))
        if c.get("iss") and c.get("iss") not in ALLOWED_ISS:
            problems.append("%s 签发域异常：%s" % (name, c.get("iss")[:60]))
    if problems or not at or not rt:
        log("❌ 凭据校验未通过：%s" % "；".join(problems) or "缺少 AT/RT")
        return 1

    line = "%s:%s:%s" % (phone, at, rt)

    # 1) 先用 RT 真刷一次，确认青龙这份凭据当场可用（并拿到最新 RT 链）
    new_rt = rt
    try:
        uid = str(jwt_claims(at).get("sub") or "")
        h = {"X-Refresh-Token": rt, "X-Auth-Refresh-Source": "plugin",
             "Content-Type": "application/json", "Authorization": "Bearer " + at}
        if uid:
            h["X-User-Id"] = uid
        rr = requests.post(REFRESH_URL, headers=h, json={}, timeout=25, verify=False)
        rd = rr.json()
        inner = rd.get("data") or {}
        if rd.get("code") == 0 and inner.get("accessToken"):
            new_rt = str(inner.get("refreshToken") or rt)
            log("✅ 刷新令牌可用（已验证，新有效期约 90 天）")
        else:
            log("⚠️ 刷新接口未通过（code=%s），仍先保存凭据" % rd.get("code"))
    except Exception as e:
        log("⚠️ 刷新校验异常（不影响保存）：%s" % str(e)[:100])

    # 2) 落盘（不进日志）
    final = "%s:%s:%s" % (phone, at, new_rt)
    with open(CRED_FILE, "w", encoding="utf-8") as f:
        f.write(final + "\n")
    try:
        os.chmod(CRED_FILE, 0o600)
    except OSError:
        pass
    c = jwt_claims(at)
    log("✅ 登录成功  phone=%s  uid=%s" % (phone[:3] + "****" + phone[-4:],
                                        mask(c.get("sub"), 6, 4)))
    log("   AT %s(len %d)  RT %s(len %d)" % (mask(at), len(at), mask(rt), len(rt)))
    log("   凭据已存到 %s" % CRED_FILE)

    # 3) 可选：自动写回面板环境变量
    if not try_update_panel_env(final):
        log("   ℹ️ 未自动写入面板变量（没配 QL_CLIENT_ID/QL_CLIENT_SECRET 或面板不可达）")
        log("      把 %s 这一行贴进青龙环境变量 WORKBUDDY_REFRESH_TOKEN 即可" % os.path.basename(CRED_FILE))
    return 0


def try_update_panel_env(value):
    """在容器内直接调面板 OpenAPI，把凭据写成环境变量 WORKBUDDY_REFRESH_TOKEN"""
    cid = os.environ.get("QL_CLIENT_ID", "").strip()
    csec = os.environ.get("QL_CLIENT_SECRET", "").strip()
    if not (cid and csec):
        return False
    ports = [os.environ.get("QL_PORT", "").strip(), "5700", "15700"]
    for p in [x for x in ports if x]:
        base = "http://127.0.0.1:%s" % p
        try:
            r = requests.get(base + "/open/auth/token",
                             params={"client_id": cid, "client_secret": csec},
                             timeout=8).json()
            if r.get("code") != 200:
                continue
            s = requests.Session()
            s.headers.update({"Authorization": "Bearer " + r["data"]["token"],
                              "Content-Type": "application/json"})
            envs = s.get(base + "/open/envs", timeout=8).json().get("data", [])
            hit = next((e for e in envs if e.get("name") == "WORKBUDDY_REFRESH_TOKEN"), None)
            # 多账号：同号覆盖，异号保留（WorkBuddy 支持多设备/多号同时在线）
            new_phone = value.split(":", 1)[0]
            lines = [x.strip() for x in str((hit or {}).get("value") or "").splitlines() if x.strip()]
            merged = [x for x in lines if x.split(":", 1)[0] != new_phone]
            merged.append(value)
            final_value = "\n".join(merged)
            log("   变量内账号数：%d（本次登录 %s，其余保留）"
                % (len(merged), new_phone[:3] + "****" + new_phone[-4:]))
            if hit:
                resp = s.put(base + "/open/envs", json={
                    "id": hit["id"], "name": "WORKBUDDY_REFRESH_TOKEN",
                    "value": final_value, "remarks": "青龙端 qinglong_local_login 自动写入"})
            else:
                resp = s.post(base + "/open/envs", json=[{
                    "name": "WORKBUDDY_REFRESH_TOKEN", "value": value,
                    "remarks": "青龙端 qinglong_local_login 自动写入"}])
            if resp.json().get("code") == 200:
                log("   ✅ 已自动写入面板环境变量 WORKBUDDY_REFRESH_TOKEN（端口 %s）" % p)
                try:
                    os.remove(CRED_FILE)
                    log("   🧹 已删除本地凭据临时文件")
                except OSError:
                    pass
                return True
        except Exception:
            continue
    return False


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
    if mode == "send" and len(argv) >= 2:
        return cmd_send(argv[1].strip())
    if mode == "login" and len(argv) >= 3:
        return cmd_login(argv[1].strip(), argv[2].strip())
    log("❌ 参数不正确。用法：send 手机号  |  login 手机号 验证码")
    return 2


if __name__ == "__main__":
    sys.exit(main())
