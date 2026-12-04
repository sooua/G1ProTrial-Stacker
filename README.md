<h1 align="center">G1 Pro Trial Stacker</h1>

<p align="center">
  <b>把账号上所有还能用的 Google AI Pro 免费试用，一次性叠进同一个收银台。</b><br>
  面向 Android 模拟器的最小工具：连设备 → 注入 Play Billing → 扫 19 个候选 SKU → 只留首期 0 元的 → 一次拉起收银台。<br>
  今天应付 0，试用时长取最长那份。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/package-4.2_MB-1BA9F5" alt="Package size 4.2 MB">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/frida-16.5.9-00BFB3" alt="frida 16.5.9">
  <img src="https://img.shields.io/badge/Play_Billing-9.1.0-005571?logo=googleplay&logoColor=white" alt="Play Billing 9.1.0">
  <img src="https://img.shields.io/badge/device-MuMu_%7C_LDPlayer_%7C_BlueStacks-2496ED" alt="Android emulators">
  <img src="https://img.shields.io/badge/license-local_research-343741" alt="Local research only">
</p>

<p align="center">
  <b>简体中文</b> · <a href="使用说明.md">使用说明</a> · <a href="提示词.md">提示词</a> · <a href="run.py">run.py</a>
</p>

<p align="center">
  <img src="assets/plan-18months.png" alt="Google One 方案页：18 个月试用期，Google AI Pro (5 TB)，JP¥0/月" width="46%">
  <img src="assets/play-subscriptions.png" alt="Play 订阅页" width="46%">
</p>

## 为什么用它

- **一个入口，零配置。** 双击 `一键开通.bat`：建 venv、装 frida 16.5.9、连模拟器、起 frida-server、推计费模块、扫 SKU、拉收银台，全程不用输序列号。
- **离线自足。** `tools\adb.exe`、`lib\modules\module_910.apk` 都在包里；`frida-server` 不打包（113 MB），首次运行按设备 ABI 自动下 16.5.9，包体压到 4.2 MB。
- **判定写在代码里，不靠人猜。** 试用 = offer 有两个 phase 且 `phases[0].micros == 0`；15 个月档拉起会失败，直接剔除；按时长升序塞进**一次** `launchBillingFlow`。
- **钱由你点头。** 工具只负责把收银台拉起来并核对金额，最后两下【订阅】永远是人点。

## 快速开始

要一台 Windows 10/11、Python 3.10+、已开 ROOT 和 ADB 的模拟器，模拟器里已登录 Google 账号并装好 Play 商店 + Google One，能正常访问 Google。

```cmd
G1ProTrial\
  1) 双击  只扫描.bat        看这个号能拿到哪些试用、分别多长（不下单）
  2) 双击  一键开通.bat      扫描 + 拉起 0 元收银台
  3) 在模拟器里：核对今天应付为 0 → 点【订阅】→ 确认页再点【订阅】→「正在处理」15 秒别断网
```

想用命令行或模拟器在另一台机器上：

```cmd
一键开通.bat --serial 192.168.31.1:5555
.venv\Scripts\python.exe run.py --scan --serial 192.168.31.1:5555
```

不指定 `--serial` 时按 `ADB_PATH`/PATH 找 adb，并依次试 `16384 / 7555 / 16416 / 16448 / 62001 / 21503`。

成功后 Google One 首页「当前方案」变成 **Google AI Pro (5 TB)**，方案页写着「N 个月试用期，¥0/月」。

## 它做了什么

<p align="center">
  <img src="assets/plan-18months.png" alt="18 个月试用期方案页" width="46%">
</p>

```
run.py
 ├─ tools\adb.exe            连设备（--serial，或自动探端口）
 ├─ lib\plan_a_device.py     root 检查 → 起 frida-server（缺则下载对应 ABI）→ 拉起 Play / Google One
 ├─ lib\multiline_ultra.py   把 lib\modules\module_910.apk 注入 Google One 进程，
 │                           拿 BillingClient 查商品、拉起收银台
 └─ run.py                   queryProductDetailsAsync 扫 19 个 SKU
                             → 只留 phases[0] 价格为 0 的试用
                             → 剔除 15 个月档
                             → 按时长升序，一次 launchBillingFlow 全部塞进去
```

- 注入宿主选 Google One（`com.google.android.apps.subscriptions.red`），计费身份由它决定
- 多份 trial 打包购买是 Play 自身允许的：`BillingFlowParams.setProductDetailsParamsList()` 接受多个条目，总价 0
- 每份试用**各自独立续订**，到期日不同；权益上限取最长那份，不是累加
- 收银台带 `FLAG_SECURE`，截图是全黑，属正常；要读内容用 `adb shell uiautomator dump`

## 功能

- **只读扫描**：列出可用试用的 SKU、offer id、时长，不产生任何订单
- **一键叠加**：过滤 + 排序 + 单次拉起，收银台标题形如「Google AI Pro (5 TB) + 加购内容」
- **环境自愈**：缺 venv 自动建、缺 frida 自动装、缺 frida-server 自动下载并按 ABI 推送、Play 没起自动拉起
- **设备选择**：本机端口自动探测，或 `--serial IP:端口` 指定局域网模拟器
- **代理友好**：内置的设备准备流程不会清空 `http_proxy`（原版脚本会，NAT 下等于断网）

## 支持范围

| 组件 | 支持 |
|---|---|
| 系统 | Windows 10 / 11，Python 3.10+ |
| 设备 | MuMu 12、LDPlayer 9、BlueStacks 等，**需 ROOT + ADB**；实测 Android 15 与 Android 12 均可 |
| 主机 frida | 固定 16.5.9（venv 隔离安装），设备端 server 同版本 |
| 计费模块 | Play Billing 9.1.0（`lib\modules\module_910.apk`，随包分发） |
| 账号 | 能查到免费试用 offer 的账号；有活跃 Google One 订阅时新单可能被拒或被顶掉 |

<details>
<summary><b>排错对照</b></summary>

| 现象 | 原因 / 处理 |
|---|---|
| `Billing service unavailable on device` | Play 进程没起。手动打开 Play 商店再跑 |
| `等待 Frida 事件超时：ready` | 主机 frida 与设备 `frida-server` 版本不一致；本包锁 16.5.9，别混用 |
| 没有设备 | 模拟器没开 ADB，或不在本机；加 `--serial IP:端口` |
| `没有可用免费试用` | 试用已用掉 / 有活跃订阅 / 计费国家不在支持列表 |
| 收银台显示「以及另外 N 个」 | 折叠显示，不是漏项 |
| 点订阅后又出现「订阅」 | 那是最终确认页，再点一次 |
| 「正在处理」→「未连接到互联网」 | 成交瞬间断网，订单作废，只能重来 |
| 方案页还是旧额度 | One app 缓存；强停后重开，或等几分钟 |

</details>

## 后续管理

- 每份试用到期会自动转正式价（JP 区 ¥2,900/月起），不想续就在 **Play → 付款和订阅 → 订阅** 单独取消
- 取消订阅 ≠ 立刻失去权益，会用到该份到期日
- 想再加新的一份，等旧的用掉或取消后再跑 `只扫描.bat`

## 支持

- 用法与坑：先看 [使用说明.md](使用说明.md)
- 改逻辑：只有一个驱动脚本 [run.py](run.py)，桥接层在 `lib\`，不要改 `module_910.apk`
- 给模型的那份提示词：[提示词.md](提示词.md)

## 声明

本工具只做一件事：把一个账号**本来就能领的**免费试用，一次性放进同一个收银台。它不伪造支付、不绕过价格、不改动订单金额；成交与否、扣款多少，全部由 Play 收银台显示并由操作者本人确认。

请只用在你自己的账号与可用的支付方式上，并自行留意各份试用的到期日与续订价格。平台策略随时可能变，本文描述的是某一时刻的实测行为。

「Google」「Google One」「Google Play」「Google AI Pro」是 Google LLC 的商标。本项目为独立工具，与 Google 无关联，未获其背书或赞助。

MIT License · 2026
