# -*- coding: utf-8 -*-
"""生成一张配色速查卡：锚点色 + 22 个组件色 + 主图缩略。"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from palette import P, component_colors, contrast

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent

SIMSUN = r"C:\Windows\Fonts\simsun.ttc"
MSYH = r"C:\Windows\Fonts\msyh.ttc"
MSYH_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
MONO = r"C:\Windows\Fonts\consola.ttf"

W, H = 1080, 620


def rgb(value: str):
    text = value.lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


def main() -> None:
    c = component_colors(P)
    canvas = Image.new("RGB", (W, H), (252, 253, 251))
    draw = ImageDraw.Draw(canvas)

    title = ImageFont.truetype(MSYH_BOLD, 30)
    sub = ImageFont.truetype(MSYH, 15)
    label = ImageFont.truetype(MSYH, 13)
    mono = ImageFont.truetype(MONO, 13)
    tiny = ImageFont.truetype(MSYH, 11)

    draw.text((36, 30), P.name, font=title, fill=rgb("#152730"))
    draw.text(
        (36, 72),
        "light · 取色主题 · 主强调 %s / 副强调 %s" % (P.primary, P.secondary),
        font=sub,
        fill=rgb(c["muted"]),
    )

    # 五枚锚点色块
    anchors = [
        ("主强调", P.primary, c["paperBg"]),
        ("副强调", P.secondary, c["paperBg"]),
        ("应用底", c["appBg"], c["ink"]),
        ("阅读纸", c["paperBg"], c["ink"]),
        ("正文", c["ink"], c["paperBg"]),
    ]
    x = 36
    for name, value, ink in anchors:
        box = (x, 112, x + 118, 222)
        draw.rounded_rectangle(box, radius=10, fill=rgb(value), outline=rgb("#d9e2e6"))
        draw.text((x + 14, 128), name, font=label, fill=rgb(ink))
        draw.text((x + 14, 188), value, font=mono, fill=rgb(ink))
        x += 130

    # 主图缩略
    hero_path = BUILD / "sky.png"
    if hero_path.exists():
        hero = Image.open(hero_path).convert("RGB")
        hero = hero.resize((300, 100), Image.LANCZOS)
        canvas.paste(hero, (744, 112))
        draw.rounded_rectangle((744, 112, 1043, 211), radius=8, outline=rgb("#d9e2e6"))
        draw.text((744, 220), "assets/sky.svg", font=tiny, fill=rgb(c["faint"]))

    # 22 个组件颜色
    draw.text((36, 252), "22 个组件颜色", font=ImageFont.truetype(MSYH_BOLD, 16), fill=rgb("#152730"))
    order = list(c.items())
    cols = 6
    cell_w, cell_h = 168, 56
    for index, (key, value) in enumerate(order):
        col, row = index % cols, index // cols
        cx = 36 + col * cell_w
        cy = 286 + row * cell_h
        draw.rounded_rectangle((cx, cy, cx + 34, cy + 34), radius=7, fill=rgb(value), outline=rgb("#d9e2e6"))
        draw.text((cx + 44, cy + 1), key, font=tiny, fill=rgb(c["ink"]))
        draw.text((cx + 44, cy + 17), value, font=mono, fill=rgb(c["muted"]))

    # 对比度摘要
    note = (
        "正文/纸 %.1f · 次要 %.1f · 辅助 %.1f · 弱化 %.1f · 主强调/纸 %.1f · 副强调/纸 %.1f · 按钮字/主强调 %.1f"
        % (
            contrast(c["ink"], c["paperBg"]),
            contrast(c["inkSoft"], c["paperBg"]),
            contrast(c["muted"], c["paperBg"]),
            contrast(c["faint"], c["paperBg"]),
            contrast(P.primary, c["paperBg"]),
            contrast(P.secondary, c["paperBg"]),
            contrast("#f8fbfc", P.primary),
        )
    )
    draw.text((36, H - 54), "对比度：" + note, font=tiny, fill=rgb(c["muted"]))
    draw.text(
        (36, H - 32),
        "参考图只用于取色，包内不含原图；主图 / 霜纹 / 图标 / 徽章均为重新绘制。",
        font=tiny,
        fill=rgb(c["faint"]),
    )

    path = BUILD / "palette_card.png"
    canvas.save(path)
    print(path)


if __name__ == "__main__":
    sys.exit(main())
