<div align="center">

<sub><strong>L0NE-6 · DAILY SIGNAL</strong></sub>

# 🌱 WorkBuddy Daily

**WorkBuddy 成长中心 · 全能签到脚本 · 单文件自包含（含国际版每日活跃与只读任务状态）**

> 当前版本：**v75**（2027-01-02） · 最新更新：修复活动中心抽奖奖池码（campaign_202612 → year/month 奖池逐个尝试）与年度报告抽奖重复检查

[简体中文](README.md) · [English](docs/README.en.md) · [繁體中文](docs/README.zh-Hant.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md) · [Português (BR)](docs/README.pt-BR.md)

🔐 Token 永续 · ✅ 国内 47 项自动化 · 🌍 国际版每日活跃 · 📱 小程序链式任务 · 🖥️ 桌面换血 · 🎮 8 项玩法 · 💰 三类查询 · 🎁 自动领奖 · 📊 全中文报告 · 📢 多渠道推送 · 🐧 青龙友好 · ☁️ GitHub Actions

<img src="https://img.shields.io/github/v/release/L0NE-6/WorkBuddy-Daily?style=for-the-badge&label=Release&color=2ea44f&logo=github" />
<img src="https://img.shields.io/github/stars/L0NE-6/WorkBuddy-Daily?style=for-the-badge&label=Stars&color=FFC75F&logo=github" />
<img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20%E9%9D%92%E9%BE%99-4EAA25?style=for-the-badge&logo=linux&logoColor=white" />
<img src="https://img.shields.io/badge/Deploy-%E9%9D%92%E9%BE%99%20%7C%20GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" />
<img src="https://img.shields.io/badge/License-MIT-F472B6?style=for-the-badge" />
<a href="https://github.com/L0NE-6/WorkBuddy-Daily/releases"><img src="https://img.shields.io/badge/%E2%AC%87%20Download-Releases-2ea44f?style=for-the-badge&logo=github" /></a>

[✨ 速览](#-30-秒速览) · [🚀 青龙部署](#-部署方式一青龙面板三步) · [☁️ Actions](#-部署方式二github-actions零服务器--推荐) · [🔐 登录工具](#-登录工具短信验证码获取-token) · [🐧 青龙本地登录](#-青龙本地登录) · [🔧 环境变量](#-环境变量) · [⏰ 定时排查](#-私有仓库--import-后定时不触发issue-43) · [🚫 使用边界](#usage-policy) · [✦ 星轨](#-星轨-star-trail)

</div>

---

<a id="usage-policy"></a>
## 🚫 使用边界与转载声明

> [!IMPORTANT]
> **官方版本永久免费。** 未经作者书面许可，禁止付费包装、搬运引流、冒充作者，或使用作者身份与二维码制造官方授权假象。违规内容可能被要求下架；作者可暂停更新、归档或删除仓库及相关 Release。

本项目仓库、脚本、部署说明和 Release 下载始终免费公开。未经作者明确书面许可，禁止将本项目包装为付费资源、内部版、独家版、会员权益、收费课程、付费部署或包更新服务；禁止搬运到其他账号、群组、频道、网盘、电商或付费平台进行涨粉、截流、倒卖和引流；禁止删除作者与版权信息后冒充原创；禁止使用作者昵称、头像、二维码和项目名称制造官方授权假象。

> 如需商业合作、品牌授权、联合分发或使用作者名义提供付费服务，请先取得作者明确书面授权。完整规则、收款码防诈骗说明和违规处理方式见 **[NOTICE.md](NOTICE.md)**。

> 官方仓库和 Release 始终免费。第三方以“下载费 / 激活费 / 内部版 / 代部署 / 会员门槛”等名义收费，均与作者无关，请停止付款并保留证据。

> 对上述违规行为，作者有权要求立即停止传播、删除内容并下架相关商品或页面；并可视情况暂停更新、归档或删除本仓库及相关 Release、向平台投诉或采取进一步必要措施。

---

## ✨ 30 秒速览

| 维度 | 说明 |
| :--- | :--- |
| **做什么** | 自动完成 WorkBuddy 国内版签到、成长任务、小程序链式任务、互动玩法与奖励回读；国际版完成每日活跃链并只读核对等级任务。 |
| **输入** | 国内版 `WORKBUDDY_REFRESH_TOKEN`，国际版 `WORKBUDDY_INTL_TOKENS`；可选配置推送渠道与任务白/黑名单。 |
| **输出** | 中文分账号报告、积分前后差值、任务/签到/活跃状态、待办分布和多渠道推送。 |
| **部署** | 青龙面板、GitHub Actions、Windows / Linux 本地运行。 |
| **依赖** | Python 3.8+；主流程仅依赖 `requests`。 |
| **成功判据** | 签到状态、任务进度和领奖结果均回读确认；不以单个 HTTP 200 冒充任务完成。 |

## ✨ 这是什么

一个脚本搞定 **WorkBuddy 成长中心 + 小程序/PC 链式任务** 的全部自动化：**Token 自动续期 → 积分/用量/成长查询 → 23 项云端任务 → 6 项小程序链式任务 + 1 项 PC 灵感任务 → 8 项互动玩法 → 按进度自动补领 → 中文报告推送**，全流程无人值守，重复运行只补缺口、不重复领取。
>
> 🗂️ **活动下线就归档**：已结束/已下架的任务（开学季活动、校园日、公益专家）不再占着主脚本，代码移到 [`archive/`](archive/) 留档，主脚本保持精简。

> 🎯 一句话：**配一个刷新令牌，剩下交给它。**
>
> 📦 **单文件自包含**：无需任何配套模块（专家市场数据、推送通知全部内置），青龙上传一个 `workbuddy_daily.py` 即可运行。
>
> ☁️ **云端部署**：除了青龙，也支持直接跑在 **GitHub Actions** 上，零服务器、定时自动执行。
>
> ⬇️ **不想用 git？** 直接到 **[Releases](https://github.com/L0NE-6/WorkBuddy-Daily/releases)** 下载：完整包 zip（主脚本 + 登录工具 + README + Actions 工作流）、单文件 `workbuddy_daily.py`、登录工具 `workbuddy_login.py`——每个包都附 SHA256 校验值。

---


## 🌍 国际版每日活跃与任务状态（workbuddy.ai）

国际版的每日奖励不是普通签到，而是一条**活跃任务**链，单独一个脚本：

1. 探测活动是否开放、今天是否已领（`/billing/meter/checkin-activity-status`）；
2. 开放且未领时领取每日奖励（`/v2/billing/meter/daily-checkin`）；
3. 活跃三件事（互补）：
   - **活跃上报** `POST /v2/report` → 点亮成长中心的「连登」（并回读连登天数）；
   - **保活对话** `POST /v2/chat/completions` → 维持「账号有调用」（免费模型，不消耗积分）；
   - **网页会话** `POST /console/as/conversations/` → 上游「当日活跃」计数只认这一发。
4. 等级任务（默认只读）：
   - 国际版官方 provider 明确为 `growth:false`，没有等级任务结算协议；
   - 脚本只读取任务状态，服务端已 `completed/claimed` 时才处理领奖；
   - 不再把国内成长中心事件硬套到国际版，也不再打印“动作已执行”冒充完成；
   - `--experimental-intl-tasks` 仅保留给抓包/回归实验，事件成功不代表任务完成或积分到账。
5. 积分回读：
   - 每轮读取 `get-user-resource-summary` 的剩余积分合计；
   - 报告操作前后余额，只有余额增长或明确领取回执才写积分到账。

```bash
python workbuddy_intl_daily.py                      # 探测 + 领取 + 活跃（上报 / 保活 / 网页会话）
python workbuddy_intl_daily.py --no-keepalive       # 只探测、领取与上报；跳过保活、网页会话及依赖网页对话的等级任务
python workbuddy_intl_daily.py --report-only        # 只做 /v2/report 活跃上报，不探测/领取任务或奖励
python workbuddy_intl_daily.py --no-tasks           # 跳过 5 项国际版等级任务
python workbuddy_intl_daily.py --experimental-intl-tasks  # 仅抓包实验，不保证结算
python workbuddy_intl_daily.py --only 1             # 只跑第一个账号
```

| 环境变量 | 说明 |
| :--- | :--- |
| `WORKBUDDY_INTL_TOKENS` | 多账号，换行或 `&` 分隔；每条 `token` / `备注\|token` / `备注\|token\|uid` / `备注\|token\|uid\|refresh_token` |
| `WORKBUDDY_TOKEN` | 单账号兜底（国际版登录态） |
| `WORKBUDDY_INTL_MODELS` | 可选，保活模型链，逗号分隔；默认官方免费的四个 |
| `WORKBUDDY_INTL_TOKENS`（获取） | 纯 OAuth 账号（Google / GitHub / X）用 `python workbuddy_intl_login.py` 走设备授权登录，免手机号 |
| `PLUSPLUS_TOKEN` | 可选，PushPlus 推送（兼容 `PUSHPLUS_TOKEN` 别名） |
| `WECOM_WEBHOOK` | 可选，企业微信群机器人（完整 URL 或仅 key；兼容旧变量 `QYWX_TOKEN` / `WECHAT_WEBHOOK`） |
| `BARK_URL` | 可选，Bark 推送（iOS），如 `https://api.day.app/xxxxxxxx` |
| `WXPUSHER_APP_TOKEN` | 可选，WxPusher 应用令牌（`AT_` 开头），在 wxpusher.zjiecode.com 创建应用后获得 |
| `WXPUSHER_UID` | 可选，WxPusher 用户 UID（`UID_` 开头），多个用逗号/分号分隔 |
| `SERVERCHAN_SENDKEY` | 可选，Server酱 微信推送；`sctp` 开头自动走方糖专属通道 |
| `DINGTALK_WEBHOOK` | 可选，钉钉群机器人 webhook（安全设置：自定义关键词或加签） |
| `DINGTALK_SECRET` | 可选，钉钉加签密钥（机器人选「加签」时必填） |
| `TELEGRAM_BOT_TOKEN` | 可选，Telegram 机器人令牌（@BotFather） |
| `TELEGRAM_CHAT_ID` | 可选，Telegram 接收会话 id（私聊/群/频道） |
| `FEISHU_WEBHOOK` | 可选，飞书群机器人 webhook（完整 URL 或仅 hook token） |
| `FEISHU_SECRET` | 可选，飞书加签密钥（机器人安全设置选「签名校验」时填） |
| `QL_CLIENT_ID` + `QL_CLIENT_SECRET` | 可选，青龙面板默认通知（同国内版；`QL_URL` / `QL_DIR` / `QL_TOKEN` 可显式指定） |
| `NO_NOTIFY` | 可选，设 `1` 关闭国际版推送 |

> 以上推送渠道配了哪个推哪个；飞书 `FEISHU_SECRET` 按官方签名算法加签，钉钉 `DINGTALK_SECRET` 自动拼 `timestamp` + `sign`。

> ⚠️ 国际版登录态与国内版不通用：`workbuddy.ai` 的令牌在 `copilot.tencent.com` 刷不了，反之亦然。
>
> 🚫 每个国际版账号在刷新 RT 和写操作前会先做一次只读状态预检；命中 `11140 / request illegal` 时明确标记为账号受限并结束该账号本轮，不继续刷新或重试。
> 命中 `11-128 / Illegal API invocation from an unapproved channel` 时按请求内容/渠道指纹拦截处理，不刷新 Token、不重试；国内与国际版均会给出明确分类。
> ℹ️ 保活对话出现 `HTTP 403` 通常是当前免费模型无权限，**不是账号风控**；真正的账号受限以 `11140 / request illegal` 为准，预检会直接报「账号受限」。
> 带上 `refresh_token` 时脚本会自动续期，并通过线程锁 + 跨进程文件锁、锁内 CAS 与原子替换写回 `wb_intl_tokens.json`；只给 AT 时按短期令牌使用。
> 活动未开放属于正常状态，不会当成失败；签到成功与活跃结果分开报告，任一发失败都不会把签到判成失败。
> 活动未开启时只报告“活跃链路已更新，未调用每日签到，积分未确认”，不再声称积分会异步发放。
> 国际版等级任务默认只读；官方 provider 标记 `growth:false`，没有可验证的等级任务事件协议。只有 `--experimental-intl-tasks` 才会发送国内成长事件，且不保证结算。
> 所有账号都会回读操作前后积分余额；积分没有变化时会明确显示“本轮无变化”。
> 若某个任务只在小程序口径下发，脚本会识别但不会伪造小程序事件；这类任务需等对应 MP 协议验证后再自动执行。

## 🚀 部署方式一：青龙面板（三步）

| 步骤 | 操作 |
| :---: | :--- |
| **1️⃣ 上传脚本** | 把 `workbuddy_daily.py` 放到脚本目录 |
| **2️⃣ 设置变量** | `WORKBUDDY_REFRESH_TOKEN` = 每行一个 `手机号:AT:RT`（多账号换行分隔） |
| **3️⃣ 定时任务** | 日常 `0 7,12 * * *` · 夜猫子窗口 `30 23 * * *`（**青龙用本地时间**） |

> 🐧 **命令必须用青龙运行器（高频坑）**：定时任务命令填 **`task workbuddy_daily.py`**（面板「定时任务 → 新建任务」时从脚本列表里选），**不要填裸 `python workbuddy_daily.py`** —— 裸 `python` 调用不会注入面板环境变量，脚本会直接报「请设置环境变量 WORKBUDDY_REFRESH_TOKEN」（issue #16 实证：变量明明存在、测试脚本也能读到，就是它）。
>
> ⬇️ 脚本可以从 **[Releases](https://github.com/L0NE-6/WorkBuddy-Daily/releases)** 下载（青龙只需上传里面的 `workbuddy_daily.py`）。

> 🌙 **为什么需要单独的夜猫定时？** 夜猫子任务只在 **23:00–08:00** 期间计入进度，且要求**真实对话**（不能指纹伪造）。
> 日常的 7 点、12 点都不在窗口内，所以必须有 `30 23 * * *` 这个专门的窗口定时，否则夜猫子永远跑不了。
>
> 📌 官方规则是「**每天 1 次 × 累计 3 天**」，脚本有响应即停，不会一晚空跑多次。
>
> 📢 **通知**：面板里配了啥通知就用啥，连 webhook 都不用填 —— 青龙 2.18+ 配 `QL_CLIENT_ID` + `QL_CLIENT_SECRET`（面板「应用授权」，需 system 权限），旧版自动读 `auth.json`；也支持 PushPlus / Bark / WxPusher / Server酱 / 企业微信 / 钉钉六种 webhook 渠道。

```bash
# 依赖（仅一个）
pip3 install requests
```

---

## ☁️ 部署方式二：GitHub Actions（零服务器 · 推荐）

> 本仓库已内置工作流 [`.github/workflows/workbuddy.yml`](.github/workflows/workbuddy.yml)，**Fork / Import 到你自己的账号**即可开启云端定时签到。
>
> ⚠️ **维护者的这个仓库已关闭 Actions**（不跑定时、也不会再发失败通知）；想用云端定时，请先 **Fork / Import 到你自己的账号**，再按下面的步骤开启。

### 第 1 步：添加 Secrets（仓库 → Settings → Secrets and variables → Actions）

| Secret 名称 | 必填 | 值 |
| :--- | :---: | :--- |
| `WORKBUDDY_REFRESH_TOKEN` | ⬜ | 国内版账号，每行一个 `手机号:AT:RT`（多账号换行分隔）；只跑国际版可留空 |
| `WORKBUDDY_INTL_TOKENS` | ⬜ | 国际版多账号，换行或 `&` 分隔；每条 `token` / `备注\|token` / `备注\|token\|uid` / `备注\|token\|uid\|refresh_token` |
| `WORKBUDDY_TOKEN` | ⬜ | 国际版单账号兜底（登录态） |
| `WORKBUDDY_INTL_MODELS` | ⬜ | 可选，国际版保活模型链，逗号分隔 |
| `PUSHPLUS_TOKEN` | ⬜ | 可选，PushPlus 推送令牌 |
| `PLUSPLUS_TOKEN` | ⬜ | 国际版 PushPlus 别名；也兼容 `PUSHPLUS_TOKEN` |
| `BARK_URL` | ⬜ | 可选，Bark 推送（iOS），如 `https://api.day.app/xxxxxxxx` |
| `WXPUSHER_APP_TOKEN` | ⬜ | 可选，WxPusher 应用令牌（`AT_` 开头），在 wxpusher.zjiecode.com 创建应用后获得 |
| `WXPUSHER_UID` | ⬜ | 可选，WxPusher 用户 UID（`UID_` 开头），多个用逗号/分号分隔 |
| `SERVERCHAN_SENDKEY` | ⬜ | 可选，Server酱 微信推送（[官网](https://sct.ftqq.com) 免费获取，免费额度每天 5 条）。`sctp` 开头的是方糖专属通道，脚本会自动切到对应域名 |
| `WORKBUDDY_NOTIFY` | ⬜ | 可选，推送策略：`always`（默认，每次运行都推）/ `fail`（仅本轮有异常时推：签到未确认、账号异常中断）/ `0`（关闭推送） |
| `WECOM_WEBHOOK` | ⬜ | 可选，企业微信群机器人 webhook（或仅 key） |
| `WECHAT_WEBHOOK` / `QYWX_TOKEN` | ⬜ | 可选，国际版旧版企业微信机器人变量（完整 URL 或仅 key）；新配置直接用 `WECOM_WEBHOOK` 即可 |
| `NO_NOTIFY` | ⬜ | 可选，国际版设 `1` 关闭推送 |
| `DINGTALK_WEBHOOK` | ⬜ | 可选，钉钉群机器人 webhook（安全设置：自定义关键词或加签） |
| `DINGTALK_SECRET` | ⬜ | 可选，钉钉加签密钥（机器人选「加签」时必填） |
| `TELEGRAM_BOT_TOKEN` | ⬜ | 可选，Telegram 机器人令牌（@BotFather） |
| `TELEGRAM_CHAT_ID` | ⬜ | 可选，Telegram 接收会话 id（私聊/群/频道） |
| `FEISHU_WEBHOOK` | ⬜ | 可选，飞书群机器人 webhook（完整 URL 或仅 hook token） |
| `FEISHU_SECRET` | ⬜ | 可选，飞书加签密钥（机器人安全设置选「签名校验」时填） |
| `QL_CLIENT_ID` + `QL_CLIENT_SECRET` | ⬜ | 可选（**青龙 2.18+ 用面板默认通知时必填**）：面板 →「应用授权」→ 新建应用，勾选 **system** 权限，把 client_id / client_secret 填进来。脚本用 `GET /open/auth/token` 换令牌（30 天有效，每次运行现换）后调 `PUT /open/system/notify` |
| `QL_URL` / `QL_DIR` / `QL_TOKEN` | ⬜ | 可选：面板地址（默认 `http://127.0.0.1:5700`）/ 数据目录（默认 `/ql`）/ 旧版面板 token；旧版还会自动读 `$QL_DIR/config/auth.json` 与 `$QL_DIR/data/config/auth.json` |
| `WORKBUDDY_TASKS` | ⬜ | 可选，白名单子任务（如 `checkin,travel`） |
| `WORKBUDDY_SKIP_TASKS` | ⬜ | 可选，黑名单子任务（如 `lottery,redeem`） |
| `WORKBUDDY_MP_GAP` | ⬜ | 可选，mp 对话事件间隔秒数（默认 `45`，调小可提速但可能被上游反作弊回滚） |
| `WORKBUDDY_ACTIVITY_STATE` | ⬜ | 可选，每日活跃上报的本地去重文件路径 |
| `WORKBUDDY_ACTIVITY_CHAT_FALLBACK` | ⬜ | 可选，合成活跃事件未点亮热力图时是否补一次真实对话（默认 `1`） |
| `WORKBUDDY_ACTIVITY_FORCE_CHAT` | ⬜ | 可选，**强制真实对话模式**：跳过合成 `chat_request_send`，直接用免费模型（glm-5.2）跑一次对话点亮「活跃地图/热力图」（默认关闭）。对应 issue #68；也可用 `--activity-force-chat` |
| `WORKBUDDY_SKIP_CAMPAIGN_APP` | ⬜ | 可选，设为 `1` 时跳过星巴克活动的「解锁 App 强大能力」任务 —— 该任务会真跑一轮云端对话（prompt 固定 `你只需要回复"Hi"`），会在客户端留下大量 `Simple greeting test` 会话（issue #70）。跳过则少 100 积分 |
| `WORKBUDDY_CAMPAIGN_APP_CLEANUP` | ⬜ | 可选，默认开启。该任务跑完对话后，**等判据落库再删掉会话**，避免客户端堆满 `Simple greeting test`。设 `0` 可保留会话（排查问题用） |
| `WORKBUDDY_BENEFIT_STATE` | ⬜ | 可选，补偿/礼包本地期次防重文件路径 |
| `WORKBUDDY_STATE_DIR` | ⬜ | 可选，状态文件目录（`wb_refresh_tokens.json` / `WORKBUDDY_ACCESS_TOKEN.txt` / 补偿防重等）。不设＝脚本同级目录（原行为）；容器部署、脚本目录只读，或升级会覆盖脚本目录时，指向持久目录可避免轮换后的令牌库被一并替换 |
| `WORKBUDDY_SIGN_RETRY` | ⬜ | 可选，签到瞬时失败补签状态文件路径（默认 `workbuddy_sign_retry.json`）；仅保存 UID 哈希 |
| `WORKBUDDY_MAKEUP_MAX_PER_RUN` | ⬜ | 可选，每轮最多补签几张（默认 `1`，最高 `10`） |
| `WORKBUDDY_TIME_BUDGET` | ⬜ | 可选，每个账号的时间预算秒数（默认 `480`），总预算 = 预算 × 账号数；每个账号开始前检查剩余总预算，不够就跳过并在汇总里说明；设 `0` 关闭预算 |
| `WORKBUDDY_RETRY_BACKOFF` | ⬜ | 可选，网络异常重试退避秒数表，逗号分隔（默认 `5,15,30`） |
| `WORKBUDDY_CHECKIN_RECHECK_DELAY` | ⬜ | 可选，签到 429「请求处理中」回查前的等待秒数（默认 `3`） |

> 点 **New repository secret**，Name 填上面的名称，Secret 粘贴对应的值，保存。
>
> 同一个 workflow 会自动检测配置：只配国内就只跑 `workbuddy_daily.py`，只配国际就只跑 `workbuddy_intl_daily.py`，两边都配则依次执行。

### 第 2 步：开启 Actions
进入仓库 **Actions** 标签页，若提示需要启用，点 **I understand my workflows, go ahead and enable them**。

### 第 3 步：手动跑一次验证
Actions → 左侧选 **🌱 WorkBuddy Daily** → **Run workflow** → 选 `main` 分支 → 运行。看到 ✅ 即部署成功。

### 内置定时（北京时间）
| 时间 | UTC cron | 说明 |
| :---: | :---: | :--- |
| 07:17 | `17 23 * * *` | 日常全流程，避开整点高峰 |
| 12:17 | `17 4 * * *` | 日常全流程，避开整点高峰 |
| 23:37 | `37 15 * * *` | 夜猫子活动窗口 |

> 需要改时间，编辑 `workbuddy.yml` 里的 `cron`（**注意是 UTC，北京时间 − 8 小时**）。
>
> 🕐 工作流已设置 `TZ: Asia/Shanghai`——否则 runner 默认 UTC，会导致**日志时间显示错误**和**补签日期算错一天**。脚本内部也用 `beijing_now()` / `beijing_today()` 强制北京时间，双保险。

### ⚠️ 令牌状态与安全（重要）
- 脚本每次续期都会**轮换刷新令牌**并写入 `wb_refresh_tokens.json`。
- 工作流内置安全判断：**仅在「私有仓库」中**把 `wb_refresh_tokens.json` 提交回仓库；**公开仓库会自动跳过**，避免 RT 泄露。
- ⚠️ **GitHub 不允许修改 Fork 仓库的可见性**（提示原文：*For security reasons, you cannot change the visibility of a fork*）。所以想要「私有仓库 + 令牌持久化」，**请不要用 Fork**，改用以下任一方式：

  **方式 A：Import（推荐，最省事）**
  1. 打开 <https://github.com/new/import>
  2. 在 *Your old repository's clone URL* 填入 `https://github.com/L0NE-6/WorkBuddy-Daily`
  3. 新仓库名称自取，可见性选 **Private**
  4. 点 **Begin import**，等导入完成即可

  **方式 B：手动上传**
  1. 新建一个 **Private** 仓库
  2. 上传 `workbuddy_daily.py`、`workbuddy_login.py`、`requirements.txt`、`README.md`
  3. 手动创建 `.github/workflows/workbuddy.yml`（内容照抄本仓库）

  两种方式得到的是**独立仓库**（不是 Fork），令牌才能安全持久化、续期不中断。

- 若继续使用**公开仓库**（含公开 Fork），令牌不会持久化，**每次运行都依赖 `WORKBUDDY_REFRESH_TOKEN` 这个 Secret 提供最新 RT**——需自行保证其不过期（RT 一般 30 天滚动，建议每月更新一次）。

### ⏰ 私有仓库 / Import 后定时不触发（issue #43）

手动 `Run workflow` 成功、但 `schedule` 不跑，按这个顺序排查：

1. **默认分支**：GitHub 的 `schedule` 只在仓库默认分支上生效。Import 后如果默认分支还是 `master`，而 workflow 只在 `main`，定时永远不会触发。
2. **Actions 开关**：`Settings → Actions → General` 确认允许 Actions；`Actions` 页选中 `🌱 WorkBuddy Daily`，若提示 disabled 点 **Enable workflow**。
3. **Fork 限制**：Fork 仓库默认禁用定时 workflow，必须在 Actions 页手动启用；私有仓库建议用 Import/手动上传，不要用 Fork。
4. **60 天无活动**：GitHub 会自动停用长期无活动仓库的 `schedule`；手动运行一次或 push 一个 commit 可重新激活。
5. **cron 是 UTC**：北京时间要减 8 小时，例如 `17 23 * * *` 是北京时间次日 07:17。
6. **看 Actions 记录**：如果只有 `workflow_dispatch` 记录、没有 `schedule` 记录，基本就是上面 1/2/3/4 之一，不是脚本问题。
7. **schedule 是 best-effort**：GitHub 官方不保证准点，整点前后高负载时可能延迟数分钟到数小时，甚至跳过；v3.40 默认已避开整点，但仍不能保证准点。需要精确时间请用 `workflow_dispatch` 或外部调度触发。

---

## 🔐 登录工具：短信验证码 / 浏览器授权获取 Token

> 没有 AT/RT？用这个工具**一条命令**拿到。

```bash
python workbuddy_login.py                    # 交互式短信登录
python workbuddy_login.py 13800000000        # 指定手机号
python workbuddy_login.py 13800000000 123456 # 指定手机号+验证码（跳过等待）
python workbuddy_login.py --browser          # 浏览器授权登录（不发短信；12155 限流时用）
python workbuddy_login.py --verify           # 登录后额外验证 RT 是否可用
python workbuddy_login.py --retry 0          # 关闭 12155/429 自动重试（默认等 60 秒重试 1 次）
```

**流程**：输入手机号 → 自动发送短信验证码 → 输入收到的验证码 → 服务端直接下发 Token → 本地校验 AT/RT 结构 → 输出 `手机号:AT:RT`。RT 不是合法 JWT 时会直接拒绝输出，不会把坏凭据写进变量。

浏览器授权模式（`--browser`）：脚本向官方申请插件授权链接 → 在浏览器打开并用微信扫码/官方页面登录 → 脚本轮询拿到 AT/RT 并输出同一行 `手机号:AT:RT`；全程不发短信，支持 `--no-open`（只打印链接）与 `--timeout`（默认等待 300 秒）。

### ⚠️ 12155「验证码请求频繁」到底是什么？

`12155`（HTTP 429）是**出口 IP 限流**，不是你这个手机号最近发过验证码：

- 服务端在**手机号校验之前**就按来源 IP 拒绝：空手机号返回 `10001 phone is required`；非法号码（如 `1`，不可能收到短信）在未限流的 IP 上会走到 Keycloak 校验（`keycloak SPI returned status=400`），连续请求后同一 IP 开始返回 `12155`，过一会儿/换一个出口 IP 又恢复。
- 同一个出口 IP 上任何人请求过验证码都会占配额，所以**共享出口**（代理/VPN、公司/校园网 NAT、GitHub Actions 共享 runner IP）很容易出现「自己没发过却提示频繁」。
- 插件接口 `/v2/plugin/login/send-sms` 本身不需要图形验证码 / captcha token / device token；网页登录页的滑块验证码属于另一套 OneID 登录接口（`/signin/phone/sms`），与插件登录无关。纯 HTTP 侧没有「补个验证码参数」的解法。

**处理方式（按优先级）：**

1. **不发短信**：`python workbuddy_login.py --browser`，用浏览器完成官方授权/扫码登录，不受短信接口 IP 限流影响。
2. **换出口 IP**：关掉代理/VPN，或切手机热点后重试；GitHub Actions 共享 IP 属于高频共享出口，建议在本机登录后把 `手机号:AT:RT` 填进 Secret。
3. **等待重试**：等 60 秒以上再试，不要连续点击。脚本默认在 12155/429 时等待 60 秒自动重试 1 次（`--retry N` / `--retry-wait 秒` 可调，`--retry 0` 关闭）。

```
╔══════════════════════════════════════════════╗
║ 🔐 WorkBuddy 短信验证码登录工具 (插件接口版)   ║
╚══════════════════════════════════════════════╝
[1/5] 准备登录...
  ✅ 目标: https://www.workbuddy.cn
[2/5] 发送短信验证码到 13800000000 ...
  ✅ 验证码已发送 (有效期 300 秒)
  📱 请输入收到的验证码: ******
[3/5] 提交登录...
  ✅ 登录成功!
[4/5] 校验凭据结构...
  ✅ AT: JWT typ=Bearer length=...
  ✅ RT: JWT typ=Offline length=...
  ✅ 身份: 13800000000 | AT 过期: 2026-12-11 08:30
[5/5] 完成!

════════════════════════════════════════════════════════════
✅ 将下面的值追加到 WORKBUDDY_REFRESH_TOKEN 变量
════════════════════════════════════════════════════════════
13800000000:eyJhbGciOiJSUzI1NiIs...很长...:eyJhbGciOiJIUzUxMiIs...也很长...
════════════════════════════════════════════════════════════
📁 结果已保存到: wb_login_result.json
```

**输出**：结果同时保存到 `wb_login_result.json`（已被 `.gitignore` 屏蔽，不会提交）。

> 💡 拿到这行 `手机号:AT:RT` 后，直接粘贴到青龙的 `WORKBUDDY_REFRESH_TOKEN` 变量或 GitHub Secrets 即可，主脚本会自动续期、永不过期。若登录工具提示 RT 结构无效，先不要复制任何内容，重新登录或反馈脱敏后的长度/字段信息。
>
> 🛠️ **实现说明**：短信登录走官方**插件登录接口** `/v2/plugin/login/send-sms` 与 `/v2/plugin/login/token`；浏览器授权登录走 `POST /v2/plugin/auth/state?platform=workbuddy` → 浏览器打开 `authUrl` → 轮询 `GET /v2/plugin/auth/token?state=...`（等待中返回 `11217`），由服务端直接下发 `accessToken` / `refreshToken`，**不再解析 Keycloak 登录页表单**；输出前还会校验 JWT 三段结构、typ 和国内签发域，避免 `12153 token format error` 被带到后续任务。

---
## 🐧 青龙本地登录

> 青龙面板里跑不了交互式登录（要在终端敲手机号、验证码），所以单独拆了一个**免交互**的青龙版登录工具：`qinglong_local_login.py`。先把手机号写入青龙环境变量 `WORKBUDDY_PHONE`，再分两次执行：

```bash
# 第 1 步：发送短信验证码
task qinglong_local_login.py -- send

# 第 2 步：把验证码写入仅当前用户可读的文件，
# 设置 WORKBUDDY_SMS_CODE_FILE 指向该文件，然后提交登录
task qinglong_local_login.py -- login
```

**流程**：第 1 步向 `WORKBUDDY_PHONE` 对应账号发送验证码 → 收到短信后把验证码写入受保护文件，并通过 `WORKBUDDY_SMS_CODE_FILE` 提供给第 2 步；也支持 `WORKBUDDY_SMS_CODE` 或 stdin。服务端下发 Token 后会先刷新并校验 AT/RT，再写入 `WORKBUDDY_STATE_DIR`（未设置时用脚本同级目录）下的 `wb_credential.txt`（文件权限 `0600`，日志只打掩码）。若面板配了 `QL_CLIENT_ID` / `QL_CLIENT_SECRET`，会自动把凭据写进环境变量 `WORKBUDDY_REFRESH_TOKEN`（多账号：同一手机号覆盖、不同手机号保留）并删除本地临时文件；没配的话，把 `wb_credential.txt` 里那行 `手机号:AT:RT` 手动贴进变量即可。

> ⚠️ 验证码、AT、RT 一律不打进日志；两次调用之间不要超过 300 秒，否则验证码过期要重发。`12155`（HTTP 429）是**出口 IP 限流**，不是该手机号发送次数超限：等 60 秒以上或换网络再试；也可在本机用 `python workbuddy_login.py --browser` 浏览器授权登录（不发短信），把输出的 `手机号:AT:RT` 填进 `WORKBUDDY_REFRESH_TOKEN`。

---

## 🔑 如何获取变量值（首次必看）

> 目标：拿到一行 `手机号:AT:RT`，其中 AT / RT 都是 **`eyJ` 开头的明文 JWT**。

### ✅ 方式 A（推荐）：登录工具（短信 / 浏览器授权）

```bash
python workbuddy_login.py            # 短信验证码登录
python workbuddy_login.py --browser  # 短信 12155 限流时：浏览器授权/扫码登录，不发短信
```

走官方插件登录接口，由**服务端直接下发明文** `accessToken` / `refreshToken`，跑完直接输出一行可粘贴的 `手机号:AT:RT`。不受下面「加密信封」影响 👇

### 🖥️ 方式 B：从桌面端认证文件里取（旧版客户端）

1. **安装并登录** WorkBuddy 桌面端
2. 用记事本打开下面这个文件（`AppData` 是隐藏文件夹，地址栏直接粘贴路径）：
   ```
   C:/Users/你的用户名/AppData/Local/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info
   ```
   > ℹ️ 新版桌面端文件名是 `workbuddy-desktop-ai.info`（旧版为 `workbuddy-desktop.info`），两个都看一下即可。
3. 在文件里搜索 `accessToken` 和 `refreshToken`，各自后面跟一串 **`eyJ` 开头**的长字符串，那就是 **AT** 和 **RT**
4. 按格式拼一行，多账号写多行：
   ```
   1XXXXXXXXXX:eyJhbGciOiJSUzI1NiIs...很长...:eyJhbGciOiJIUzUxMiIs...也很长...
   ```

> ⛔ **WorkBuddy 5.6.2+ 的重要变化**：客户端默认强制开启 **AtRestEncryption**，认证文件里的 `accessToken` / `refreshToken` **不再是明文**，而是 AES-256-GCM 加密信封：
> ```json
> { "auth": { "accessToken": { "$wbEncrypted": 1, "envelope": "……base64……" } } }
> ```
> 解密密钥**不落盘**（只驻留客户端进程内存），所以这种值**没法直接拿来用** —— 脚本会明确告诉你「这是加密信封，需改用 workbuddy_login.py」。
>
> **自检**：值以 `{"$wbEncrypted"` 开头（或含 `"envelope"`）＝ 信封，不可用；以 `eyJ` 开头 ＝ 明文，可用。
>
> **解法**：用方式 A（`python workbuddy_login.py`）；或临时在旧版本客户端上登录后按方式 B 取。
>
> 💡 **想「免粘贴、直接读本机客户端会话」？** 社区项目 `88lin/workbuddy-auto-signin`（★近千、同样单文件）内置了「用本机 WorkBuddy 自带的 Electron 运行时解密 `sym-v1` 信封」的实现（密钥不落盘，只在子进程内存中用 Node `crypto` 做 AES-256-GCM），需本机装有对应版本客户端。本仓库走的是环境变量 + 短信登录（不碰加密文件），两者可互为备用。

> ⚠️ AT 和 RT 之间用**英文冒号 `:`** 分隔；等号后面的引号不要带
> ⚠️ **RT 是你唯一的续期凭据，泄露了别人就能操作你的账号**

---

## ⌨️ 命令行参数

```bash
python workbuddy_daily.py                # 全流程：续期 → 查询 → 任务 → 领奖
python workbuddy_daily.py --refresh      # 仅刷新所有账号 Token
python workbuddy_daily.py --query        # 仅查询积分/用量/成长
python workbuddy_daily.py --sign-retry-only # 只处理已到点的签到补签
python workbuddy_daily.py --no-desktop   # 跳过桌面任务（非 Windows 默认走指纹上报，此参数可彻底跳过）
python workbuddy_daily.py --only 3       # 只跑第 3 个账号
python workbuddy_daily.py --gap 2.0      # 写动作间隔秒数（默认 1.5，最低 1.0）
python workbuddy_daily.py --tasks checkin,travel     # 只跑白名单子任务
python workbuddy_daily.py --skip-tasks lottery,redeem # 跳过指定子任务
python workbuddy_daily.py --mp-gap 15    # mp 对话事件间隔（默认 45s，上游要求真人节奏）
```

---

## 🧰 可选工具

### 💰 积分到期报告（主脚本内置 + credits_report.py）

主脚本的积分查询会自动读取 `get-user-resource` 的 `Accounts`，在余额行下直接显示月度套餐清零和活动赠送积分到期时间；`credits_report.py` 仍可用于独立推送和更长窗口报告。

显示余额组成与每笔积分的到期时间（月度套餐月底清零、活动赠送 30 天逐笔到期），支持 Bark / WxPusher 推送：

```bash
python credits_report.py --cn                          # 国内版，多账号
python credits_report.py --intl "备注|AT|uid|RT"       # 国际版
python credits_report.py --cn --wx                     # 追加 WxPusher 推送
python credits_report.py --cn --bark                   # 追加 Bark 推送
```

> 只读查询，不会改动账号状态；`--days N` 可调整到期预警窗口（默认 7 天）。

### 🔁 签到日志转发（daily_forward.py）

在 Actions 跑完签到后，读取 `gh run view <RUN_ID> --log` 的日志，重建每个账号的签到报告并按需转发：

```bash
gh run view <RUN_ID> --log > daily.log
python daily_forward.py daily.log --wx
```

> 适合临时补发或统一转发已有日志；主脚本已内置 WxPusher，日常直接配环境变量即可。

---

## 🔧 环境变量

| 变量 | 必填 | 说明 |
| :--- | :---: | :--- |
| `WORKBUDDY_REFRESH_TOKEN` | ✅ | 多账号刷新令牌，换行分隔，格式 `手机号:AT:RT`（AT 可留空）。首次运行自动生成 `wb_refresh_tokens.json` 并持续维护 |
| `PUSHPLUS_TOKEN` | ⬜ | 可选，内置 PushPlus 推送，运行结果推到微信 |
| `BARK_URL` | ⬜ | 可选，Bark 推送（iOS），如 `https://api.day.app/xxxxxxxx`（自建服务器换域名即可） |
| `WXPUSHER_APP_TOKEN` | ⬜ | 可选，WxPusher 应用令牌（`AT_` 开头），[官网](https://wxpusher.zjiecode.com) 创建应用后获得 |
| `WXPUSHER_UID` | ⬜ | 可选，WxPusher 用户 UID（`UID_` 开头，扫码关注后查看），多个用逗号/分号分隔 |
| `SERVERCHAN_SENDKEY` | ⬜ | 可选，Server酱 微信推送（[官网](https://sct.ftqq.com) 免费获取，免费额度每天 5 条）。`sctp` 开头的 SendKey 会自动走方糖专属通道 |
| `WORKBUDDY_NOTIFY` | ⬜ | 可选，推送策略：`always`（默认，每次运行都推）/ `fail`（仅本轮有异常时推：签到未确认、账号异常中断）/ `0`（关闭推送） |
| `WECOM_WEBHOOK` | ⬜ | 可选，企业微信群机器人。填完整 webhook URL，或只填 key（自动补全域名） |
| `DINGTALK_WEBHOOK` | ⬜ | 可选，钉钉群机器人。安全设置选「自定义关键词」时，标题里带该词即可；选「加签」则再加 `DINGTALK_SECRET` |
| `DINGTALK_SECRET` | ⬜ | 可选，钉钉加签密钥（`SEC` 开头那串） |
| `TELEGRAM_BOT_TOKEN` | ⬜ | 可选，Telegram 机器人令牌（@BotFather 创建机器人后给） |
| `TELEGRAM_CHAT_ID` | ⬜ | 可选，Telegram 接收会话 id（私聊、群组或频道；群/频道为负数） |
| `FEISHU_WEBHOOK` | ⬜ | 可选，飞书群机器人 webhook（完整 URL，或只填 hook token 自动补全域名） |
| `FEISHU_SECRET` | ⬜ | 可选，飞书加签密钥（机器人安全设置选「签名校验」时填） |
| `QL_CLIENT_ID` + `QL_CLIENT_SECRET` | ⬜ | 可选（**青龙 2.18+ 用面板默认通知时必填**）：面板 →「应用授权」→ 新建应用，勾选 **system** 权限，把 client_id / client_secret 填进来 → 脚本换令牌后调 `PUT /open/system/notify` |
| `QL_URL` / `QL_DIR` / `QL_TOKEN` | ⬜ | 可选：面板地址（默认 `http://127.0.0.1:5700`）/ 数据目录（默认 `/ql`）/ 旧版面板 token；旧版自动读 `$QL_DIR/config/auth.json` 与 `$QL_DIR/data/config/auth.json` |
| `WORKBUDDY_TASKS` | ⬜ | 可选，**白名单**：只跑列出的子任务（逗号/空格/顿号分隔，大小写不敏感） |
| `WORKBUDDY_SKIP_TASKS` | ⬜ | 可选，**黑名单**：跳过列出的子任务（与白名单可叠加，黑名单优先） |
| `WORKBUDDY_CAMPAIGN_CODES` | ⬜ | 可选，额外活动码（逗号/空格分隔）；与内置活动码、官方 banner 自动发现结果合并去重 |
| `WORKBUDDY_MP_GAP` | ⬜ | 可选，mp 对话事件之间的间隔秒数（默认 `45`） |
| `WORKBUDDY_ACTIVITY_STATE` | ⬜ | 可选，每日活跃上报的本地去重文件路径（默认 `workbuddy_activity_state.json`） |
| `WORKBUDDY_ACTIVITY_CHAT_FALLBACK` | ⬜ | 可选，热力图仍为 0 时是否补一次真实对话（默认开启） |
| `WORKBUDDY_ACTIVITY_FORCE_CHAT` | ⬜ | 可选，强制真实对话模式：不发合成事件，直接调免费模型完成一次对话点亮活跃地图（默认关闭，等价 `--activity-force-chat`） |
| `WORKBUDDY_SKIP_CAMPAIGN_APP` | ⬜ | 可选，`1` = 跳过星巴克活动里会真跑对话的「解锁 App 强大能力」任务（避免产生 `Simple greeting test` 会话，少 100 积分） |
| `WORKBUDDY_BENEFIT_STATE` | ⬜ | 可选，补偿/礼包本地期次防重文件路径（默认 `workbuddy_benefit_state.json`） |
| `WORKBUDDY_STATE_DIR` | ⬜ | 可选，状态文件目录（令牌库 `wb_refresh_tokens.json`、`WORKBUDDY_ACCESS_TOKEN.txt`、补偿防重等的默认落点）。不设＝脚本同级目录（原行为）；容器部署、脚本目录只读，或升级会覆盖脚本目录时，指向持久目录可避免轮换后的令牌库被一并替换 |
| `WORKBUDDY_SIGN_RETRY` | ⬜ | 可选，签到瞬时失败补签状态文件路径（默认 `workbuddy_sign_retry.json`）；仅保存 UID 哈希，不保存凭据或用户标识 |
| `WORKBUDDY_MAKEUP_MAX_PER_RUN` | ⬜ | 可选，每轮最多补签几张（默认 `1`，最高 `10`） |
| `WORKBUDDY_TIME_BUDGET` | ⬜ | 可选，每个账号的时间预算秒数（默认 `480`），总预算 = 预算 × 账号数；每个账号开始前检查剩余总预算，不够就跳过并在汇总里说明；设 `0` 关闭预算 |
| `WORKBUDDY_RETRY_BACKOFF` | ⬜ | 可选，网络异常重试退避秒数表，逗号分隔（默认 `5,15,30`） |
| `WORKBUDDY_CHECKIN_RECHECK_DELAY` | ⬜ | 可选，签到 429「请求处理中」回查前的等待秒数（默认 `3`） |

> 🎛️ **子任务开关怎么用？** 任务完成后领到的积分有**一个月有效期**，一次全领完容易放过期。
>
> ```bash
> # 只保留每日型任务（签到 + 旅行），其余成长任务留到以后想做时再放开
> WORKBUDDY_TASKS=checkin,travel
>
> # 反过来：全都做，只跳过大转盘与连登兑换
> WORKBUDDY_SKIP_TASKS=lottery,redeem
> ```
>
> 代号：成长任务直接用 `task_code`（如 `chat_5`、`expert_5`、`black_cat`、`Sequential_Tasks_5`）；活动任务用 `annual_report`（2026 年度报告活动）与 `campaign_center`（活动中心）；玩法/流程用别名 `checkin` `travel` `lottery` `redeem` `gift` `makeup` `badges` `blindbox` `buddy_info` `desktop`。
>
> 被跳过的任务**不会执行、也不会被领奖**（在列表里保持未完成）；`first_buddy` 与 accept/领奖流程不受过滤影响。
>
> ⚠️ **别把「使用类」任务全关掉**：成长中心页面上那块「今日活跃 / 热力墙」是由**使用行为**（对话、文档、桌面等任务产生的事件）点亮的，**签到只给积分、不点热力墙**。若白名单里没有这类任务，页面会显示「开始使用以点亮今日热力墙」——那是活跃度、不是签到失败（签到状态看日志里的「签到连签 / 累计」即可）。
>
> 想两者兼得，保留**一个**使用类任务即可，例如：
>
> ```bash
> WORKBUDDY_TASKS=checkin,travel,chat_5     # 签到 + 旅行 + 1 次对话（点亮热力墙）
> ```
>
> 脚本在检测到「一个使用类任务都没保留」时会直接打印 ⚠️ 提醒，不会再让人误会成签到失败。

> ⚠️ **日志出现 `token format error`（或 `12153`）怎么办？** 说明服务端认为你给的 RT 不是它签发的合法格式。脚本会先做一次**本地凭据体检**（不联网）并打印结论：
>
> | 体检输出 | 含义与处理 |
> | :--- | :--- |
> | `RT 的 typ=Bearer（应为 Offline）` | **AT/RT 写反了**——顺序必须是 `手机号:AT:RT` |
> | `RT 不是 eyJ 开头的三段式 JWT` | 被截断，或带了引号/空格/换行/中文冒号 |
> | `签发域是 …，不是 CN 站` | 粘成了国际版或其他应用的 token（CN 站合法签发域是 `www.codebuddy.cn/auth/realms/copilot`） |
> | 值是 `{"$wbEncrypted":1,…}` 或含 `"envelope"` | **新版客户端加密信封**（5.6.2+ AtRestEncryption）——解密密钥不落盘（只在客户端进程内存），改用 `python workbuddy_login.py` 短信登录取明文 |
>
> 另外两种体检看不出来的情况：③ 该 RT 已被其他工具（面板/网关/另一台机器）轮换过；④ 粘的是 `CodeBuddyExtension\Data\Public\auth` 里**别的应用**的 token。最稳的做法：`python workbuddy_login.py` 重新登录拿最新一行。

> ⚠️ **日志出现 `invalid_grant: refresh token revoked` 怎么办？** 这不是格式错误，而是服务端已经轮换或撤销了这个 RT，旧 RT 不能再使用。青龙用户请把 `WORKBUDDY_STATE_DIR` 指到持久目录（例如 `/ql/data/workbuddy_state`），确认同一账号没有两个定时任务或两台机器同时续期；然后重新运行 `python workbuddy_login.py`，把最新输出的 `手机号:AT:RT` 更新到环境变量。公开 Actions/Fork 不会提交轮换后的 `wb_refresh_tokens.json`，需要手动维护 Secret；私有仓库或持久状态目录才会自动保存新 RT。若更新后仍立即报 revoked，先检查是否有其他工具正在使用同一账号。

---

## 🧭 任务结果语义

WorkBuddy 的任务和活动使用多种服务端状态，脚本统一按以下语义输出：

| 结果语义 | 含义 |
| :--- | :--- |
| `CLAIMED` / 已领取 | 本轮完成领取，并有回执或后态证据 |
| `ALREADY` / 已完成 | 运行前或运行中确认任务已结算 |
| `PENDING` / 可领取 | 服务端明确任务可执行或奖励可领取 |
| `INACTIVE` / 未下发 | 当前账号没有该任务或活动未开启 |
| `AUTH_EXPIRED` | Token、Cookie 或账号登录态失效 |
| `MANUAL_REQUIRED` | 关注公众号、微信绑定、扫码等必须人工完成 |
| `FAILED` | 业务失败、HTTP 失败、回读未确认或异常 |

任务快照中的“已完成/已领奖”属于中性跳过；只有服务端回执、状态翻转、余额变化或任务详情回读才能证明本轮成功。

---

## 📦 任务清单

> 单账号每轮按服务端下发逐项核对：**当前为 26 项 = 24 项自动 + 2 项需人工（关注公众号 / 关注公众号与视频号）**；脚本覆盖能力共 **47 项**（云端 23 + 小程序 7 + PC 灵感 1 + 互动玩法 8 + 每日签到 1 + 小程序活动 6 + 活动中心 1 + 年度报告 1）。
>
> 📌 另有 **微信公众号关注任务**（`wb_wechat_oa_subscribe_task`）——需真人扫码关注满 24 小时，脚本会检测并提示，不自动完成。
>
> 📦 **已归档**（活动结束 / 服务端已下架，代码移出主脚本 → [`archive/`](archive/)）：开学季活动（4 项 + 幸运大转盘）、校园日 `school_season`、公益专家 `Expert_Philanthropy`。

### ☁️ 成长中心任务（23 项云端 · 全自动）

| # | 任务 | 说明 |
| :-: | :--- | :--- |
| 1 | 设计创意模式 | 真实对话 + 桌面链（`wbx_design_canvas_task_create` / `_open`） |
| 2 | 探索优秀灵感 | `playbook_cta_click` + `playbook_prompt_send`（JOIN 真实会话） |
| 3 | 桌面端对话 | Windows 真实桌面 / 非 Windows 指纹上报（**无需真实桌面端**） |
| 4 | 尝鲜热门技能 | Windows 真实桌面 / 非 Windows 指纹上报（**无需真实桌面端**） |
| 5 | 体验资料库 | web 域点击事件 |
| 6 | 腾讯轻量云专家 | 真实对话 + 桌面链（`has_expert`）+ `actual_use(mode:LOCAL)` |
| 7 | 和平精英主题 | 主题目录取真 `resource_key` + `appearance_skin_apply` 遥测 |
| 8 | 发现应用 | Buddy 五连事件链；`Buddy_APP_Click`（体验发现应用，5.12.3 指纹）已登记，新 code 按标题动态识别兜底 |
| 9 | 企鹅教师助手 | Buddy 五连事件链 |
| 10 | GLM-5.2模型对话 | 真实 AI 对话 |
| 11 | 和AI聊天5次 | 真实 AI 对话 |
| 12 | 夜猫子活动 | 真实对话 + 23:00-08:00 窗口 · **每日1次×累计3天** |
| 13 | 召唤3次专家团 | 真实团队对话 + 遥测 |
| 14 | 召唤5次专家 | expert 事件上报 |
| 15 | 使用5个模板 | 服务端真实场景 id（`/console/as/support/scenes`）+ 事件组上报 |
| 16 | 设置自动化任务 | 真实 rrule 定时对象形状 + automation 事件上报 |
| 17 | 领取Buddy | 领养链路（+300c+8e） |
| 18 | `WorkBuddy_Valorant` | 无畏契约拼豆专家真实对话 + 召唤链 + `actual_use(mode:LOCAL)` |
| 19 | `expert_use_maidehao` | 卖得好（中国电商运营专家，`ex_GDl31WahyIH0`，v1.0.1） |
| 20 | `expert_use_douyinyin` | 斗音音（抖音策略师，`ex_FbY5nlWTqDod`，v1.0.2） |
| 21 | `expert_use_shangjia_xuanchuan` | 商家宣传设计师（商家宣传页与海报设计师，`ex_Weo3x2EZuSDm`，v1.6.0） |
| 22 | `expert_use_bowangwang` | 播旺旺（直播电商教练，`ex_WZY136wV5aMt`，v1.0.2） |
| 23 | `skill_share` | 官方 Open Platform 创建真实技能分享渠道 + `skill_share_channel_action` 事件链 + 进度回读 |
| — | ~~工作台搭建师~~ | ⚠️ **服务端已下线**（脚本仍兼容，出现时会自动处理） |

> 🔗 **前置条件**：`first_buddy`（领取Buddy）是其余云端任务的登记前置——服务端对**没有 Buddy 实例**的账号会拒绝这些任务的 accept（`prerequisite not met: first_buddy (no buddy instance)`）。脚本已把领养链路提到云端任务最前面，并在 accept 报前置错误时**自动补跑前置再重试登记**。
>
> ⏳ **任务有效期**：部分任务由服务端下发 `valid_start` / `valid_end`（例如 `Buddy_App_QQ` 至 **2026-10-10**、`Hp_Appearance` 至 2026-11-02、`Expert_lighthouse` 至 2026-11-13、四个 `expert_use_*` 至 **2026-11-20**），过期后不再能领取。脚本每次运行会读取任务行并做两件事：`locked=true`（未到上线时间）直接跳过并给出解锁日；最终补领后按**终态未完成/未领奖**（不含 `claimed`、`claimed=true` 和本轮已确认领奖回执）检查 7 天内到期 / 已过期任务并打印 ⏰ 提醒，避免用开跑前快照误报。
>
> 🔎 **三源任务发现**：桌面 `/v2/activity/growth/tasks`、小程序 `/v2`、等级族无 `/v2` 的 `/activity/growth/tasks` 并不互为超集。国内版主脚本仍负责三源发现与分类；国际版 `workbuddy_intl_daily.py` 默认只读发现并核对等级任务，只有 `--experimental-intl-tasks` 才会尝试执行 `first_chat / skill_installed / expert_summoned / template_used` 并回读，事件成功不代表结算；`wechat_linked` 始终标记为客户端操作。

### 📦 已归档（不占主脚本）

| 归档项 | 状态 | 说明 |
| :--- | :--- | :--- |
| 🏫 开学季活动（4 项 + 幸运大转盘） | 活动已结束 | 2026 开学季 9 月下旬收尾，服务端 `in_period=false`；当时 4 项可自动任务均已到账（`claimed`），学生认证为人工项 |
| 📱 校园日 `school_season` | 任务已下架 | mp 任务列表不再下发（+100 积分 +5 能量，奖励当时已入账） |
| 🤝 公益专家 `Expert_Philanthropy` | 服务端已下架 | 本就需要真实捐款，脚本从不下发 |

> 代码原文移入 [`archive/school_season_2026.py`](archive/school_season_2026.py)（只作留档，不参与日常运行）。若官方重开同类活动，把归档实现按新接口核对后搬回主脚本即可。


### 📱 链式成长任务（Tasks_1~6 小程序 + Task_7 PC · 全自动 · 每日解锁）

| # | 任务 | 奖励 | 判定依据 |
| :-: | :--- | :--- | :--- |
| 1 | `Sequential_Tasks_1` 完成 1 次对话 | +100 积分 +5 能量 | mini `chat_request_send` |
| 2 | `Sequential_Tasks_2` 选中专家并完成对话 | +200 积分 +5 能量 | mp 指纹 `expert_actual_use` |
| 3 | `Sequential_Tasks_3` 完成 5 次对话 | +300 积分 +5 能量 | 逐条累加，自动补差额 |
| 4 | `Sequential_Tasks_4` 创建 1 个定时任务 | +100 积分 +5 能量 | mp 指纹 `automated_task_create_suc`（`mode=CLOUD`，无 rrule 对象） |
| 5 | `Sequential_Tasks_5` 使用 1 次 GLM5.2 | +100 积分 +5 能量 | mini chat + 模型字段 |
| 6 | `Sequential_Tasks_6` 完成 10 次对话 | +100 积分 +5 能量 | 同 Tasks_1/3 形状，target=10 |
| 7 | `Sequential_Tasks_7` 体验灵感功能 | **+500 积分** +5 能量 | PC 限定：默认列表/accept、桌面 `playbook_cta_click` + `playbook_prompt_send`、默认列表回读、Web 领奖 |

> 🔗 **链式机制**：Tasks_1~7 完成一环后**次日零点**解锁下一环。脚本支持两种判据：任务行 `locked=true`（未到上线时间）→ 直接跳过并打印解锁日；错过时才靠 accept 返回的 `task locked until <日期>` 兜底。两种情况都不会被当成失败。
>
> ⏱️ **真人节奏**：Tasks_1/3/5/6 的 mp 对话判据按 **45s±10s 逐条上报**，可用 `--mp-gap` / `WORKBUDDY_MP_GAP` 调整。Task_7 是纯事件任务，不调用模型生成，也不需要套用 mp 45 秒节奏。
>
> ✅ 已到账：**Tasks_1~7 全部 claimed**（链式机制逐日自动推进）

> 💡 小程序口径任务需 `X-Client-Platform: miniprogram` 请求头才下发（查询/接受/领奖三处都要），脚本已自动处理。
> 💡 判据上报走小程序指纹头族（`X-Client-Platform: mp-weixin` + `X-Client-Product: workbuddy-mp`），对齐官方 appservice 埋点。

### 🎪 小程序活动任务（星巴克协作 / 记者节福利 · 6 项，全部自动）

小程序原生活动页（`campaign_starbucks_2026` / `campaign_reporter_2026`）的任务不走成长中心，判据在活动域 `https://www.codebuddy.cn/portal/activity/*`，**完成≠到账，必须再调 `claim`**。

> ⚠️ **活动下发判定**：`campaign_*` 活动码**不会**出现在成长中心任务清单（`GET /v2/activity/growth/tasks`）里。活动是否下发只以 `GET /portal/activity/tasks?activity_code=<活动码>` 返回的 `tasks[]` 为准；不要用成长中心清单判断本组任务是否上线。

| 活动 | 任务 | 奖励 | 判定依据 |
| :--- | :--- | :-: | :--- |
| 星巴克协作 | `ai_chat` 与 AI 对话 3 次 | 100 | mp `chat_request_send` × 剩余次数 |
| 星巴克协作 | `expert` 召唤专家并对话 | 100 | mp 专家四连（含专家 `id`） |
| 记者节福利 | `expert_chat` 体验「媒体工作助理」 | 50 | 同上，专家固定 `ex_NaiDbO06Adf3` |
| 记者节福利 | `skill_use` 体验「采访素材整理」 | 50 | `skill_info` + `chat_request_send`（`skillId` + **slug** `interview-material-organizer`） |
| 星巴克协作 | `app` 解锁 App 强大能力 | 100 | 建 agentos 会话 + 一次 `acp/bootstrap` 真跑完一轮对话（4 个请求） |
| 记者节福利 | `desktop_same` 体验「内容发布排期」灵感 | 100 | 桌面域 `playbook_prompt_send` 一条，`id` 用产物目录名 `cnb-content-calendar` |

> 🔑 **技能判据按 slug 认人**：`skillName` 传中文显示名（`采访素材整理`）不计数，必须传 `interview-material-organizer`；`id` 字段同值。
> 🖼️ **页面上下文**：判据信封会并入真机埋点的 `pageURL` / `pageName`（`subpackages/secondary/starbucks-activity-428/index` / `subpackages/journalist-benefit/index`），与小程序端上报同形。
> ⏳ **判据异步落库**：上报后先 3 秒快轮询两轮，未达标再走 10 秒慢轮询一轮；仍未落库只打印 `⏳ 判据延迟未落库` 留给下一轮补领，不判失败。
> 🎁 **领奖**：`POST /portal/activity/tasks/<code>/claim?activity_code=<活动码>`，只有 claim 后**回读到该任务的 `claimed_at`** 才记 `+积分`（回读 4 秒 × 5 次）；未落库打印 `⚠️ 已提交但未回读到 claimed_at，下轮重试`，不把延迟入账误报成成功。
> 🧭 **只认下发的任务**：遍历以活动实际返回的 `tasks[]` 为准，本地 spec 里未下发的任务打印 `⏭️ 未下发/已下线` 并跳过；读取失败（HTTP 非 200、业务码非 0）会先打印 `⚠️ 活动任务读取失败`。排查时请以这条读取失败告警为准，不要把后续未下发/已结束文案单独当作活动真实为空的证据。
> 📱 **`app` 判据是「真会话」不是「事件」**：手机端 App 走的是 agentos 云端会话，判据看会话有没有真跑完一轮对话。所以脚本按 App 身份头（`X-Client-Product: workbuddy-app`）建会话，再用一次 `POST {boxUrl}/acp/bootstrap` 把 `initialize + session/new + session/prompt` 一起提交，只认结构化 `stopReason=end_turn`——`POST /v2/as/conversations/` → bootstrap → `claim`，全程 4 个请求、prompt 只发「你只需要回复"Hi"」。请求启用 TLS 证书校验，sandbox host 限定官方域。补发埋点（`app_login` / `chat_request_send`）、网页会话、真机 APK 事件层复刻都不计数。
> 🖇️ **灵感判据认产物目录名**：`desktop_same` 只认桌面域一条 `playbook_prompt_send`，且 `id` 必须是 `cnb-content-calendar`（注册表 slug `content-calendar`、中文名都不计数），5 秒内到账；无需真跑桌面端、无需同机登录。

### 🎓 2026 年度报告活动（`annual_report` · 1 项，全自动）

活动码 `campaign_annual_2026`，接口在 `https://www.workbuddy.cn/portal/activity/*`（活动期 2026-12-28 ~ 2027-01-12，每账号仅一次）：

| 步骤 | 接口 | 说明 |
| :--- | :--- | :--- |
| 任务状态 | `GET /portal/activity/tasks?activity_code=campaign_annual_2026` | `annual_report` 已 completed/claimed → 不再上报（幂等），只检查余额补抽 |
| 同意协议 | `GET .../agreement/status` → `POST .../agreement` | 未同意先补同意；写接口返回 `12330/12352` 时补同意后重试一次 |
| 上报完成 | `POST .../tasks/report`（`event_code=annual_report_completed`，UUID `event_id`） | 隐藏任务 `annual_report` 自动 completed + claimed，抽奖次数 +1 |
| 抽奖 | `GET .../lottery/profile` → `POST .../lottery/wheel/draw`（UUID `client_token`） | 有 `chances.balance` 才抽；打印奖品名 / 积分 / 剩余次数 |

> 🔁 **幂等与容错**：`event_id` / `client_token` 作幂等键；`12337/12338`（限流/繁忙）重试一次（同一 `client_token`），`12332` 次数不足、`12333` 已领取、`12331` 活动结束、`12334/12354` 无权限均记日志不抛异常。
> 🎛️ 任务过滤：`WORKBUDDY_TASKS=annual_report` 只跑本活动，`WORKBUDDY_SKIP_TASKS=annual_report` 跳过。

### 🎪 活动中心（`campaign_center` · 通用活动任务 + 抽奖）

活动码自动发现，活动一换码也不用改脚本；接口在 `https://www.workbuddy.cn/portal/activity/*`：

| 步骤 | 接口 | 说明 |
| :--- | :--- | :--- |
| 活动码来源 | 内置 `campaign_annual_2026` / `campaign_202612` + `WORKBUDDY_CAMPAIGN_CODES` + `GET /v2/activity/workbuddy/banner` | banner 取 `data.activity_id` 与 `action.url` / `fallback_url` 里的 `activity_code=`；非 0 业务码 / 异常忽略 |
| 活动期判断 | `GET .../config?activity_code=<code>` | `in_period=false` 直接跳过 |
| 任务列表 | `GET .../tasks?activity_code=<code>` | 读 `tasks[]` + `progress[]` |
| 补领奖 | `POST .../tasks/<task>/claim?activity_code=<code>` | `completed_at` 有值（或 `progress >= target_count`）且未 `claimed_at` 才领；`12304/12333/12331` 等容错 |
| 浏览打点 | `POST .../tasks/<task>/viewed?activity_code=<code>` | `need_view` 且未 `viewed_at` 才打点，仅浏览不算完成 |
| 通用抽奖 | `GET .../lottery/profile` → `POST .../lottery/wheel/draw` | 每个在期活动按奖池码查询（`CAMPAIGN_LOTTERY_POOLS`：`campaign_202612` → `campaign_202612_year` / `campaign_202612_month` 逐个尝试），`chances.balance > 0` 才抽；复用年度报告同一套抽奖逻辑（UUID `client_token` 幂等）；`campaign_annual_2026` 的抽奖由 `annual_report` 统一处理，活动中心不重复查 |

> 🎰 **奖池码容错**：活动码不是有效奖池（profile 返回 HTTP 400 `code=1`）时按「无抽奖池」信息降级，不打 ⚠️ 警告。
> 💳 **付费任务自动跳过**：`claim_mode=auto`、`mutex_group=paid_once` 或标题明显是开通/升级/加购/会员类的任务只读跳过，不调 claim。
> 🎛️ 任务过滤：`WORKBUDDY_TASKS=campaign_center` 只跑活动中心；`annual_report` 仍单独控制年度报告隐藏任务。

### 🎮 互动玩法（8 项）

抽奖 · 盲盒 · Buddy 信息 · 派猫猫旅行 · 连签兑换 · 补签卡 · 礼包补偿 · 徽章

> 🔁 **连登管家**：固定按「补签 → 档位兑换 → 抽奖」执行，兑换新增的抽奖次数会在同一轮用完。
>
> 🐾 **猫猫旅行与盲盒**：任务奖励结算后，先用服务端 `record_id` 领取 `arrived` 礼物并回读确认 `idle`，再使用当前 `affordable` 开盲盒，最后按当日名额派出下一趟。旅行中、领奖失败、领取后状态未回到空闲或状态未知时都不会开盒。
>
> 🩹 **补签日历**：使用服务端 `today`、活动上线日和当月边界选择断点，排除 `makeup_dates` 已补日期；默认每轮只补最近一张，补签后刷新连签再执行兑换。
>
> 🎊 **礼包/补偿**：先查 `active / claimed / credit_num`，再按领取回执里的 `credit` 判断本次实际到账；同一账号同一活动期写入本地防重状态，不再重复盲领。

### 🔹 其他

每日签到（先查 `/v2/billing/meter/checkin-activity-status`，活动期且今日未签时再调 `/v2/billing/meter/daily-checkin`）

> ⏳ **分钟级补签队列**：只有签到领取明确返回 `HTTP 500 + code=10001 + “稍后重试”` 才写入本地补签状态。状态按 UID 哈希隔离，从首次失败时刻起在 **第 10 分钟、第 40 分钟**各补一次；每次先查官方签到状态，已签立即清队列。外部 cron 用 `python workbuddy_daily.py --sign-retry-only` 触发，只执行补签，不跑完整任务套件：
>
> ```bash
> # 青龙本地时间；首次全流程后，9-11 点每 10 分钟检查一次补签队列
> 0 9 * * *       task workbuddy_daily.py
> 10-50/10 9-11 * * * task workbuddy_daily.py --sign-retry-only
> ```
>
> `400 + 10001` 企业号拒绝、普通 `429`、`500 + code=10000` 或其他业务错误都不会进入该队列；每次到点尝试都有固定上限，网络异常也不会让同一轮无限重跑，不会用长 `sleep` 占住任务进程。
>
> 🔥 国内版签到后会补发一条 `chat_request_send` 活跃事件，并以成长热力图 `score > 0` 确认真正计分。HTTP 200 但当天仍为 0 时，默认补一次真实对话再回读；仍未计分则不写本地完成标记，下轮继续重试。
>
> 🗺️ **活跃地图 / 热力图只认真实对话时**：默认流程是「先发合成 `chat_request_send` → 回读热力图 → 为 0 再补真实对话」。如果账号的活跃地图只认真实对话（issue #68），加 `WORKBUDDY_ACTIVITY_FORCE_CHAT=1` 或 `python workbuddy_daily.py --activity-force-chat`，脚本会**跳过合成事件**，直接调免费模型 `glm-5.2` 完成一次对话，再用 `score > 0` 回读确认，确认后才写本地完成标记。
>
> 💤 签到回执出现 `credit_delayed=true` 时按“积分待入账”处理，不再当成缺少奖励；签到连签仍读取 `streak_days`，不会与成长热力墙的活跃连签混用。
>
> 🎯 专家体验任务：`WorkBuddy_Valorant` 与 `expert_use_*` 族都走真实对话、召唤和 `actual_use(mode:LOCAL)` 链；市场按职业名分页搜索后必须用 `expert_id` 精确落位，昵称和职业名分别写入 `name / expertTitle`。任务 `jump_url` 里的合法官方专家深链可安全覆盖内置 ID，未来新增的 `expert_use_*` code 也能自动解析。
>
> 🎁 领奖按任务进度扫描，`progress.current >= progress.target` 即补领，不依赖可能延迟或回滚的 `accept_status`。
>
> ✅ 签到网络失败、空回执或业务错误不再打印成“签到成功”。企业形态仍按账号 `enterpriseId` 判定；`11140` 只有在结构化业务码与明确的账号限制文案同时命中时才归类为账号受限，模型级 `rate-limiting` 不会误停账号，正文中的示例也不参与匹配。`token_source` 只表示授权流程，不作为跳过任务的依据。

---

### 📊 汇总

| 分类 | 总数 | 全自动 | 人工/不可做 |
| :--- | :-: | :-: | :-: |
| 成长中心任务（云端） | 23 | 23 | 0 |
| 小程序任务 | 7 | 7 | 0 |
| 小程序活动任务 | 6 | 6 | 0 |
| 活动中心（通用活动任务） | 1 | 1 | 0 |
| 年度报告活动 | 1 | 1 | 0 |
| 互动玩法 | 8 | 8 | 0 |
| 每日签到 | 1 | 1 | 0 |
| 📦 已归档 | 3 类 | — | 开学季活动（含大转盘）· 校园日 `school_season` · 公益专家 `Expert_Philanthropy` |
| **合计** | **47** | **47** | **0** |

> ℹ️ 成长中心任务会随活动更新。脚本内置**未覆盖任务检测**：遇到没适配的新任务会在日志中明确提示。
>
> 📌 另有 2 项需人工：微信公众号关注（`wb_wechat_oa_subscribe_task`）与关注公众号与视频号（`wb_finder_follow`），脚本检测并提示，不自动完成。

---

## 🧠 智能特性

- **📊 全中文报告**：任务代码自动翻译成中文（如 `skill_1` → 尝鲜热门技能），每账号独立分块 + 总计 + 待办分布，一目了然。
- **🔍 未覆盖任务检测**：每次运行扫描成长任务列表，发现脚本尚未适配的新任务会打印 ⚠️ 提示，方便及时更新脚本。
- **⏰ 任务到期预警**：读最终补领后的任务行 `valid_end`，对「未完成/未领奖 + 7 天内到期 / 已过期」的任务打印 ⏰ 提醒，并与推送完成度共用同一份终态数据。
- **♻️ 幂等补缺**：所有任务先查进度再执行，已完成 / 已领取直接跳过，重复运行零副作用。
- **🔗 真实技能分享**：按 WorkBuddy 客户端实证链路调用 Open Platform `asset-shares/c2c/channels`，创建真实分享渠道后再上报 `skill_share_channel_action`；判据固定为 `action=wechat`、`panelAction=success`、`id=channel_id`，只以服务端 `1/1` 和领取回执判定成功。
- **⏰ 智能续期**：距上次刷新 > 10 天或 AT 7 天内过期才刷新，避免无谓轮换。
- **🔄 API 重试**：网络错误 / 5xx 自动指数退避重试 3 次；`--gap` 可调写动作间隔防频控。
- **🎛️ 子任务开关**：`WORKBUDDY_TASKS`（白名单）/ `WORKBUDDY_SKIP_TASKS`（黑名单）可自由裁剪要执行的子任务（含玩法），被跳过的任务不会被完成也不会被领奖——适合把积分分摊到后面几个月领。
- **🔗 稳定设备指纹**：每账号稳定派生 machineId/sessionId/qimei36；国内桌面 UA、版本、commit、releaseDate、CPU/内存与 5.12.3 分发包口径对齐（2026-12 起「发现应用」类任务要求电脑端 ≥ 5.12.3）。
- **🔄 续期头对齐**：CN refresh 带当前 AT 的 `Authorization: Bearer ...`、`X-Request-ID`、`X-User-Id`、`X-Domain`；AT/uid 缺失时保持旧的纯 RT 刷新形态，不伪造身份。
- **💰 积分明细口径**：`credits_report.py` 的 `get-user-resource` 带分页 / 产品码 / 状态 / 到期时间窗，按 `CycleCapacityRemain[Precise]` 与 `CapacityType=4` 区分月度资源；旧 `CapacityRemain` 回包仍可读。
- **📡 多域上报**：桌面域 + Web 域 + 小程序域三通道事件上报，完整覆盖所有任务类型。
- **🧹 网页会话收尾**：真实对话成功即 `stop`、失败再 `delete`，避免占满上游 10 条活跃会话；命中 10105 时自动清理同任务前缀的旧会话后重试。
- **📋 进度感知**：只上报缺口数量的事件，不重复提交已完成的进度。
- **✅ accept 双重校验**：解析接口逐任务状态 + 回读验证 + 未落账自动逐个重试（服务端存在「请求成功但未登记」的形态）。
- **🧩 前置依赖自动补救**：accept 逐项 `message` 里解析 `prerequisite not met: <任务>`，先补跑前置任务（如首只 Buddy 领养）再重试登记，新账号不再卡在一批任务未落账。
- **🎯 真实会话 id**：专家/技能类任务的 `requestId` / `messageId` 取自真实对话的服务端消息 id（`cmb-` 形态），并对齐 `has_expert` / `mode: LOCAL` 口径——上游 panel 三账号实测点亮 `Expert_lighthouse`。
- **🎁 领奖口径对齐**：连登奖励按服务端 `redemption_status` 判定档位（已领不重发请求），实物奖自动提示填写收货地址。
- **📈 签到读数 + 到期预警**：签到后读签到活动状态，报告给出**签到连签天数 / 累计积分 / 距下一次连签奖励的天数**；距活动 `end_time` ≤7 天或活动已关闭时给出 ⚠️ 提示（避免“活动结束才发现收入断档”）。
- **🧭 两种连签分开显示**：日志/推送统一写成「签到连签N天 | 活跃连签N天」——前者是积分签到活动（`checkin-activity-status.streak_days`），后者是成长中心热力墙（`growth/streak`，由使用事件驱动；成长任务全部领完后常为 0，属正常不属故障）。
- **🧭 生态口径对齐**：画布 / 灵感走真实对话 + 桌面链，主题目录动态取真 `resource_key`，自动化任务用真实 rrule 对象；抽奖（`lottery/summary`）与兑换（`redeem/summary`）均带备用接口口径。
- **🛡️ 单账号隔离 + 凭据体检**：续期前先本地体检 RT/AT（`typ=Offline`、签发域 `codebuddy.cn`、三段式），把 `token format error` 翻译成「粘反了 / 粘错文件 / 被截断」；运行中成长接口返回 401 时会先用该账号 RT 续期一次并重试，刷新仍失败才判登录失效；任一账号异常只跳过该账号，**不会中断整轮运行**。
- **📦 活动下线就归档**：已结束/已下架的限时任务（开学季、校园日）不再常驻主脚本，代码移入 [`archive/`](archive/) 留档，主脚本只保留在跑的任务。
- **🌙 夜猫子规则对齐**：官方为「每日 1 次 × 累计 3 天」，脚本有响应即停；若当前任务列表已不下发 `black_cat`，直接提示并跳过，不会硬跑三次夜聊。
- **🎁 自动补领奖**：按 `progress.current >= progress.target` 扫描，已达标未领的任务会自动补领，不依赖可能延迟或回滚的 `accept_status`。
- **📱 小程序协议对齐**：公共 base 使用 2.4.0，专家/灵感事件按官方发射点保留 2.2.8；`conversationId` 使用 UUID v4，`requestId` 使用 32 hex 毫秒前缀，不再携带项目缩写前缀。
- **⏱️ mp 真人节奏 + accept 后回读**：对话判据逐条 45s±10s（对齐上游反作弊实测，避免「先计数后被整体回滚」）；accept 后重读真实 `target`，`target<=0` 时有界等待下发，不再按 1 猜测或冒领。
- **🔁 瞬时错误有界重试**：每日签到 / 余额 / 用量对网络抖动与 5xx 做 2s/4s 退避重试（最多 2 次），业务错误（如「今天已签到」）不重试；只有签到 `500 + 10001 + 稍后重试` 会进入 10/40 分钟跨进程补签队列。
- **📢 多渠道推送**：PushPlus、Bark、WxPusher、Server酱、企业微信、钉钉和**青龙面板默认通知**，配了哪个推哪个，互不影响。
  企业微信/钉钉只需一个 webhook；青龙用户连 webhook 都不用填——脚本自己从面板拿令牌调通知接口，**新版旧版都兼容**：
  · **青龙 2.18+**（不再写 auth.json）：配 `QL_CLIENT_ID` / `QL_CLIENT_SECRET`（应用授权，勾选 **system** 权限）→ `GET /open/auth/token` 换令牌 → `PUT /open/system/notify`；
  · **旧版**：`QL_TOKEN` 变量，或自动读 `$QL_DIR/config/auth.json`（2.18 前）/ `$QL_DIR/data/config/auth.json`（2.18 数据目录）里的 token → `/api/system/notify`（`/api/system/message` 也会试，鉴权头/查询参数都兼容）。

---

## 🧠 设计原则

- **任务快照先行**：先读取账号任务和活动状态，再决定执行与领取；
- **服务端回读**：签到、任务、积分、能量、抽奖和兑换均以后态为准；
- **幂等优先**：已完成任务不重复提交，已领取奖励不重复 claim；
- **账号隔离**：多账号独立 Session、独立任务状态和错误边界；
- **人工任务单列**：公众号、微信绑定、扫码等不伪装自动化成功；
- **凭据永续**：支持 Token 刷新与本地状态持久化，但不把凭据写入日志；
- **诚实报告**：未下发、跳过、人工、失败、回读未确认分别展示；
- **最小依赖**：青龙只需上传脚本并安装必要依赖。

---

## ⚙️ 特别之处

- **📦 单文件自包含**：专家市场数据、PushPlus 推送全部内置，**无需任何外部模块**，部署零负担
- **☁️ 多云部署**：青龙面板 / GitHub Actions / 本地 Windows 均可运行
- **🏪 内置专家市场**：直接拉取专家团 / 普通专家 / 模板场景，网络异常时自动使用内置兜底数据
- **📊 全中文报告**：任务代码自动翻译为中文名称，每个账号独立分块 + 总计 + 待办分布
- **🔄 续期节奏**：距上次刷新 > 10 天 或 AT 7 天内过期 → 自动刷新（离线会话 30 天失效）
- **♻️ RT 轮换**：每次刷新都会换发新令牌并立即保存，形成**永续循环**
- **🖥️ 桌面换血**：自动备份并切换桌面端认证文件，跑完还原，全程无需人工
- **🧩 幂等安全**：重复运行只补缺口，不重复领取
- **📁 数据文件**：见下方「数据文件说明」
- **➕ 新增账号**：变量末尾追加一行 `手机号:AT:RT`，下次运行自动并入

---

## 🗂️ 数据文件说明

| 文件 | 说明 | 提交 |
| :--- | :--- | :---: |
| `wb_refresh_tokens.json` | 账号令牌库（RT / AT + 续期时间），**自动生成与维护** | ❌ 已屏蔽 |
| `WORKBUDDY_ACCESS_TOKEN.txt` | 由令牌库重建的 AT 文件（`@` 分隔） | ❌ 已屏蔽 |
| `wb_login_result.json` | `workbuddy_login.py` 登录结果（含真实 Token） | ❌ 已屏蔽 |
| `workbuddy_activity_state.json` | 每日活跃上报本地去重状态 | ❌ 已屏蔽 |
| `workbuddy_benefit_state.json` | 补偿/礼包活动期本地防重状态 | ❌ 已屏蔽 |
| `_meta.json` / `_skillhub_meta.json` | 桌面端技能本地元数据（`~/.workbuddy/skills`） | 仅本机 |
| `*.log` | 运行日志 | ❌ 已屏蔽 |

---

## 📊 推送报告示例

```
📊 各账号运行报告

👤 账号1  账号1
   💰 主套餐剩余980积分(共1000,已用20)
   📊 共12类资源，本月已使用3456次
   🌱 等级3 | 签到连签7天 | 活跃连签7天 | 能量120
   🧭 任务行: 桌面5 / 小程序3 / 等级5
   ⏳ 桌面任务未完成: 桌面端对话、尝鲜热门技能

👤 账号2  账号2
   💰 主套餐剩余500积分(共1000,已用500)
   📊 共12类资源，本月已使用1200次
   🌱 等级5 | 签到连签30天 | 活跃连签0天 | 能量300
      ℹ️ 活跃连签=0 属正常：它由成长中心「使用事件（热力墙）」驱动，与积分签到无关
   🧭 任务行: 桌面5 / 小程序3 / 等级5
   ✅ 桌面成长任务已全部完成！

📊 ══ 总计 ══
👥 共2个账号，桌面成长任务完成 10/10 项

   · 桌面端对话（1个账号待完成）
   · 尝鲜热门技能（1个账号待完成）

🕐 2026-09-27 07:05
```

> ℹ️ `完成 x/y` 只统计桌面成长任务 `/v2/activity/growth/tasks`；小程序任务、活动任务和等级任务会在各自区域单独执行或标记。任务行数量用于说明三套接口本次实际返回了多少行，不会把等级任务混进桌面完成率。

---

## 📁 目录结构

```
WorkBuddy-Daily/
├── .github/
│   └── workflows/
│       └── workbuddy.yml        # GitHub Actions 定时工作流
├── workbuddy_daily.py           # 国内版主脚本（签到/任务/玩法，单文件自包含）
├── workbuddy_login.py           # 国内版登录工具（短信验证码换 Token）
├── qinglong_local_login.py      # 青龙本地登录（免交互，两步命令换 Token）
├── workbuddy_intl_daily.py      # 国际版每日活跃 + 只读等级任务状态
├── workbuddy_intl_login.py      # 国际版设备授权登录工具
├── credits_report.py            # 可选：积分余额与到期报告
├── daily_forward.py             # 可选：签到日志重建与转发
├── requirements.txt             # 依赖（仅 requests）
├── .gitignore                   # 屏蔽凭据/运行数据
├── assets/                      # 资源（打赏收款码）
├── archive/                     # 已归档：活动结束/服务端已下架的限时任务（如开学季）
├── CHANGELOG.md                 # 更新日志
├── LICENSE                      # MIT 许可证
└── README.md
```

---

## 🏢 企业版账号说明

企业版账号（桌面端认证文件里带非空 `enterpriseId`）**没有个人成长体系**：上游对签到一律返回
`400 code 10001`「企业账号不支持该操作」，成长域端点一律 `403`「growth system is only
available for personal users」（2026-10-07 实测口径）。脚本会**自动识别并跳过**签到与全部
成长/互动任务，只做令牌续期与查询，不再把这种情况误报成「凭据失效」。

> 企业额度不在个人「资源包」体系内（`get-user-resource*` 对企业号返回空 `Accounts`），主脚本不查询企业额度。
>
> `credits_report.py` 只在 store 条目显式带 `enterpriseId` 时查询
> `/v2/billing/meter/get-enterprise-user-usage`（404 回退网页无 `/v2` 路径），
> `limit_num/limitNum = -1` 显示为不限量；企业账号不执行每日签到。
> 主脚本归一后的账号结构不携带 `enterpriseId`，因此不做 JWT / `token_source`
> 猜测式企业识别。

---

## 📦 版本与发布
- **当前发布版**：`v75`（2027-01-02，修复活动中心抽奖奖池码与年度报告抽奖重复检查）· **脚本版本**：`v3.69` · **登录工具**：`v2.2`

- **每次更新单独发一个 Release**：编号 `v1` → `v2` → `v3` …依次递增，**历史版本保留可下载，不覆盖、不合并**（方便回看与回退）

- Release 标题括号里是**脚本自身的版本号**（如 `v3（脚本 v3.3）`、`v4（脚本 v3.4）`），与文件头、日志里的版本一致
- 每个 Release 都带完整包 zip、各脚本单文件与 `SHA256SUMS.txt` 校验文件，按需下载即可
- 下载页：<https://github.com/L0NE-6/WorkBuddy-Daily/releases>；青龙 / Actions 想固定版本就下对应 Release 的资产，想跟最新就用仓库 `main`

---

## 🔒 隐私说明

脚本**不含任何账号、手机号、Token 或设备信息**，所有凭据均由环境变量（或 GitHub Secrets）注入。请妥善保管你的 `wb_refresh_tokens.json`、`WORKBUDDY_ACCESS_TOKEN.txt`、`wb_login_result.json`——这些文件均已被 `.gitignore` 屏蔽，**切勿手动提交**。

---

## ⚠️ 免责声明

本项目仅供 **学习与个人自动化** 使用。请遵守 WorkBuddy 服务条款，使用风险自负。

---

## ☕ 支持与投喂

脚本是**完全免费、无广告、无任何功能限制**的（本仓库与发布包也不含你的任何数据）。
如果它确实帮你省了时间、多领了积分，欢迎请我喝杯咖啡 —— **纯自愿，不影响任何功能**，也不影响我在 Issue 里的响应速度 🙌

<p align="center">
  <img src="assets/donate-wechat.png" width="260" alt="微信赞赏码" />
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="assets/donate-alipay.jpg" width="260" alt="支付宝收款码" />
</p>
<p align="center"><sub>💚 微信支付（左） &nbsp;|&nbsp; 💙 支付宝（右，支持信用卡 / 花呗）</sub></p>

> ⚠️ 收款码仅用于向作者自愿赞赏。任何第三方以代下载、代部署、内部资源或会员群为由收费，均与作者无关，请停止付款并保留证据。

> 💡 **不花钱也能帮上很多忙**：点个 ⭐ Star、提一个带日志的 Issue、发一个 Pull Request、或者把脚本分享给需要的朋友 —— 这些同样是最好的支持。

---

## 💬 反馈与贡献

遇到问题、有功能建议，或者发现了更好的实现方式，欢迎：

- 提交 [Issue](https://github.com/L0NE-6/WorkBuddy-Daily/issues) —— 报 bug、提需求
- 发起 [Pull Request](https://github.com/L0NE-6/WorkBuddy-Daily/pulls) —— 直接贡献代码

> 提 Issue 时如果能附上**运行日志**和**复现步骤**，定位会快很多 🙏

---

## ✦ 星轨 Star Trail

> 每一次 Star 都是一枚信号灯。这里记录 WorkBuddy Daily 与社区一起走过的轨迹，也提醒我继续把自动化做得更稳、更透明。

<a href="https://star-history.com/#L0NE-6/WorkBuddy-Daily&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=L0NE-6/WorkBuddy-Daily&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=L0NE-6/WorkBuddy-Daily&type=Date" />
    <img alt="WorkBuddy Daily Star Trail" src="https://api.star-history.com/svg?repos=L0NE-6/WorkBuddy-Daily&type=Date" />
  </picture>
</a>

---

<div align="center">
  <sub>L0NE-6 · DAILY SIGNAL &nbsp;|&nbsp; 点个 <b>Star</b>，让下一轮自动化有迹可循 ✨</sub>
</div>
