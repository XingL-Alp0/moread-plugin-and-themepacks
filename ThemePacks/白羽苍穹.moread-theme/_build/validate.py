# -*- coding: utf-8 -*-
"""按墨阅的导入规则检查「白羽 · 苍穹」主题包：结构 / 长度 / 资源 / 对比度。

运行：python validate.py
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT.parent / f"{ROOT.name.replace('.moread-theme', '')}.moread-theme.zip"

HEX = re.compile(r"^#[0-9a-f]{6}$")
IMAGE = re.compile(r"^data:image/(?:png|jpeg|webp);base64,[A-Za-z0-9+/=]+$")
ASSET_NAME = re.compile(r"^[A-Za-z0-9._\-\u4e00-\u9fa5]+$")

COMPONENT_KEYS = {
    "appBg", "titlebarBg", "sidebarBg", "surfaceBg", "editorBg", "paperBg", "paperSoft",
    "statusBg", "ink", "inkSoft", "muted", "faint", "line", "lineSoft", "codeBg", "codeInk",
    "codeHead", "tableHead", "quoteBg", "selection", "diagramPrimary", "diagramSecondary",
}
UI_IDS = {
    "brand", "window-title", "theme-button", "studio-button", "help-button", "settings-button",
    "sidebar", "sidebar-actions", "recent", "outline", "assoc-badge", "sidebar-version",
    "sidebar-toggle", "view-switch", "more-button", "format-bar", "save-state", "save-button",
    "statusbar", "status-counts", "status-cursor", "status-sync", "status-meta",
    "welcome-art", "welcome-tiles", "welcome-hint", "code-copy", "color-chips",
    "html-preview-button", "stickers", "custom-dock",
}
SEMANTIC = ("green", "blue", "purple", "danger")
HL_KEYS = ("keyword", "string", "number", "comment", "function", "type", "attr", "builtin", "meta")

errors: list[str] = []
warnings: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def luminance(value: str) -> float:
    text = value.strip().lstrip("#")
    channels = [int(text[index:index + 2], 16) / 255 for index in (0, 2, 4)]

    def linear(channel: float) -> float:
        return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(channel) for channel in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(first: str, second: str) -> float:
    a, b = luminance(first), luminance(second)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def check_contrast(label: str, fg: str, bg: str, minimum: float) -> None:
    if not (HEX.match(fg) and HEX.match(bg)):
        return
    ratio = contrast(fg, bg)
    if ratio < minimum:
        fail(f"{label}: {fg} 在 {bg} 上对比度只有 {ratio:.2f}（要求 ≥{minimum}）")
    elif ratio < minimum + 0.5:
        warn(f"{label}: 对比度 {ratio:.2f} 偏紧（阈值 {minimum}）")


def main() -> int:
    if not ZIP_PATH.exists():
        fail(f"缺少 {ZIP_PATH.name}")
        print("\n".join(errors))
        return 1

    if ZIP_PATH.stat().st_size > 32 * 1024 * 1024:
        fail("ZIP 超过 32 MB")

    with zipfile.ZipFile(ZIP_PATH) as archive:
        names = archive.namelist()
        if "theme.json" not in names:
            fail("theme.json 不在压缩包根目录")
            print("\n".join(errors))
            return 1
        if len(names) > 400:
            fail("条目数超过 400")
        total = 0
        for info in archive.infolist():
            total += info.file_size
            if info.file_size > 12 * 1024 * 1024:
                fail(f"{info.filename} 超过 12 MB")
        if total > 40 * 1024 * 1024:
            fail("解压后总大小超过 40 MB")
        raw_theme = archive.read("theme.json")
        raw_css = archive.read("style.css") if "style.css" in names else b""
        raw_home = archive.read("home.md") if "home.md" in names else b""
        asset_names = sorted(item[len("assets/"):] for item in names if item.startswith("assets/"))
        asset_blobs = {
            item[len("assets/"):]: archive.read(item) for item in names if item.startswith("assets/")
        }

    for label, blob in (("theme.json", raw_theme), ("style.css", raw_css), ("home.md", raw_home)):
        if blob.startswith(b"\xef\xbb\xbf"):
            fail(f"{label} 带 UTF-8 BOM")
        if b"\xef\xbf\xbd" in blob:
            fail(f"{label} 含 U+FFFD，文本已损坏")

    try:
        pack = json.loads(raw_theme.decode("utf-8"))
    except json.JSONDecodeError as error:
        fail(f"theme.json 不是合法 JSON：{error}")
        print("\n".join(errors))
        return 1
    css = raw_css.decode("utf-8")
    home = raw_home.decode("utf-8")

    # ---- 清单字段 ----
    if pack.get("format") != "moread-theme":
        fail("format 不是 moread-theme")
    if pack.get("version") != 2:
        fail(f"version 是 {pack.get('version')!r}，应为 2")
    if not 0 < len(str(pack.get("name", ""))) <= 60:
        fail("name 缺失或超过 60 字符")
    if pack.get("home", {}).get("enabled") is not True:
        fail("home.enabled 未开启")
    if pack.get("style", {}).get("enabled") is not True:
        fail("style.enabled 未开启")

    theme = pack.get("theme", {})
    mode = theme.get("mode")
    if mode not in {"light", "dark", "system"}:
        fail(f"mode 非法：{mode!r}")
    for key in ("primary", "secondary"):
        if not HEX.match(str(theme.get(key, ""))):
            fail(f"{key} 不是 #rrggbb：{theme.get(key)!r}")
    primary = str(theme.get("primary", ""))
    secondary = str(theme.get("secondary", ""))

    colors = theme.get("componentColors", {})
    if not isinstance(colors, dict):
        fail("componentColors 不是对象")
        colors = {}
    unknown = set(colors) - COMPONENT_KEYS
    if unknown:
        fail(f"未知组件颜色键：{sorted(unknown)}")
    for key, value in colors.items():
        if not HEX.match(str(value)):
            fail(f"组件颜色 {key}={value!r} 非法")
    missing = COMPONENT_KEYS - set(colors)
    if missing:
        warn(f"未写出的组件颜色会跟随主题色生成：{sorted(missing)}")

    # ---- 图标 / 贴纸 ----
    icon = theme.get("brandIcon", {})
    if icon.get("type") != "image":
        fail("brandIcon 不是 image 类型")
    elif not IMAGE.match(str(icon.get("value", ""))):
        fail("brandIcon data URL 非法（需 png/jpeg/webp base64）")
    elif len(str(icon.get("value", ""))) > 700_000:
        fail("brandIcon 超过 700,000 字符")

    stickers = theme.get("stickers", [])
    if len(stickers) > 40:
        fail("贴纸超过 40 个")
    for index, sticker in enumerate(stickers):
        if sticker.get("type") not in {"emoji", "image"}:
            fail(f"贴纸 {index} type 非法")
        if sticker.get("type") == "image" and not IMAGE.match(str(sticker.get("value", ""))):
            fail(f"贴纸 {index} data URL 非法")
        if sticker.get("type") == "emoji" and not str(sticker.get("value", "")).strip():
            fail(f"贴纸 {index} emoji 为空")
        for field, low, high in (("x", 0, 100), ("y", 0, 100), ("size", 16, 200), ("rotation", -180, 180)):
            value = sticker.get(field)
            if not isinstance(value, (int, float)) or not low <= value <= high:
                fail(f"贴纸 {index} {field}={value!r} 越界 [{low}, {high}]")
        if sticker.get("scope") not in {"always", "welcome", "reading"}:
            fail(f"贴纸 {index} scope 非法")

    # ---- 按钮 ----
    buttons = theme.get("customButtons", [])
    if len(buttons) > 24:
        fail("按钮超过 24 个")
    for index, button in enumerate(buttons):
        label = str(button.get("label", ""))
        script = str(button.get("script", ""))
        if not 0 < len(label) <= 40:
            fail(f"按钮 {index} label 非法")
        if len(str(button.get("icon", ""))) > 4:
            fail(f"按钮 {index} icon 超过 4 字符")
        if not 0 < len(script) <= 6000:
            fail(f"按钮 {index} script 长度非法")
        if "app." not in script:
            warn(f"按钮 {index}「{label}」没有调用 app API")
        if re.search(r"fetch\(|require\(|XMLHttpRequest|localStorage", script):
            fail(f"按钮 {index}「{label}」出现了网络或宿主 API")

    hidden = theme.get("uiHidden", [])
    unknown_hidden = set(hidden) - UI_IDS
    if unknown_hidden:
        fail(f"未知界面元素：{sorted(unknown_hidden)}")

    # ---- 主页 / 样式 ----
    if not 0 < len(home) <= 300_000:
        fail("home.md 长度非法")
    if not 0 < len(css) <= 600_000:
        fail("style.css 长度非法")
    if "\r" in home:
        warn("home.md 含 CRLF")
    if "file://" in home or re.search(r"[A-Za-z]:\\\\", home):
        fail("home.md 里出现了机器相关的绝对路径")
    if "file://" in css:
        fail("style.css 里出现了 file:// 绝对路径")

    if css.count("{") != css.count("}"):
        fail(f"style.css 花括号不配对（{css.count('{')} / {css.count('}')}）")
    for pattern, message in (
        (r"@import\s+(?:url\()?['\"]?https?:", "style.css 里有远程 @import（会被 CSP 拦截）"),
        (r"url\(\s*['\"]?https?:", "style.css 里有远程 url()，主题包应保持离线"),
        (r"javascript:", "style.css 里出现了 javascript:"),
        (r"<\s*script", "style.css 里出现了 <script>"),
    ):
        if re.search(pattern, css, re.IGNORECASE):
            fail(message)

    # 主题变量只允许 accent-contrast 一处 !important（应用默认按钮字色算法会翻车）
    important = re.findall(r"--[a-z-]+\s*:[^;]*!important", css)
    if len(important) != 1 or "--accent-contrast" not in important[0]:
        fail(f"style.css 的 !important 只应出现在 --accent-contrast 上，实际：{important}")
    if "assets/mist.svg" not in css:
        fail("style.css 没有引用霜纹底图 assets/mist.svg")

    # ---- 资源 ----
    refs = set(re.findall(r"assets/([^\s)\"'<>]+)", home + css))
    for ref in sorted(refs):
        if ref not in asset_names:
            fail(f"引用了不存在的资源 assets/{ref}")
    if len(asset_names) > 60:
        fail("资源超过 60 张")
    for name in asset_names:
        if not ASSET_NAME.match(name):
            fail(f"资源名含非法字符：{name}")
        if name not in refs:
            warn(f"资源未被引用：assets/{name}")
        blob = asset_blobs[name]
        if not name.lower().endswith(".svg"):
            fail(f"资源 {name} 不是 SVG：本包只应有手绘矢量图与内嵌 PNG 图标")
            continue
        try:
            root = ElementTree.fromstring(blob)
        except ElementTree.ParseError as error:
            fail(f"assets/{name} 不是合法 SVG：{error}")
            continue
        for element in root.iter():
            for attribute, value in element.attrib.items():
                if attribute.endswith("href") and re.match(r"https?:", value):
                    fail(f"assets/{name} 引用了远程资源")
            if element.tag.endswith("image"):
                fail(f"assets/{name} 内嵌了位图，主题包只使用矢量插画")
        if len(blob) > 400 * 1024:
            warn(f"assets/{name} 体积 {len(blob) / 1024:.0f} KB 偏大")

    # ---- 可读性 ----
    ink = colors.get("ink", "")
    paper = colors.get("paperBg", "")
    if HEX.match(str(ink)) and HEX.match(str(paper)):
        check_contrast("正文 / 纸张", str(ink), str(paper), 7.0)
    if HEX.match(str(colors.get("inkSoft", ""))) and HEX.match(str(paper)):
        check_contrast("次要文字 / 纸张", str(colors["inkSoft"]), str(paper), 4.5)
    if HEX.match(str(colors.get("muted", ""))) and HEX.match(str(paper)):
        check_contrast("辅助文字 / 纸张", str(colors["muted"]), str(paper), 3.0)
    if HEX.match(str(colors.get("faint", ""))) and HEX.match(str(paper)):
        check_contrast("弱化文字 / 纸张", str(colors["faint"]), str(paper), 2.0)
    if HEX.match(str(colors.get("ink", ""))) and HEX.match(str(colors.get("surfaceBg", ""))):
        check_contrast("正文 / 工作区", str(colors["ink"]), str(colors["surfaceBg"]), 7.0)
    if HEX.match(str(colors.get("muted", ""))) and HEX.match(str(colors.get("sidebarBg", ""))):
        check_contrast("辅助文字 / 侧栏", str(colors["muted"]), str(colors["sidebarBg"]), 3.0)
    if HEX.match(str(colors.get("codeInk", ""))) and HEX.match(str(colors.get("codeBg", ""))):
        check_contrast("代码文字 / 代码底", str(colors["codeInk"]), str(colors["codeBg"]), 7.0)
    if HEX.match(primary) and HEX.match(str(paper)):
        check_contrast("主强调 / 纸张", primary, str(paper), 4.5)
    if HEX.match(secondary) and HEX.match(str(paper)):
        check_contrast("副强调 / 纸张", secondary, str(paper), 3.0)
    if HEX.match(primary):
        match = re.search(r"--accent-contrast:\s*(#[0-9a-f]{6})", css)
        button_ink = match.group(1) if match else (
            "#211c16" if luminance(primary) > 0.58 else "#fffaf2"
        )
        if not match:
            fail("style.css 没有指定 --accent-contrast")
        check_contrast("按钮文字 / 主强调", button_ink, primary, 4.5)

    code_bg = colors.get("codeBg", "")
    if HEX.match(str(code_bg)):
        for key in HL_KEYS:
            match = re.search(rf"--hl-{key}:\s*(#[0-9a-f]{{6}})", css)
            if not match:
                fail(f"style.css 没有覆盖 --hl-{key}")
                continue
            check_contrast(f"高亮 {key} / 代码底", match.group(1), str(code_bg), 2.2 if key == "comment" else 3.0)

    if HEX.match(str(paper)):
        for key in SEMANTIC:
            match = re.search(rf"--{key}:\s*(#[0-9a-f]{{6}})", css)
            if match:
                check_contrast(f"语义色 {key} / 纸张", match.group(1), str(paper), 2.5)
            else:
                fail(f"style.css 缺少 --{key}")

    if "--radius-md" not in css:
        fail("style.css 没有定义 --radius-md")

    # ---- 版权 / 体积约定：包里不能出现参考照片 ----
    if any(name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) for name in asset_names):
        fail("assets/ 里出现了位图文件：参考图有版权，主题包只放自绘 SVG")
    if "data:image/jpeg" in raw_theme.decode("utf-8") or "data:image/webp" in raw_theme.decode("utf-8"):
        fail("theme.json 里出现了 JPEG/WebP 资源")
    if ZIP_PATH.stat().st_size > 1024 * 1024:
        warn(f"ZIP {ZIP_PATH.stat().st_size / 1024:.0f} KB，超过 1 MB 需确认体积来源")

    print(f"资源：{', '.join(asset_names)}")
    print(f"home.md {len(home)} 字符 / style.css {len(css)} 字符 / theme.json {len(raw_theme) / 1024:.1f} KB")
    print(f"ZIP {ZIP_PATH.stat().st_size / 1024:.1f} KB / {len(names)} 个条目")
    for warning in warnings:
        print(f"警告：{warning}")
    for error in errors:
        print(f"错误：{error}")
    if errors:
        print(f"\n失败：{len(errors)} 个问题")
        return 1
    print(f"\n全部检查通过 ✓（{len(warnings)} 条提示）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
