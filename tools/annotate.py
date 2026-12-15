#!/usr/bin/env python3
"""撮った画面に注記（赤枠・番号バッジ・ぼかし・減光）を描き、images/chNN/ に書き出す。

注記の指定は tools/chapters.py の ANNOTATIONS にあります（design/04 の「注記」）。
元の画像（注記の前）は Git の外に置きます。既定の置き場所は
raw/clean/ で、--src で変えられます。

使い方:
    python3 tools/annotate.py                 # 指定のある図をすべて描き直す
    python3 tools/annotate.py ch05/02_login   # 指定した図だけ
    python3 tools/annotate.py --src DIR --check  # 元の画像と指定の食い違いだけを調べる

指定の書き方（1 図ぶん）:
    "ch05/02_login.png": {
        "boxes": [                       # 操作の順。番号 1, 2, 3 … が付く
            [x0, y0, x1, y1],            # 位置は元の画像のピクセル（1568x1177）
            {"box": [x0, y0, x1, y1], "badge": "right"},  # バッジの位置 left/right/top/bottom/none
        ],
        "masks": [[x0, y0, x1, y1]],     # ぼかす範囲（撮影時に消し忘れたものだけ）
        "dim": False,                    # True なら枠の外を少し暗くする
    }
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from chapters import ANNOTATIONS  # noqa: E402

RED = (232, 32, 42)
WHITE = (255, 255, 255)
LINE = 4          # 枠の太さ
RADIUS = 6        # 枠の角の丸み
PAD = 6           # 指定より少し外に枠を描く
BADGE = 34        # バッジの直径
GAP = 8           # 枠とバッジの間
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def font(size):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def mosaic(img, box, block=14):
    x0, y0, x1, y1 = [int(v) for v in box]
    region = img.crop((x0, y0, x1, y1))
    w, h = region.size
    small = region.resize((max(1, w // block), max(1, h // block)), Image.BILINEAR)
    region = small.resize((w, h), Image.NEAREST).filter(ImageFilter.GaussianBlur(2))
    img.paste(region, (x0, y0))


def badge_pos(box, where, size):
    x0, y0, x1, y1 = box
    W, H = size
    r = BADGE // 2
    cy = (y0 + y1) // 2
    cx = (x0 + x1) // 2
    if where == "auto":
        where = "left" if x0 - GAP - BADGE >= 0 else ("right" if x1 + GAP + BADGE <= W else "top")
    if where == "left":
        return x0 - GAP - r, cy
    if where == "right":
        return x1 + GAP + r, cy
    if where == "top":
        return x0 + r, y0 - GAP - r if y0 - GAP - BADGE >= 0 else y1 + GAP + r
    if where == "bottom":
        return x0 + r, y1 + GAP + r
    if where == "topleft":
        return x0 - r // 2, y0 - r // 2
    return None


def draw_badge(d, center, n):
    cx, cy = center
    r = BADGE // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED, outline=WHITE, width=2)
    f = font(22)
    t = str(n)
    l, t0, rr, b = d.textbbox((0, 0), t, font=f)
    d.text((cx - (rr - l) / 2 - l, cy - (b - t0) / 2 - t0), t, font=f, fill=WHITE)


def annotate(src, dst, spec):
    img = Image.open(src).convert("RGB")
    for m in spec.get("masks", []):
        mosaic(img, m)
    boxes = []
    for item in spec.get("boxes", []):
        if isinstance(item, dict):
            boxes.append((item["box"], item.get("badge", "auto")))
        else:
            boxes.append((item, "auto"))
    padded = [([b[0] - PAD, b[1] - PAD, b[2] + PAD, b[3] + PAD], w) for b, w in boxes]
    if spec.get("dim") and padded:
        shade = Image.new("L", img.size, 70)
        sd = ImageDraw.Draw(shade)
        for b, _ in padded:
            sd.rounded_rectangle(b, RADIUS, fill=0)
        dark = Image.new("RGB", img.size, (0, 0, 0))
        img = Image.composite(dark, img, shade)
    d = ImageDraw.Draw(img)
    for b, _ in padded:
        d.rounded_rectangle(b, RADIUS, outline=RED, width=LINE)
    numbered = spec.get("numbered", True)
    for i, (b, where) in enumerate(padded, 1):
        if not numbered or where == "none":
            continue
        c = badge_pos(b, where, img.size)
        if c:
            draw_badge(d, c, i)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    img.save(dst, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("figs", nargs="*", help="ch05/02_login のような図の名前（省略時はすべて）")
    ap.add_argument("--src", default=os.path.join(ROOT, "raw", "clean"))
    ap.add_argument("--out", default=os.path.join(ROOT, "images"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    keys = sorted(ANNOTATIONS)
    if a.figs:
        want = {f if f.endswith(".png") else f + ".png" for f in a.figs}
        keys = [k for k in keys if k in want]
        missing = want - set(keys)
        if missing:
            sys.exit("指定がありません: " + ", ".join(sorted(missing)))
    bad = 0
    for k in keys:
        src = os.path.join(a.src, k)
        if not os.path.exists(src):
            print("元の画像がありません:", src)
            bad += 1
            continue
        if a.check:
            continue
        annotate(src, os.path.join(a.out, k), ANNOTATIONS[k])
        print("描きました:", k)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
