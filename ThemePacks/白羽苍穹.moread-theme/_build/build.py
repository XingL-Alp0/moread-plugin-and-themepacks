# -*- coding: utf-8 -*-
"""打包「白羽 · 苍穹」主题包：theme.json + style.css + home.md + assets/。"""
from __future__ import annotations

import base64
import json
import zipfile
from pathlib import Path
from string import Template

from artwork import make_badge, make_icon, mist_tile, qa_sheet, sky_art
from palette import P, component_colors, style_tokens

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "_build"
PACKS_ROOT = ROOT.parent
NAME = P.name
ZIP_PATH = PACKS_ROOT / f"{P.file_stem}.moread-theme.zip"

STICKER_SIZE = 82

CUSTOM_BUTTONS = [
    {
        "label": "落款",
        "icon": "✧",
        "script": (
            "const d = new Date();\n"
            "const pad = (n) => String(n).padStart(2, '0');\n"
            "const stamp = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;\n"
            "await app.insert(`\\n\\n> ✧ ${stamp} · 白羽 · 苍穹\\n`);\n"
            "app.toast('落款已插入');"
        ),
    },
    {
        "label": "选中成引",
        "icon": "❝",
        "script": (
            "const picked = app.selection || '';\n"
            "if (!picked.trim()) { app.toast('先选中一段文字'); return; }\n"
            "const quoted = picked.split('\\n').map((line) => `> ${line}`).join('\\n');\n"
            "await app.replaceSelection(quoted);\n"
            "app.toast('已围成引用');"
        ),
    },
]

CSS_TEMPLATE = Template(
    """/* ==========================================================================
   白羽 · 苍穹 — 墨阅主题包 · 样式层
   浅色 · 主强调 $primary · 副强调 $secondary
   钢青穹顶 / 圣光纸白 / 穹光金。组件颜色由 theme.json 写入，这里补质感与装饰。
   ========================================================================== */

html[data-theme] {
  color-scheme: $scheme;
  --accent-contrast: $accentInk !important;
  --line-strong: $lineStrong;
  --sidebar-deep: $sidebarDeep;
  --green: $green;
  --blue: $blue;
  --purple: $purple;
  --danger: $danger;
  --shadow-sm: $shadowSm;
  --shadow-md: $shadowMd;
  --shadow-lg: $shadowLg;
  --hl-keyword: $hlKeyword;
  --hl-string: $hlString;
  --hl-number: $hlNumber;
  --hl-comment: $hlComment;
  --hl-function: $hlFunction;
  --hl-type: $hlType;
  --hl-attr: $hlAttr;
  --hl-builtin: $hlBuiltin;
  --hl-meta: $hlMeta;
  --radius-sm: ${radiusSm}px;
  --radius-md: ${radiusMd}px;
  --radius-lg: ${radiusLg}px;
}

/* 顶栏与状态栏：一道很淡的穹顶光 -------------------------------------------- */
.titlebar {
  border-bottom-color: color-mix(in srgb, var(--gold) 15%, var(--line-soft));
  background-image: linear-gradient(
    100deg,
    color-mix(in srgb, var(--accent) 7%, transparent),
    transparent 42%,
    color-mix(in srgb, var(--gold) 5%, transparent)
  );
}

.statusbar {
  border-top-color: color-mix(in srgb, var(--accent) 14%, var(--line));
  letter-spacing: 0.02em;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--accent) 5%, transparent),
    transparent 58%
  );
}

/* 欢迎页：一团圣光 + 一层霜纹 ------------------------------------------------ */
.welcome {
  background-color: var(--surface);
  background-image:
    radial-gradient(
      940px 560px at 76% 0%,
      color-mix(in srgb, #ffffff 58%, transparent),
      transparent 62%
    ),
    radial-gradient(
      780px 480px at 86% 8%,
      color-mix(in srgb, var(--gold) 6%, transparent),
      transparent 60%
    ),
    radial-gradient(
      860px 560px at 2% 98%,
      color-mix(in srgb, var(--accent) 9%, transparent),
      transparent 64%
    ),
    url(assets/mist.svg);
  background-repeat: no-repeat, no-repeat, no-repeat, repeat;
  background-position: center, center, center, left top;
  background-size: auto, auto, auto, 280px 280px;
}

/* 标题 ---------------------------------------------------------------------- */
.markdown-body h1 {
  letter-spacing: 0.005em;
  border-bottom-color: color-mix(in srgb, var(--accent) 16%, var(--line-soft));
}

.markdown-body h1::after {
  width: ${h1Width}px;
  height: 2px;
  background: linear-gradient(90deg, var(--accent), var(--gold));
  box-shadow: 0 0 16px color-mix(in srgb, var(--gold) 45%, transparent);
}

.markdown-body h2 {
  border-bottom-color: color-mix(in srgb, var(--gold) 18%, var(--line-soft));
}

.markdown-body h2::before {
  content: "$marker";
  margin-right: 0.46em;
  font-family: var(--font-ui);
  font-size: 0.5em;
  font-weight: 400;
  color: var(--gold);
  vertical-align: 0.32em;
}

/* 链接与引用 ---------------------------------------------------------------- */
.markdown-body a {
  border-bottom-color: color-mix(in srgb, var(--accent) 38%, transparent);
}

.markdown-body a:hover {
  color: color-mix(in srgb, var(--gold) 88%, var(--ink));
  border-bottom-color: color-mix(in srgb, var(--gold) 62%, transparent);
  background: color-mix(in srgb, var(--gold) 7%, transparent);
}

.markdown-body blockquote {
  position: relative;
  padding: 0.95em 1.3em;
  border-left-width: 2px;
  border-left-color: color-mix(in srgb, var(--accent) 62%, var(--line));
  border-radius: 0 ${radiusMd}px ${radiusMd}px 0;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--accent) 10%, transparent),
    transparent 74%
  );
}

.markdown-body blockquote::after {
  content: "$ornament";
  position: absolute;
  right: 12px;
  top: 2px;
  font-size: 23px;
  line-height: 1;
  color: color-mix(in srgb, var(--gold) 40%, transparent);
  pointer-events: none;
}

/* 代码块 -------------------------------------------------------------------- */
.markdown-body pre,
.code-block {
  border-color: color-mix(in srgb, var(--accent) 17%, var(--line));
  border-radius: ${radiusMd}px;
}

.markdown-body pre {
  box-shadow: 0 20px 44px -36px $shadowInk;
}

.code-head {
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--accent) 7%, transparent),
    transparent 70%
  );
}

.code-lang {
  color: color-mix(in srgb, var(--gold) 78%, var(--muted));
  letter-spacing: 0.08em;
}

.markdown-body code {
  background-color: color-mix(in srgb, var(--accent) 7%, var(--code-bg));
  border-color: color-mix(in srgb, var(--accent) 14%, var(--line-soft));
}

/* 表格 ---------------------------------------------------------------------- */
.markdown-body table {
  border-color: color-mix(in srgb, var(--accent) 14%, var(--line));
  border-radius: ${radiusSm}px;
}

.markdown-body thead th {
  color: color-mix(in srgb, var(--ink) 90%, var(--accent));
  border-bottom-color: color-mix(in srgb, var(--gold) 24%, var(--line));
  letter-spacing: 0.02em;
}

/* 分隔线与选中 -------------------------------------------------------------- */
.markdown-body hr {
  background: color-mix(in srgb, var(--gold) 24%, var(--line));
}

.markdown-body hr::after {
  content: "✧";
  font-size: 11px;
  color: color-mix(in srgb, var(--gold) 62%, var(--faint));
}

::selection {
  background: color-mix(in srgb, var(--accent) 32%, transparent);
}

/* 主按钮：钢青到暖金 -------------------------------------------------------- */
.btn-primary {
  background-image: linear-gradient(
    135deg,
    color-mix(in srgb, var(--accent) 86%, #ffffff) 0%,
    var(--accent) 54%,
    color-mix(in srgb, var(--accent) 76%, var(--gold)) 100%
  );
  box-shadow:
    0 10px 26px -16px color-mix(in srgb, var(--accent) 80%, transparent),
    inset 0 1px 0 $gloss;
}

.btn-primary:hover {
  background-image: linear-gradient(
    135deg,
    color-mix(in srgb, var(--accent) 78%, #ffffff) 0%,
    var(--accent-strong) 56%,
    color-mix(in srgb, var(--accent) 66%, var(--gold)) 100%
  );
}

/* 自定义主页 ---------------------------------------------------------------- */
.custom-home img {
  border-radius: ${radiusMd}px;
  border: 1px solid color-mix(in srgb, var(--gold) 20%, transparent);
  box-shadow:
    0 30px 66px -48px $deepShadow,
    0 0 0 1px color-mix(in srgb, var(--ink) 4%, transparent),
    0 0 42px -18px color-mix(in srgb, #fff6e2 90%, transparent);
}

.custom-home h1 + blockquote {
  margin: 0.1em 0 1.5em;
  padding: 0;
  border: 0;
  background: none;
  font-family: var(--font-reading);
  font-size: 1.08em;
  font-style: italic;
  letter-spacing: 0.02em;
  color: color-mix(in srgb, var(--ink-soft) 86%, var(--gold));
}

.custom-home h1 + blockquote::after {
  content: none;
}

.custom-home p > em:only-child {
  color: var(--muted);
  font-size: 0.92em;
}

/* 滚动条 -------------------------------------------------------------------- */
::-webkit-scrollbar-thumb {
  background-color: color-mix(in srgb, var(--accent) 22%, var(--line));
}

::-webkit-scrollbar-thumb:hover {
  background-color: color-mix(in srgb, var(--accent) 40%, var(--line));
}
"""
)

HOME_TEMPLATE = Template(
    """# $name

> 光从很高的穹顶落下来，落在纸面上，就成了字。

![$name](assets/sky.svg)

*钢青的穹顶，一道斜下来的光*

## 这套主题

- **钢青穹顶**——标题栏与侧栏压冷一档，视线自然留在中间那页纸上
- **圣光纸白**——阅读区接近白、只留一点暖，长文读久了也不刺眼
- **穹光金**——暖金只落在小处：标题线、表头、引用角标与落款

## 光的三层

| 层 | 色值 | 落在哪里 |
| --- | --- | --- |
| 穹顶 | `#2f6e86` | 主按钮、链接、选中、标题装饰 |
| 纸面 | `#fcfdfb` | 阅读区、弹窗、代码块的底 |
| 穹光 | `#a8813f` | 标题下划线、表头、引用角标、落款 |

主色 `$primary` · 副色 `$secondary` · 浅色

## 写作小抄

- [x] 换上这套配色，界面像被一束光洗过
- [ ] 想把冷暖再挪一点，去「主题工作室 → 组件颜色」

```js
const vault = { light: "steel-blue", paper: "halo-white", gold: "dust" };
for (const [key, tone] of Object.entries(vault)) {
  console.log(`$${key.padEnd(6)} · $${tone}`);
}
```

> 把灯关掉，光会自己找进来。
"""
)


def data_url(path: Path, mime: str = "png") -> str:
    return f"data:image/{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_theme() -> dict:
    icon = data_url(make_icon(P, BUILD / "icon.png"))
    badge = data_url(make_badge(P, BUILD / "badge.png"))
    assert len(icon) < 700_000, len(icon)
    assert len(badge) < 700_000, len(badge)

    return {
        "format": "moread-theme",
        "version": 2,
        "name": NAME,
        "home": {"enabled": True},
        "style": {"enabled": True},
        "theme": {
            "mode": "light",
            "primary": P.primary,
            "secondary": P.secondary,
            "componentColors": component_colors(P),
            "brandIcon": {"type": "image", "value": icon},
            "stickers": [
                {
                    "type": "image",
                    "value": badge,
                    "x": 88,
                    "y": 13,
                    "size": STICKER_SIZE,
                    "rotation": -7,
                    "scope": "welcome",
                }
            ],
            "customButtons": CUSTOM_BUTTONS,
            "uiHidden": [],
        },
    }


def build_css() -> str:
    tokens = style_tokens(P)
    return CSS_TEMPLATE.substitute(
        primary=P.primary,
        secondary=P.secondary,
        marker=P.marker,
        ornament=P.ornament,
        h1Width=str(P.h1_width),
        **tokens,
    )


def build_home() -> str:
    return HOME_TEMPLATE.substitute(name=NAME, primary=P.primary, secondary=P.secondary)


def main() -> None:
    theme_text = json.dumps(build_theme(), ensure_ascii=False, indent=2) + "\n"
    qa_sheet(BUILD / "icon.png", BUILD / "badge.png", BUILD / "qa_sheet.png")
    css_text = build_css()
    home_text = build_home()
    sky_text = sky_art(P, component_colors(P))
    mist_text = mist_tile(component_colors(P))

    (ROOT / "theme.json").write_text(theme_text, encoding="utf-8", newline="\n")
    (ROOT / "style.css").write_text(css_text, encoding="utf-8", newline="\n")
    (ROOT / "home.md").write_text(home_text, encoding="utf-8", newline="\n")
    (ROOT / "assets" / "sky.svg").write_text(sky_text, encoding="utf-8", newline="\n")
    (ROOT / "assets" / "mist.svg").write_text(mist_text, encoding="utf-8", newline="\n")

    files = [
        ("theme.json", theme_text.encode("utf-8")),
        ("style.css", css_text.encode("utf-8")),
        ("home.md", home_text.encode("utf-8")),
        ("assets/sky.svg", sky_text.encode("utf-8")),
        ("assets/mist.svg", mist_text.encode("utf-8")),
    ]
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in files:
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)

    print(f"{NAME}  {P.mode}  primary {P.primary}  secondary {P.secondary}")
    for name, data in files:
        print(f"  {name:20s} {len(data) / 1024:8.1f} KB")
    print(f"  ZIP {ZIP_PATH.name} {ZIP_PATH.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
