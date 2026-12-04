# -*- coding: utf-8 -*-
"""Google AI Pro 免费试用叠加 · 最小可执行版

    python run.py                     # 扫描 + 拉起 0 元收银台
    python run.py --scan              # 只扫描
    python run.py --serial 192.168.31.1:5555

流程：连设备 → root → 起 frida-server → 推计费模块 → 查 18 个候选 SKU
      → 只留「首期 0 元」的试用 → 按时长排序 → 一次性塞进同一个收银台。
成交那一下由人点：收银台【订阅】→ 确认页再【订阅】。
"""

import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE / "tools"
LIB = HERE / "lib"
ADB = str(TOOLS / "adb.exe") if (TOOLS / "adb.exe").is_file() else "adb"

SKUS = [
    "g1.2tb.ai.18months_eft", "g1.2tb.ai.15months_eft", "g1.2tb.ai.12months_eft",
    "g1.2tb.ai.9months_eft", "g1.2tb.ai.6months_eft", "g1.2tb.ai.4months_eft",
    "g1.2tb.ai.3months_eft", "g1.2tb.ai.2months_eft", "g1.2tb.ai.1month_eft",
    "g1.2tb.ai.subs_variant", "g1.5tb.ai.12months_eft", "g1.5tb.ai.6months_eft",
    "g1.30tb.ai.12months_eft", "g1.play.2tb.ai", "g1.play.2tb.ai.student",
    "g1.play.ai", "g1.ai.2tb.12months_eft", "g1.ai.5tb.12months_eft",
    "g1.gemini.2tb.12months_eft",
]
EXCLUDE_MONTHS = 15.0          # 15 个月档拉起收银台会失败，直接不进候选
PORTS = ("16384", "7555", "16416", "16448", "62001", "21503")

_PERIOD = re.compile(r"P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?")


def sh(*args, timeout=60):
    try:
        p = subprocess.run([ADB] + list(args), capture_output=True, timeout=timeout)
        return (p.stdout or b"").decode("utf-8", "ignore").strip()
    except Exception:
        return ""


def online():
    out = sh("devices")
    return [l.split("\t")[0].strip() for l in out.splitlines()[1:] if "\tdevice" in l]


def connect(serial):
    if serial:
        sh("connect", serial, timeout=15)
    if online():
        return True
    for port in PORTS:
        sh("connect", "127.0.0.1:%s" % port, timeout=10)
        if online():
            return True
    return bool(online())


def months(period):
    m = _PERIOD.fullmatch(str(period or "").strip())
    if not m:
        return 0.0
    y, mo, w, d = (int(x or 0) for x in m.groups())
    return y * 12 + mo + w * 7 / 30.0 + d / 30.0


def label(x):
    if abs(x - round(x)) < 0.01:
        n = int(round(x))
        return "%d 个月(%d 年)" % (n, n // 12) if n % 12 == 0 and n >= 12 else "%d 个月" % n
    return "%.1f 个月" % x


def main():
    argv = sys.argv[1:]
    scan_only = "--scan" in argv
    serial = os.environ.get("G1_SERIAL", "")
    if "--serial" in argv:
        i = argv.index("--serial")
        if i + 1 < len(argv):
            serial = argv[i + 1]

    os.environ["ADB_PATH"] = ADB if ADB != "adb" else ""
    print("adb    : %s" % ADB, flush=True)
    if not connect(serial):
        sys.exit("[X] 没找到设备：先启动模拟器，开 ROOT + ADB；或 --serial IP:端口")

    sys.path.insert(0, str(LIB))
    import plan_a_device as dev
    dev.ensure_network = lambda: None            # 保留设备代理，别把 NAT 网络清掉

    import multiline_ultra as M
    with M.FridaBridge() as bridge:
        print("[1/3] 查询 %d 个候选 SKU …" % len(SKUS), flush=True)
        offers = bridge.query(SKUS)
        print("      返回 %d 条 offer" % len(offers), flush=True)

        trials, seen, dropped = [], set(), []
        for row in offers:
            prod, token, phases = row.get("product"), row.get("token"), row.get("phases")
            if not prod or not token or prod in seen or not isinstance(phases, list) or not phases:
                continue
            head = phases[0]
            try:
                if int(head.get("micros") or -1) != 0:      # 首期不为 0 → 不是免费试用
                    continue
            except (TypeError, ValueError):
                continue
            m = months(head.get("period"))
            if m <= 0:
                continue
            seen.add(prod)
            item = {"product": prod, "offerId": row.get("id") or "(base)",
                    "token": token, "months": m}
            dropped.append(item) if abs(m - EXCLUDE_MONTHS) < 0.01 else trials.append(item)

        trials.sort(key=lambda x: x["months"])
        for d in dropped:
            print("      跳过 15 个月档：%s" % d["product"], flush=True)
        if not trials:
            sys.exit("[X] 这个账号没有可用免费试用（多半是已有活跃订阅，或计费国家不对）")

        print("\n[2/3] 可用试用（短的在前）：", flush=True)
        for i, t in enumerate(trials, 1):
            print("      %-3d %-30s %-16s %s" % (i, t["product"], t["offerId"], label(t["months"])))
        print("      共 %d 份，最长 %s" % (len(trials), label(trials[-1]["months"])), flush=True)

        if scan_only:
            print("\n（--scan：不拉起收银台）")
            return 0

        items = [{"product": t["product"], "offerToken": t["token"], "keep": False} for t in trials]
        print("\n[3/3] 拉起收银台，共 %d 份 …" % len(items), flush=True)
        bridge.launch({"action": "launch", "stage": "stack-trials", "oldToken": "",
                       "items": items,
                       "expectedProducts": [t["product"] for t in trials]})

        print("""
---------------------------------------------------------------
收银台核对：
  • 标题「Google AI Pro (5 TB) + 加购内容」
  • 今天应付必须是 JP¥0 / US$0.00（费用为 0）
  • 「以及另外 N 个」是折叠，不是漏项

然后手动：
  1. 点【订阅】
  2. 出现确认页（各份时长 + 「XX 之前取消」）→ 再点一次【订阅】
  3. 等「正在处理」结束，这 15 秒别断网
---------------------------------------------------------------""")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
