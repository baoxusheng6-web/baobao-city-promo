#!/usr/bin/env python3
"""圆弧城市宣传片组装脚本（通用模板）。

用法：
    python3 scripts/assemble_template.py <city_config.json> <工作目录> <输出.mp4>

    - city_config.json : 城市配置（见 templates/city_config.example.json）
    - 工作目录         : 存放 clips/ 及中间 wav 的目录，脚本会在其中生成
                         score_full.wav / ambient_full.wav 等临时文件
    - 输出.mp4         : 成片路径

说明：
    30 条动态镜需先按 SKILL.md 生成到 <工作目录>/clips/，文件名含 clip-XX。
    字体自动检测，可用环境变量 CJK_FONT_BOLD / CJK_FONT_REGULAR 覆盖。
"""
import glob
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from fonts import load as load_font
from score import synth

W, H, FPS = 1920, 1080, 25
XF = 4  # 段间溶解帧数


def spaced(text, spacing):
    """在字间插入全角空格，用于宽字距标题。"""
    return text.replace(" ", "").replace("", " ").strip()


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    cfg_path, base, out = sys.argv[1:4]
    with open(cfg_path, encoding="utf-8") as fh:
        cfg = json.load(fh)

    title = cfg.get("title", "中国")
    city = cfg.get("city", "")
    closing = cfg.get("closing", "千年" + city)
    seal = cfg.get("seal", city[:2] if city else "中国")
    intro_lines = cfg.get("intro_lines", [])
    opening_scene = int(cfg.get("opening_scene", 1))
    chapters = cfg.get("chapters", [])
    food_scenes = set(int(x) for x in cfg.get("food_scenes", []))
    labels = {int(s["n"]): s["label"] for s in cfg.get("scenes", [])}
    need = max([int(s["n"]) for s in cfg.get("scenes", [])] or [0])
    if not labels or [int(s["n"]) for s in cfg["scenes"]] != list(range(1, need + 1)):
        print(f"[warn] scenes 编号需为 1..{need} 连续且完整，当前 {len(labels)} 条")

    os.makedirs(base, exist_ok=True)

    def clip_path(n):
        hits = sorted(glob.glob(os.path.join(base, "clips", f"*clip-{n:02d}-*.mp4")))
        if not hits:
            raise FileNotFoundError(f"缺少 clip-{n:02d}：请在 {base}/clips/ 放置对应动态镜")
        return hits[0]

    def read_frames(n, dur, start=0.3):
        cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur + 0.3),
               "-i", clip_path(n), "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        raw = subprocess.check_output(cmd)
        cnt = len(raw) // (W * H * 3)
        frames = [np.frombuffer(raw[i * W * H * 3:(i + 1) * W * H * 3],
                                dtype=np.uint8).reshape(H, W, 3).copy()
                  for i in range(cnt)]
        want = int(round(dur * FPS))
        while len(frames) < want:
            frames.append(frames[-1].copy())
        return frames[:want]

    def text_layer(text, size, spacing, color):
        font = load_font(size, bold=True)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        widths = [tmp.textlength(c, font=font) for c in text]
        tw = int(sum(widths) + spacing * (len(text) - 1)) + 16
        th = int(size * 1.4)
        mask = Image.new("L", (tw, th), 0)
        d = ImageDraw.Draw(mask)
        x = 8
        for c, w in zip(text, widths):
            d.text((x, 4), c, font=font, fill=255)
            x += w + spacing
        layer = Image.new("RGBA", (tw, th), color + (0,))
        layer.putalpha(mask)
        shadow = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(5)).point(lambda a: int(a * 0.4)))
        out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        out.alpha_composite(shadow, (2, 3))
        out.alpha_composite(layer, (0, 0))
        return out

    def add_label(frame, text, alpha=1.0, size=54, y=104):
        top = frame[:60].reshape(-1, 3).mean(axis=0)
        lum = float(top @ np.array([0.299, 0.587, 0.114]))
        col = (250, 244, 230) if lum < 150 else (38, 30, 24)
        lab = text_layer(text, size, 18, col)
        if alpha < 1:
            lab.putalpha(lab.split()[3].point(lambda v: int(v * alpha)))
        img = Image.fromarray(frame).convert("RGBA")
        img.alpha_composite(lab, ((W - lab.width) // 2, y))
        return np.asarray(img.convert("RGB"))

    def intro_frames():
        frames = read_frames(opening_scene, 3.6, start=0.2)
        out = []
        for i, f in enumerate(frames):
            t = i / FPS
            img = (f.astype(np.float32) * 0.82).astype(np.uint8)
            img = add_label(img, spaced(title.replace("·", " ")) or "中国",
                            alpha=min(1, max(0, (t - 0.2) / 0.6)), size=96, y=220)
            for j, line in enumerate(intro_lines):
                if t > 1.1 + j * 0.7:
                    img = add_label(img, line.replace(" ", ""),
                                    alpha=min(1, (t - (1.1 + j * 0.7)) / 0.6),
                                    size=46, y=420 + j * 90)
            out.append(img)
        return out

    def chapter_frames(word):
        frames = []
        for i in range(int(0.9 * FPS)):
            t = i / (0.9 * FPS)
            img = Image.new("RGB", (W, H), (24, 16, 10))
            d = ImageDraw.Draw(img)
            d.arc([W // 2 - 620, 240, W // 2 + 620, 980],
                  start=180, end=180 + 180 * min(1, t * 1.6), fill=(216, 168, 96), width=5)
            arr = np.asarray(img)
            arr = add_label(arr, word, alpha=min(1, t * 2.2), size=88, y=430)
            frames.append(arr)
        return frames

    def closing_frames():
        frames = read_frames(opening_scene, 2.2, start=0.6)
        out = []
        for i, f in enumerate(frames):
            t = i / FPS
            img = add_label(f, spaced(closing.replace("·", " ")), alpha=min(1, t / 0.5),
                            size=72, y=150)
            if t > 0.7 and len(seal) >= 2:
                st = Image.new("RGBA", (64, 64), (178, 34, 34, 235))
                d = ImageDraw.Draw(st)
                font = load_font(24, bold=True)
                d.text((8, 4), seal[0], font=font, fill=(250, 244, 230))
                d.text((8, 32), seal[1], font=font, fill=(250, 244, 230))
                base = Image.fromarray(img).convert("RGBA")
                base.alpha_composite(st, (W // 2 + 300, 160))
                img = np.asarray(base.convert("RGB"))
            out.append(img)
        return out

    # 组装时间线
    specs = [("intro", None, 3.6)]
    for ch in chapters:
        specs.append(("chapter", ch["name"], 0.9))
        for n in ch["scenes"]:
            specs.append(("scene", int(n), 1.12 if int(n) in food_scenes else 0.92))
    specs.append(("closing", None, 2.2))

    total_frames = sum(int(round(d * FPS)) for _, _, d in specs) - XF * (len(specs) - 1)
    total = total_frames / FPS
    cuts, acc = [], 0
    for _, _, d in specs:
        cuts.append(acc / FPS)
        acc += int(round(d * FPS)) - XF
    print("frames", total_frames, "dur", round(total, 2), "segments", len(specs), flush=True)

    # 配乐与环境音
    wav = os.path.join(base, "score_full.wav")
    synth(wav, total, cuts)
    amb_parts = []
    for si, (kind, n, dur) in enumerate(specs):
        p = os.path.join(base, f"amb{si}.wav")
        scene = opening_scene if kind in ("intro", "closing") else (n if kind == "scene" else None)
        if scene is None:
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "anullsrc=r=48000:cl=stereo", "-t", str(dur), "-y", p], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.3", "-t", str(dur),
                            "-i", clip_path(scene), "-vn", "-af", "volume=-16dB,aresample=48000",
                            "-ac", "2", "-y", p], check=True)
        amb_parts.append(p)
    with open(os.path.join(base, "amb_list.txt"), "w", encoding="utf-8") as fh:
        for p in amb_parts:
            fh.write(f"file '{p}'\n")
    amb = os.path.join(base, "ambient_full.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", os.path.join(base, "amb_list.txt"), "-c", "copy", "-y", amb], check=True)

    # 逐段写帧进 ffmpeg 管道，避免全帧驻内存
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-i", amb,
           "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0,volume=-2.8dB[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
           "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    tail, written = None, 0
    for kind, n, dur in specs:
        if kind == "intro":
            frames = intro_frames()
        elif kind == "chapter":
            frames = chapter_frames(n)
        elif kind == "closing":
            frames = closing_frames()
        else:
            frames = read_frames(n, dur)
            frames = [add_label(f, labels.get(n, str(n)), alpha=min(1, (i + 1) / 3))
                      for i, f in enumerate(frames)]
        if tail is not None:
            for k in range(XF):
                a = (k + 1) / (XF + 1)
                blend = (tail[k].astype(np.float32) * (1 - a)
                         + frames[k].astype(np.float32) * a).astype(np.uint8)
                proc.stdin.write(blend.tobytes())
                written += 1
            frames = frames[XF:]
        body, tail = frames[:-XF], frames[-XF:]
        for f in body:
            proc.stdin.write(f.tobytes())
            written += 1
        del frames, body
    for f in tail:
        proc.stdin.write(f.tobytes())
        written += 1
    proc.stdin.close()
    proc.wait()
    print("written", written, "rc", proc.returncode)
    assert proc.returncode == 0 and written == total_frames, "组装失败：帧数或退出码异常"
    print("OUT", out)


if __name__ == "__main__":
    main()
