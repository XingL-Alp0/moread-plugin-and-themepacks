# -*- coding: utf-8 -*-
"""「白羽 · 苍穹」调色板：由参考图的取色结果收敛成 3 枚锚点 + 22 个组件颜色。

参考图只用于取色（钢青墙面 / 羽翼暖白 / 光晕金），图片本身不进入主题包。
取色记录见 _build/palette_report.txt，重跑：python palette.py
"""
from __future__ import annotations

import colorsys
from dataclasses import dataclass

COMPONENT_ORDER = [
    "appBg", "titlebarBg", "sidebarBg", "surfaceBg", "editorBg", "paperBg", "paperSoft",
    "statusBg", "ink", "inkSoft", "muted", "faint", "line", "lineSoft", "codeBg", "codeInk",
    "codeHead", "tableHead", "quoteBg", "selection", "diagramPrimary", "diagramSecondary",
]


# --------------------------------------------------------------------------
# 颜色工具（与 src/renderer/theme.js 的 mixColors / 亮度算法一致）
# --------------------------------------------------------------------------


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    text = value.strip().lstrip("#")
    return tuple(int(text[index:index + 2], 16) for index in (0, 2, 4))  # type: ignore[return-value]


def rgb_to_hex(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def mix(first: str, second: str, weight: float = 0.5) -> str:
    """weight 是 first 的占比（theme.js mixColors 同义）。"""
    a, b = hex_to_rgb(first), hex_to_rgb(second)
    t = max(0.0, min(1.0, weight))
    return rgb_to_hex(tuple(a[i] * t + b[i] * (1 - t) for i in range(3)))


def darken(value: str, amount: float) -> str:
    return mix("#000000", value, amount)


def lighten(value: str, amount: float) -> str:
    return mix("#ffffff", value, amount)


def tone(hue: float, saturation: float, lightness: float) -> str:
    """按 HSL 定一个中间调：文字阶梯用同一色相，才不会往暖灰里漂。"""
    r, g, b = colorsys.hls_to_rgb(
        (hue % 360) / 360, max(0.0, min(1.0, lightness)), max(0.0, min(1.0, saturation))
    )
    return rgb_to_hex((r * 255, g * 255, b * 255))


def hue_of(value: str) -> float:
    r, g, b = (channel / 255 for channel in hex_to_rgb(value))
    hue, _light, _sat = colorsys.rgb_to_hls(r, g, b)
    return hue * 360


def luminance(value: str) -> float:
    def channel(part: int) -> float:
        ratio = part / 255
        return ratio / 12.92 if ratio <= 0.03928 else ((ratio + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(value)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(first: str, second: str) -> float:
    a, b = luminance(first), luminance(second)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def best_ink(value: str) -> str:
    """按钮文字：在冷白与深墨里取对比度更高的那个。"""
    cool_white, deep_ink = "#f8fbfc", "#10222a"
    return cool_white if contrast(cool_white, value) >= contrast(deep_ink, value) else deep_ink


@dataclass(frozen=True)
class Palette:
    slug: str = "baiyu"
    name: str = "白羽 · 苍穹"
    file_stem: str = "白羽苍穹"
    mode: str = "light"
    # 三枚中性锚点 + 主副强调，直接来自参考图的取色统计：
    primary: str = "#2f6e86"     # 墙面钢青，压深到可做链接与按钮
    secondary: str = "#a8813f"   # 光晕/瞳色里的暖金，压深到纸面上能看见
    bg: str = "#d7e5ec"          # 应用背景：钢青墙面的提亮版
    paper: str = "#fcfdfb"       # 阅读纸面：羽翼与光晕的暖白
    ink: str = "#152730"         # 正文：图中最深的钢青（#142731 略抬亮）
    glyph: str = "羽"
    marker: str = "✧"
    ornament: str = "✦"
    radius: tuple[int, int, int] = (9, 13, 19)
    h1_width: int = 66


P = Palette()


def component_colors(p: Palette = P) -> dict[str, str]:
    paper, bg, ink = p.paper, p.bg, p.ink
    hue = hue_of(p.primary)  # ≈ 201，和图中墙面的色相一致

    def paper_tint(paper_share: float) -> str:
        """paper_share 越大越靠近纸白，越小越靠近钢青底。"""
        return mix(paper, bg, paper_share)

    colors = {
        "appBg": bg,
        "titlebarBg": lighten(bg, 0.62),
        "sidebarBg": darken(bg, 0.035),
        "surfaceBg": paper_tint(0.56),
        "editorBg": paper_tint(0.70),
        "paperBg": paper,
        "paperSoft": paper_tint(0.58),
        "statusBg": darken(bg, 0.055),
        "ink": ink,
        # 四级文字沿着主色的色相往下排，避免 mix(ink, 暖白) 变成中性灰
        "inkSoft": tone(hue, 0.24, 0.30),
        "muted": tone(hue, 0.19, 0.42),
        "faint": tone(hue, 0.14, 0.58),
        "line": tone(hue, 0.17, 0.80),
        "lineSoft": tone(hue, 0.15, 0.87),
        "codeBg": paper_tint(0.26),
        "codeInk": darken(ink, 0.06),
        "codeHead": paper_tint(0.16),
        "tableHead": paper_tint(0.20),
        "quoteBg": mix(p.primary, paper_tint(0.72), 0.05),
        "selection": mix(p.primary, paper, 0.32),
        "diagramPrimary": p.primary,
        "diagramSecondary": p.secondary,
    }
    return {key: colors[key] for key in COMPONENT_ORDER}


def style_tokens(p: Palette = P) -> dict[str, str]:
    """组件颜色覆盖不到的 CSS 变量：语义色、代码高亮、阴影。"""
    c = component_colors(p)
    return {
        "scheme": "light",
        "accentInk": best_ink(p.primary),
        "lineStrong": mix(c["ink"], c["line"], 0.24),
        "sidebarDeep": darken(c["sidebarBg"], 0.05),
        "green": "#2f7a5a",
        "blue": "#2f5f9e",
        "purple": "#6d4f96",
        "danger": "#b03a4a",
        "shadowSm": "0 1px 2px rgba(27, 48, 59, 0.07), 0 2px 8px rgba(27, 48, 59, 0.05)",
        "shadowMd": "0 10px 30px rgba(27, 48, 59, 0.11), 0 2px 8px rgba(27, 48, 59, 0.06)",
        "shadowLg": "0 28px 80px rgba(27, 48, 59, 0.18), 0 8px 24px rgba(27, 48, 59, 0.09)",
        "shadowInk": "rgba(27, 48, 59, 0.34)",
        "deepShadow": "rgba(27, 48, 59, 0.42)",
        "gloss": "rgba(255, 255, 255, 0.46)",
        "hlKeyword": "#9c3d68",
        "hlString": "#2c6b4f",
        "hlNumber": "#8a5a22",
        "hlComment": "#6f8590",
        "hlFunction": "#295f86",
        "hlType": "#6b4a86",
        "hlAttr": "#8a5f1e",
        "hlBuiltin": "#256f74",
        "hlMeta": "#6b6350",
        "radiusSm": str(p.radius[0]),
        "radiusMd": str(p.radius[1]),
        "radiusLg": str(p.radius[2]),
    }


def report() -> int:
    p = P
    c = component_colors(p)
    lines = [
        f"{p.name}  {p.mode}  primary {p.primary}  secondary {p.secondary}",
        "组件颜色：",
        *[f"  {key:18s} {value}" for key, value in c.items()],
        "",
        "对比度（阈值参考 validate.py）：",
    ]
    checks = [
        ("正文 / 纸张", c["ink"], c["paperBg"], 7.0),
        ("次要文字 / 纸张", c["inkSoft"], c["paperBg"], 4.5),
        ("辅助文字 / 纸张", c["muted"], c["paperBg"], 3.0),
        ("弱化文字 / 纸张", c["faint"], c["paperBg"], 2.0),
        ("正文 / 工作区", c["ink"], c["surfaceBg"], 7.0),
        ("辅助文字 / 侧栏", c["muted"], c["sidebarBg"], 3.0),
        ("代码文字 / 代码底", c["codeInk"], c["codeBg"], 7.0),
        ("主强调 / 纸张", p.primary, c["paperBg"], 4.5),
        ("副强调 / 纸张", p.secondary, c["paperBg"], 3.0),
        ("按钮文字 / 主强调", style_tokens(p)["accentInk"], p.primary, 4.5),
    ]
    failed = 0
    for label, fg, bgv, minimum in checks:
        ratio = contrast(fg, bgv)
        ok = ratio >= minimum
        failed += 0 if ok else 1
        lines.append(f"  {'OK  ' if ok else 'FAIL'} {label:20s} {fg} on {bgv} = {ratio:5.2f} (>= {minimum})")
    lines.append("")
    lines.append("高亮 / 代码底：")
    for key in ("hlKeyword", "hlString", "hlNumber", "hlComment", "hlFunction", "hlType", "hlAttr", "hlBuiltin", "hlMeta"):
        value = style_tokens(p)[key]
        minimum = 2.2 if key == "hlComment" else 3.0
        ratio = contrast(value, c["codeBg"])
        failed += 0 if ratio >= minimum else 1
        lines.append(f"  {'OK  ' if ratio >= minimum else 'FAIL'} {key:12s} {value} = {ratio:5.2f} (>= {minimum})")
    text = "\n".join(lines)
    print(text)
    report_path = __file__.replace("palette.py", "palette_report.txt")
    open(report_path, "w", encoding="utf-8", newline="\n").write(text + "\n")
    return failed


if __name__ == "__main__":
    raise SystemExit(1 if report() else 0)
