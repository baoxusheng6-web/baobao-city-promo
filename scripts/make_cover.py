#!/usr/bin/env python3
"""封面生成：16:9 横版 + 3:4 竖版。

用法:
    python3 scripts/make_cover.py <地标首帧.jpg> <城市> <副题> <输出目录>

例:
    python3 scripts/make_cover.py frames/scene-01.jpg 北京 "三千年建城 · 八百年建都" out/

字体自动检测，可用环境变量 CJK_FONT_BOLD / CJK_FONT_REGULAR 覆盖。
印章取城市名前两个字（如「北京」「西安」）；三字以上城市请自行调整 seal()。
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from fonts import load as load_font

src_path, city, subtitle, outdir = sys.argv[1:5]
os.makedirs(outdir, exist_ok=True)
src = Image.open(src_path).convert("RGB").resize((1920, 1080), Image.LANCZOS)


def spaced(d, cx, y, text, font, spacing, fill):
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for c, w in zip(text, widths):
        d.text((x + 3, y + 3), c, font=font, fill=(0, 0, 0))
        d.text((x, y), c, font=font, fill=fill)
        x += w + spacing


def seal(img, x, y, s=84):
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + s, y + s], fill=(178, 34, 34))
    f = load_font(int(s * 0.38), bold=True)
    a, b = (city[0], city[1]) if len(city) >= 2 else (city, "")
    d.text((x + s * 0.14, y + s * 0.05), a, font=f, fill=(250, 244, 230))
    d.text((x + s * 0.14, y + s * 0.52), b, font=f, fill=(250, 244, 230))


# 16:9
img = src.copy()
d = ImageDraw.Draw(img)
spaced(d, 960, 150, f"中国·{city}", load_font(150, bold=True), 46, (250, 244, 230))
seal(img, 1420, 170)
spaced(d, 960, 380, subtitle, load_font(52), 10, (245, 230, 200))
img.save(os.path.join(outdir, "cover_16x9.jpg"), quality=92)

# 3:4（背景色采样首帧顶部，避免色带接缝）
bg = tuple(np.asarray(src)[:40].reshape(-1, 3).mean(axis=0).astype(int))
W, H = 1080, 1440
canvas = Image.new("RGB", (W, H), bg)
crop = src.crop((420, 180, 1500, 1080)).resize((W, 900), Image.LANCZOS)
canvas.paste(crop, (0, H - 900))
fade = Image.new("L", (W, 260), 0)
fd = ImageDraw.Draw(fade)
for i in range(260):
    fd.line([(0, i), (W, i)], fill=int(255 * i / 260))
canvas.paste(crop.crop((0, 0, W, 260)), (0, H - 900), fade)
d = ImageDraw.Draw(canvas)
spaced(d, W // 2, 150, "中国", load_font(190, bold=True), 60, (250, 244, 230))
spaced(d, W // 2, 390, city, load_font(190, bold=True), 60, (250, 244, 230))
seal(canvas, 800, 410)
spaced(d, W // 2, 680, subtitle, load_font(44), 6, (245, 230, 200))
canvas.save(os.path.join(outdir, "cover_3x4.jpg"), quality=92)
print("covers done:", outdir)
