#!/usr/bin/env python3
"""撮影用の Chrome（CDP のポート 9333）に Playwright でつなぎ、表示を撮る（learn-private-agent-factory と同じ方法）。

表示の大きさは CSS で 1426x1070、拡大率 1.1 に固定するので、ウィンドウの大きさや前後に関係なく
1568x1177 の PNG になります（design/04「図の撮り方」）。撮影用の Chrome は次のように起動します。

    chrome.exe --user-data-dir=<撮影用のプロファイル> --remote-debugging-port=9333 \
        --remote-allow-origins=http://127.0.0.1:9333 --lang=ja-JP <URL>

使い方:
    uv run --with playwright --with pillow python tools/shoot.py tabs                 # タブの一覧
    uv run --with playwright --with pillow python tools/shoot.py goto URL             # いちばん新しいタブで開く
    uv run --with playwright --with pillow python tools/shoot.py shot ch09/01_graph-list   # raw/clean/ch09/01_graph-list.png
    uv run --with playwright --with pillow python tools/shoot.py eval "JS の式"
"""
import base64
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

W, H, DPR = 1426, 1070, 1.1
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        ctx = p.chromium.connect_over_cdp("http://127.0.0.1:9333").contexts[0]
        if cmd == "tabs":
            for x in ctx.pages:
                print(x.url, "|", x.title())
            return
        pg = [x for x in ctx.pages if not x.url.startswith(("devtools", "chrome"))][-1]
        s = ctx.new_cdp_session(pg)
        s.send("Emulation.setDeviceMetricsOverride", {"width": W, "height": H, "deviceScaleFactor": DPR, "mobile": False})
        if cmd == "goto":
            pg.goto(args[0], wait_until="domcontentloaded")
            pg.wait_for_timeout(4000)
            print(pg.url)
        elif cmd == "eval":
            print(pg.evaluate(args[0]))
        elif cmd == "shot":
            pg.wait_for_timeout(1500)
            out = os.path.join(ROOT, "raw", "clean", args[0] + ".png")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(base64.b64decode(s.send("Page.captureScreenshot", {"format": "png"})["data"]))
            Image.open(out).crop((0, 0, 1568, 1177)).save(out)  # 1426x1.1 は 1569 px になるので規約の 1568 に切る
            print(out)


if __name__ == "__main__":
    main()
