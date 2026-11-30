# -*- coding: utf-8 -*-
"""「白羽 · 苍穹」视觉资源：主页插画、霜纹底图、软件图标、欢迎页徽章。

全部为手写矢量/程序绘制的原创图形，只使用调色板推导出的颜色；
参考照片只用来取色，不参与、也不拷进主题包的任何一个文件。
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from palette import Palette, component_colors, hex_to_rgb, mix, lighten, darken

W, H = 1200, 400
SIMSUN = r"C:\Windows\Fonts\simsun.ttc"


def tint(base: str, color: str, amount: float) -> str:
    """在 base 上压 amount（0–1）的 color；与 palettes.py 的 tint 语义一致。"""
    return mix(color, base, amount)


# --------------------------------------------------------------------------
# SVG 公共件
# --------------------------------------------------------------------------


def svg_doc(defs: str, body: str, label: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" width="1200" height="400" '
        f'preserveAspectRatio="xMidYMid slice" role="img" aria-label="{label}">\n'
        f"  <defs>\n{defs}\n  </defs>\n{body}\n</svg>\n"
    )


def vignette(ink: str, strength: float = 0.05) -> tuple[str, str]:
    defs = (
        '<radialGradient id="vig" cx="0.5" cy="0.44" r="0.82">'
        f'<stop offset="0.58" stop-color="{ink}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{ink}" stop-opacity="{strength}"/>'
        "</radialGradient>"
    )
    return defs, f'  <rect width="{W}" height="{H}" fill="url(#vig)"/>\n'


def feather(base, angle_deg: float, length: float, width: float, fill: str, opacity: float,
            spine: str, spine_opacity: float, curl: float = 0.0) -> str:
    """一片带中轴的羽：根部窄、中段宽、尖端收成一点。"""
    angle = math.radians(angle_deg)
    dx, dy = math.cos(angle), math.sin(angle)
    nx, ny = -dy, dx
    tip = (base[0] + dx * length, base[1] + dy * length)
    mid = (base[0] + dx * length * 0.40, base[1] + dy * length * 0.40)
    curl_x, curl_y = nx * curl * length * 0.16, ny * curl * length * 0.16
    left_c = (mid[0] + nx * width, mid[1] + ny * width)
    right_c = (mid[0] - nx * width, mid[1] - ny * width)
    tip_c = (tip[0] - dx * length * 0.12 + curl_x, tip[1] - dy * length * 0.12 + curl_y)
    path = (
        f"M{base[0]:.1f} {base[1]:.1f} "
        f"C{left_c[0]:.1f} {left_c[1]:.1f} {tip_c[0] + nx * width * 0.16:.1f} {tip_c[1] + ny * width * 0.16:.1f} "
        f"{tip[0]:.1f} {tip[1]:.1f} "
        f"C{tip_c[0] - nx * width * 0.16:.1f} {tip_c[1] - ny * width * 0.16:.1f} "
        f"{right_c[0]:.1f} {right_c[1]:.1f} {base[0]:.1f} {base[1]:.1f} Z"
    )
    rachis = (
        f"M{base[0]:.1f} {base[1]:.1f} "
        f"Q{(base[0] + tip[0]) / 2 + curl_x:.1f} {(base[1] + tip[1]) / 2 + curl_y:.1f} {tip[0]:.1f} {tip[1]:.1f}"
    )
    barbs = []
    for index in range(1, 7):
        t = index / 7
        bx = base[0] + dx * length * t + curl_x * t * t
        by = base[1] + dy * length * t + curl_y * t * t
        spread = width * 0.9 * math.sin(math.pi * min(1.0, t * 1.35)) + width * 0.12
        for sign in (-1, 1):
            ex = bx + nx * spread * sign + dx * length * 0.05
            ey = by + ny * spread * sign + dy * length * 0.05
            barbs.append(
                f'<path d="M{bx:.1f} {by:.1f} L{ex:.1f} {ey:.1f}" stroke="{spine}" '
                f'stroke-opacity="{spine_opacity * 0.55:.2f}" stroke-width="0.55"/>'
            )
    return (
        f'    <g><path d="{path}" fill="{fill}" fill-opacity="{opacity:.2f}" '
        f'stroke="{spine}" stroke-opacity="{min(1.0, spine_opacity + 0.06):.2f}" stroke-width="0.9"/>'
        f'<g>{"".join(barbs)}</g>'
        f'<path d="{rachis}" fill="none" stroke="{spine}" stroke-opacity="{spine_opacity:.2f}" stroke-width="0.8"/>'
        "</g>\n"
    )


# --------------------------------------------------------------------------
# 主页插画：光门
# --------------------------------------------------------------------------


def sky_art(p: Palette, c: dict[str, str]) -> str:
    """钢青长厅 + 尽头一道圆形光门 + 几片飘落的羽。

    全部几何图形手写：没有人物、没有照片，也不复刻参考图的构图。
    """
    accent, gold = p.primary, p.secondary
    paper, ink = c["paperBg"], c["ink"]
    hx, hy, hr = 600, 138, 82
    horizon = 300

    deep = mix(accent, "#16313f", 0.55)        # 画面顶部：压暗的钢青
    mid = mix(accent, paper, 0.62)             # 墙面中段
    horizon_tone = mix(accent, paper, 0.18)    # 长厅尽头的光
    floor_top = mix(accent, paper, 0.26)
    floor_bottom = mix(accent, "#1b3542", 0.36)
    line = mix(paper, accent, 0.55)            # 结构线：冷白偏青
    pale_line = mix(paper, accent, 0.25)

    defs = f"""
<linearGradient id="air" x1="0.14" y1="0" x2="0.32" y2="1">
  <stop offset="0" stop-color="{deep}"/>
  <stop offset="0.5" stop-color="{mid}"/>
  <stop offset="1" stop-color="{horizon_tone}"/>
</linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{tint(paper, accent, 0.30)}"/>
  <stop offset="0.34" stop-color="{mix(accent, paper, 0.62)}"/>
  <stop offset="1" stop-color="{mix(accent, '#16313f', 0.72)}"/>
</linearGradient>
<radialGradient id="aura" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0" stop-color="#ffffff" stop-opacity="0.60"/>
  <stop offset="0.42" stop-color="#fdfbf2" stop-opacity="0.26"/>
  <stop offset="1" stop-color="{mix(paper, accent, 0.20)}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="core" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0" stop-color="#ffffff" stop-opacity="0.98"/>
  <stop offset="0.48" stop-color="#fffdf4" stop-opacity="0.78"/>
  <stop offset="1" stop-color="{mix('#fffdf4', gold, 0.25)}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="shaft" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fffdf6" stop-opacity="0.34"/>
  <stop offset="0.7" stop-color="#fffdf6" stop-opacity="0.08"/>
  <stop offset="1" stop-color="#fffdf6" stop-opacity="0"/>
</linearGradient>
<radialGradient id="pool" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0" stop-color="#fffdf8" stop-opacity="0.55"/>
  <stop offset="0.5" stop-color="{mix(paper, accent, 0.22)}" stop-opacity="0.22"/>
  <stop offset="1" stop-color="{mix(paper, accent, 0.22)}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="fog" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0" stop-color="{mix(paper, '#ffffff', 0.4)}" stop-opacity="0.62"/>
  <stop offset="1" stop-color="{mix(paper, '#ffffff', 0.4)}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="beamH" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#fffdf6" stop-opacity="0"/>
  <stop offset="0.5" stop-color="#fffdf6" stop-opacity="0.30"/>
  <stop offset="1" stop-color="#fffdf6" stop-opacity="0"/>
</linearGradient>
<linearGradient id="beamFade" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#ffffff" stop-opacity="0.6"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
</linearGradient>
<mask id="beamMask">
  <rect x="0" y="{hy}" width="{W}" height="{H - hy}" fill="url(#beamFade)"/>
</mask>
{vignette(ink, 0.16)[0]}
"""

    # 顶部的桁架：横梁 + 吊杆
    ceiling = ["  <g>\n"]
    for y, opacity, width in ((18, 0.20, 1.2), (38, 0.14, 1.1), (60, 0.09, 1.0)):
        ceiling.append(
            f'    <path d="M30 {y} L{W - 30} {y}" stroke="{line}" stroke-opacity="{opacity}" '
            f'stroke-width="{width}"/>\n'
        )
    for x in range(80, W, 112):
        ceiling.append(
            f'    <path d="M{x} 12 L{x - 16} 64" stroke="{line}" stroke-opacity="0.10" stroke-width="0.9"/>\n'
        )
    ceiling.append("  </g>\n")

    # 侧墙透视：向光门收拢的细线
    walls = ["  <g>\n"]
    for offset in (-560, -430, -312, -206, -104, 104, 206, 312, 430, 560):
        walls.append(
            f'    <path d="M{hx + offset * 1.7:.0f} {horizon} L{hx + offset * 0.10:.0f} {hy + 26:.0f}" '
            f'stroke="{line}" stroke-opacity="0.20" stroke-width="1"/>\n'
        )
    walls.append("  </g>\n")

    # 地面：横线 + 向灭点收拢的纵线
    floor_lines = ["  <g>\n"]
    for index, y in enumerate((334, 354, 378, 398)):
        inset = 118 - index * 24
        floor_lines.append(
            f'    <path d="M{inset} {y} L{W - inset} {y}" stroke="{pale_line}" '
            f'stroke-opacity="{0.20 - index * 0.03:.2f}" stroke-width="0.9"/>\n'
        )
    for x in (-200, 40, 230, 390, 520, 680, 810, 970, 1160, 1400):
        floor_lines.append(
            f'    <path d="M{hx + (x - hx) * 0.10:.0f} {horizon} L{x} {H + 12}" '
            f'stroke="{pale_line}" stroke-opacity="0.10" stroke-width="0.8"/>\n'
        )
    floor_lines.append("  </g>\n")

    # 光门：光晕、光核、双环
    halo = f"""  <g>
    <circle cx="{hx}" cy="{hy}" r="360" fill="url(#aura)"/>
    <circle cx="{hx}" cy="{hy}" r="{hr + 88}" fill="url(#core)" opacity="0.40"/>
    <circle cx="{hx}" cy="{hy}" r="{hr - 13}" fill="url(#core)"/>
    <circle cx="{hx}" cy="{hy}" r="{hr}" fill="none" stroke="#ffffff" stroke-opacity="0.95" stroke-width="2.4"/>
    <circle cx="{hx}" cy="{hy}" r="{hr + 7}" fill="none" stroke="{mix(gold, '#ffffff', 0.35)}" stroke-opacity="0.55" stroke-width="1.3"/>
    <circle cx="{hx}" cy="{hy}" r="{hr + 13}" fill="none" stroke="#ffffff" stroke-opacity="0.16" stroke-width="1"/>
    <path d="M{hx} {hy - hr - 30} v 18 M{hx} {hy + hr + 12} v 18 M{hx - hr - 30} {hy} h 18 M{hx + hr + 12} {hy} h 18"
          stroke="{mix(gold, '#ffffff', 0.45)}" stroke-opacity="0.42" stroke-width="1.5" stroke-linecap="round"/>
  </g>
"""

    # 飘落的羽
    falling = "".join(
        feather((x, y), angle, length, length * 0.15, "#ffffff", opacity, mix(paper, accent, 0.25), 0.35, curl=curl)
        for x, y, angle, length, opacity, curl in (
            (300, 168, 116, 140, 0.86, 0.5),
            (884, 150, 58, 120, 0.78, -0.35),
            (1016, 292, 100, 98, 0.72, 0.3),
            (168, 310, 72, 90, 0.62, -0.15),
            (726, 344, 106, 74, 0.54, 0.35),
        )
    )
    rng = random.Random(20261130)
    specks = "".join(
        f'    <circle cx="{rng.uniform(50, W - 50):.0f}" cy="{rng.uniform(50, H - 40):.0f}" '
        f'r="{rng.uniform(0.7, 1.7):.1f}" fill="#fffdf4" '
        f'fill-opacity="{rng.uniform(0.20, 0.60):.2f}"/>\n'
        for _ in range(34)
    )

    body = f"""  <rect width="{W}" height="{H}" fill="url(#air)"/>
{''.join(ceiling)}{''.join(walls)}  <rect y="{horizon}" width="{W}" height="{H - horizon}" fill="url(#floor)"/>
  <ellipse cx="{hx}" cy="{horizon}" rx="520" ry="36" fill="url(#fog)"/>
  <ellipse cx="200" cy="{horizon - 4}" rx="270" ry="30" fill="url(#fog)" opacity="0.7"/>
  <path d="M0 {horizon} H{W}" stroke="{mix(paper, '#ffffff', 0.6)}" stroke-opacity="0.20" stroke-width="1"/>
{''.join(floor_lines)}
  <!-- 光门外的拱券：两道细拱，把光晕框在长厅尽头 -->
  <path d="M350 {horizon} A250 250 0 0 1 850 {horizon}" fill="none" stroke="{pale_line}"
        stroke-opacity="0.30" stroke-width="1.2"/>
  <path d="M382 {horizon} A218 218 0 0 1 818 {horizon}" fill="none" stroke="{pale_line}"
        stroke-opacity="0.18" stroke-width="1"/>
  <!-- 从光门落下来的光：一条被遮罩裁出渐隐的光束 + 地面光池 -->
  <path d="M{hx - 34} {hy + 20} L{hx + 30} {hy + 20} L{hx + 152} {H} L{hx - 168} {H} Z"
        fill="url(#beamH)" mask="url(#beamMask)"/>
  <ellipse cx="{hx}" cy="{horizon + 12}" rx="230" ry="34" fill="url(#pool)"/>
  <ellipse cx="{hx}" cy="{horizon + 10}" rx="104" ry="14" fill="url(#pool)"/>
  <ellipse cx="{hx}" cy="{horizon + 54}" rx="120" ry="42" fill="url(#pool)" opacity="0.5"/>
  <ellipse cx="{hx}" cy="{H - 6}" rx="190" ry="16" fill="url(#pool)" opacity="0.35"/>

{halo}{falling}{specks}{vignette(ink, 0.16)[1]}"""
    return svg_doc(defs, body, f"{p.name} 主页插画：钢青长厅与圆形光门")


# --------------------------------------------------------------------------
# 霜纹平铺底图
# --------------------------------------------------------------------------


def mist_tile(c: dict[str, str]) -> str:
    """280×280 霜纹：极淡的噪点 + 稀疏的冷光点，铺在欢迎页最底层。"""
    rng = random.Random(7)
    specks = "".join(
        f'  <circle cx="{rng.uniform(10, 270):.1f}" cy="{rng.uniform(10, 270):.1f}" '
        f'r="{rng.uniform(0.5, 1.1):.1f}" fill="#ffffff" fill-opacity="{rng.uniform(0.10, 0.30):.2f}"/>\n'
        for _ in range(18)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="280" viewBox="0 0 280 280">\n'
        '  <filter id="n">\n'
        '    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/>\n'
        '    <feColorMatrix type="saturate" values="0"/>\n'
        "  </filter>\n"
        '  <rect width="280" height="280" filter="url(#n)" opacity="0.025"/>\n'
        f"{specks}</svg>\n"
    )


# --------------------------------------------------------------------------
# 软件图标（PNG data URL）
# --------------------------------------------------------------------------


def _gradient_square(size: int, top: str, bottom: str) -> Image.Image:
    top_rgb, bottom_rgb = np.array(hex_to_rgb(top)), np.array(hex_to_rgb(bottom))
    ramp = np.linspace(0, 1, size)[:, None, None]
    arr = (top_rgb * (1 - ramp) + bottom_rgb * ramp).astype(np.uint8)
    arr = np.repeat(arr, size, axis=1)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def _rounded_mask(size: int, radius: int, scale: int = 1) -> Image.Image:
    mask = Image.new("L", (size * scale, size * scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size * scale - 1, size * scale - 1), radius=radius * scale, fill=255
    )
    return mask.resize((size, size), Image.LANCZOS)


def make_icon(p: Palette, path: Path, size: int = 512) -> Path:
    scale = 2
    top = lighten(p.primary, 0.22)
    bottom = darken(p.primary, 0.34)
    big = _gradient_square(size * scale, top, bottom)

    # 光门：中心偏上的一团冷白
    glow = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(
        (size * 0.18 * scale, -size * 0.10 * scale, size * 0.82 * scale, size * 0.62 * scale),
        fill=(255, 253, 244, 74),
    )
    big = Image.alpha_composite(big, glow.filter(ImageFilter.GaussianBlur(size * 0.09 * scale)))
    draw = ImageDraw.Draw(big)

    # 光环：一圈细金环，顶部略亮
    ring_r = size * 0.315 * scale
    cx, cy = size * 0.5 * scale, size * 0.43 * scale
    draw.ellipse(
        (cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r),
        outline=(*hex_to_rgb(mix(p.secondary, "#ffffff", 0.35)), 150),
        width=max(2, int(size * 0.007 * scale)),
    )
    draw.arc(
        (cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r),
        start=200, end=340,
        fill=(*hex_to_rgb(lighten(p.secondary, 0.45)), 220),
        width=max(3, int(size * 0.011 * scale)),
    )

    ink = "#f6fbfc"
    font = ImageFont.truetype(SIMSUN, int(size * 0.50 * scale))
    draw.text((cx, cy + size * 0.045 * scale), p.glyph, font=font, fill=(*hex_to_rgb(ink), 250), anchor="mm")

    dot = (size * 0.775 * scale, size * 0.785 * scale)
    dot_r = size * 0.05 * scale
    draw.ellipse(
        (dot[0] - dot_r, dot[1] - dot_r, dot[0] + dot_r, dot[1] + dot_r),
        fill=(*hex_to_rgb(p.secondary), 245),
    )

    icon = big.resize((size, size), Image.LANCZOS)
    mask = _rounded_mask(size, int(size * 0.235))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(icon, (0, 0), mask)

    draw = ImageDraw.Draw(out)
    inset = int(size * 0.026)
    draw.rounded_rectangle(
        (inset, inset, size - 1 - inset, size - 1 - inset),
        radius=max(4, int(size * 0.235) - inset),
        outline=(255, 255, 255, 54),
        width=max(2, int(size * 0.005)),
    )
    sheen = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).ellipse(
        (size * 0.10, -size * 0.34, size * 0.90, size * 0.40), fill=(255, 255, 255, 26)
    )
    out = Image.alpha_composite(out, Image.composite(sheen, Image.new("RGBA", (size, size)), mask))

    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
    return path


def make_badge(p: Palette, path: Path, size: int = 256) -> Path:
    """欢迎页徽章：细双环 + 一枚小光星，钢青与暖金，透明底。

    刻意做得轻，贴在纸上像一枚钢印，而不是图标。
    """
    scale = 4
    s = size * scale
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    center = (s / 2, s / 2)

    def ring(radius, color, width, alpha):
        draw.ellipse(
            (center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius),
            outline=(*hex_to_rgb(color), alpha), width=max(1, int(width)),
        )

    ring(s * 0.450, mix(p.primary, "#ffffff", 0.24), s * 0.016, 225)
    ring(s * 0.400, mix(p.secondary, "#000000", 0.88), s * 0.013, 240)
    ring(s * 0.255, mix(p.primary, "#ffffff", 0.45), s * 0.004, 140)

    def star(reach, waist, color, alpha, angle=0.0):
        points = []
        for index in range(4):
            theta = angle + index * math.pi / 2
            points.append((center[0] + math.cos(theta) * reach, center[1] + math.sin(theta) * reach))
            theta += math.pi / 4
            points.append((center[0] + math.cos(theta) * waist, center[1] + math.sin(theta) * waist))
        draw.polygon(points, fill=(*hex_to_rgb(color), alpha))

    star(s * 0.195, s * 0.022, mix(p.secondary, "#000000", 0.92), 245)
    star(s * 0.070, s * 0.010, "#ffffff", 210, angle=math.pi / 4)

    # 环上的三颗微光点
    for angle in (-52, 96, 208):
        theta = math.radians(angle)
        px, py = center[0] + math.cos(theta) * s * 0.455, center[1] + math.sin(theta) * s * 0.455
        r = s * 0.012
        draw.ellipse((px - r, py - r, px + r, py + r), fill=(255, 253, 244, 235))

    canvas = canvas.resize((size, size), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    return path


# --------------------------------------------------------------------------
# 对照图：图标缩到 92 / 40 / 27 px 是否还认得出
# --------------------------------------------------------------------------


def icon_sheet(icon_path: Path, path: Path) -> Path:
    canvas = Image.new("RGB", (700, 300), hex_to_rgb("#e7eff3"))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(SIMSUN, 20)
    small = ImageFont.truetype(SIMSUN, 14)
    draw.text((32, 24), "软件图标：92 / 40 / 27 px", font=font, fill=hex_to_rgb("#152730"))
    image = Image.open(icon_path).convert("RGBA")
    x = 40
    for size in (92, 40, 27):
        thumb = image.resize((size, size), Image.LANCZOS)
        canvas.paste(thumb, (x, 120), thumb)
        draw.text((x, 220), f"{size}px", font=small, fill=hex_to_rgb("#3a555f"))
        x += size + 42
    canvas.save(path)
    return canvas


def qa_sheet(icon_path: Path, badge_path: Path, path: Path) -> Path:
    """图标与徽章在浅底 / 深底、几个实际尺寸下的样子。"""
    scale = 2
    width, height = 900, 460
    canvas = Image.new("RGB", (width * scale, height * scale), hex_to_rgb("#f3f7f8"))
    draw = ImageDraw.Draw(canvas)
    label = ImageFont.truetype(SIMSUN, 13 * scale)
    title = ImageFont.truetype(SIMSUN, 18 * scale)

    canvas.paste(Image.new("RGB", (450 * scale, height * scale), hex_to_rgb("#254b5d")), (450 * scale, 0))
    draw.text((24 * scale, 16 * scale), "软件图标 27 / 40 / 92 / 180 px", font=title, fill=hex_to_rgb("#152730"))
    draw.text((474 * scale, 16 * scale), "欢迎页徽章 40 / 84 / 160 px", font=title, fill=hex_to_rgb("#dfeef3"))

    icon = Image.open(icon_path).convert("RGBA")
    badge = Image.open(badge_path).convert("RGBA")

    x = 24
    for size in (27, 40, 92, 180):
        thumb = icon.resize((size, size), Image.LANCZOS)
        canvas.paste(thumb, (x * scale, (70 + (180 - size) // 2) * scale), thumb)
        draw.text((x * scale, 268 * scale), f"{size}", font=label, fill=hex_to_rgb("#3a555f"))
        x += size + 26

    for index, size in enumerate((40, 84, 160)):
        thumb = badge.resize((size, size), Image.LANCZOS)
        左 = 480 + index * 145
        canvas.paste(thumb, (左 * scale, (120 - size // 2) * scale), thumb)
        draw.text((左 * scale, 268 * scale), f"{size}", font=label, fill=hex_to_rgb("#a9c3ce"))

    canvas = canvas.resize((width, height), Image.LANCZOS)
    canvas.save(path)
    return canvas
