#!/usr/bin/env python3
"""跨平台中文字体定位。

优先级：
1. 环境变量 CJK_FONT_BOLD / CJK_FONT_REGULAR（手动指定）
2. 常见系统的 Noto Serif CJK / 宋体 / 微软雅黑路径
3. PIL 内置字体（仅兜底，字形效果有限，不建议正式出片）

用法：
    from fonts import find_font
    font = find_font(bold=True)   # 返回可直接传给 ImageFont.truetype 的路径
"""

import os

BOLD_NAMES = (
    "NotoSerifCJK-Bold.ttc", "NotoSerifCJKsc-Bold.otf", "NotoSerifCJKsc-Bold.ttc",
    "SourceHanSerifSC-Bold.otf", "msyhbd.ttc", "simhei.ttf", "SimHei.ttf",
    "Songti.ttc", "STSong.ttf", "simsun.ttc", "SimSun.ttc",
)
REGULAR_NAMES = (
    "NotoSerifCJK-Regular.ttc", "NotoSerifCJKsc-Regular.otf", "NotoSerifCJKsc-Regular.ttc",
    "SourceHanSerifSC-Regular.otf", "msyh.ttc", "simsun.ttc", "SimSun.ttc",
    "Songti.ttc", "STSong.ttf",
)

SEARCH_DIRS = (
    "/usr/share/fonts/opentype/noto", "/usr/share/fonts/truetype/noto",
    "/usr/share/fonts/opentype/source-han-serif", "/usr/local/share/fonts",
    "/System/Library/Fonts/Supplemental", "/Library/Fonts",
    os.path.expanduser("~/Library/Fonts"), os.path.expanduser("~/.fonts"),
    "C:/Windows/Fonts", "C:/Windows/Fonts/zh-cn",
)


def find_font(bold=False):
    """返回一个可用的中文字体路径；找不到时返回 None（PIL 将用内置字体）。"""
    env = os.environ.get("CJK_FONT_BOLD" if bold else "CJK_FONT_REGULAR")
    if env and os.path.isfile(env):
        return env

    names = BOLD_NAMES if bold else REGULAR_NAMES
    for directory in SEARCH_DIRS:
        for name in names:
            path = os.path.join(directory, name)
            if os.path.isfile(path):
                return path
    return None


def load(size, bold=False):
    """加载 PIL ImageFont；找不到中文字体时打印提示并用默认字体兜底。"""
    from PIL import ImageFont
    path = find_font(bold=bold)
    if path:
        return ImageFont.truetype(path, size)
    print("[fonts] 未找到中文字体，使用 PIL 默认字体（不建议正式出片）。"
          "请安装 Noto Serif CJK 或设置 CJK_FONT_BOLD / CJK_FONT_REGULAR。")
    return ImageFont.load_default()
