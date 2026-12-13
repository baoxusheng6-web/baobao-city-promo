#!/usr/bin/env python3
"""读城市配置 JSON，输出 30 条首帧提示词 + 30 条动态镜提示词（每轮6条分批）。
用法: python3 prompts.py city_config.json > prompts.txt"""
import json, sys

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
scenes = sorted(cfg["scenes"], key=lambda s: s["n"])

print(f"# 《{cfg['title']}》提示词包\n\n## 首帧（30张单图，每批4张并行）")
for s in scenes:
    print(f"\n### scene-{s['n']:02d} {s['label']}")
    print(f"16:9横幅；极端微距特写，{s['subject']}，主体顶部形成巨大平滑凸起圆顶弧面，"
          f"弧顶约在画面高度45%处，主体填满下半幅左右贴边、底部裁切；"
          f"上半部{s['bg']}纯色平坦背景；写实摄影，材质锐利，柔和方向光；"
          f"无文字、无字母、无水印、无logo、无手、无人脸。")

print("\n\n## 动态镜（图生视频，每轮6条，共五轮）")
for i in range(0, len(scenes), 6):
    print(f"\n### 第{i//6+1}轮")
    for s in scenes[i:i+6]:
        print(f"\nclip-{s['n']:02d} {s['label']}（首帧 frames/scene-{s['n']:02d}.jpg）:")
        print(f"Animate this exact first frame, horizontal 16:9. Preserve composition, "
              f"flat solid background and dome arc exactly. {s['motion']}. "
              f"Slow smooth push-in. No text, no subtitles, no watermark, no logo. "
              f"Ambient sound only, no music, no speech. Duration: exactly 5s. Do not extend.")
