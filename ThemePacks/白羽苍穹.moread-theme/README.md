# 白羽 · 苍穹

墨阅（MoRead）主题包：钢青穹顶 + 圣光纸白 + 一缕穹光金。
配色取自一张冷调「白羽 / 光门」插画的取色统计，**参考图本身不随包分发**——包里只有按这套配色重新绘制的矢量插画、程序生成的图标与徽章。

成品：`../白羽苍穹.moread-theme.zip`（约 139 KB）

## 包里有什么

| 文件 | 说明 |
| --- | --- |
| `theme.json` | 主题清单：浅色模式、22 个组件颜色、软件图标（512×512 PNG）、欢迎页徽章贴纸、2 个自定义按钮 |
| `style.css` | 穹顶光带、标题金线、引用角标、代码/表格/按钮质感，以及代码高亮、语义色、阴影与圆角 |
| `home.md` | 欢迎页：一句话、自绘主图、三条设计说明、配色表、写作小抄、题记 |
| `assets/sky.svg` | 1200×400 主页主图：钢青长厅、圆形光门、飘落的羽（手写路径） |
| `assets/mist.svg` | 280×280 霜纹平铺底图：噪点 + 稀疏冷光点 |

`theme.json` 里另有两张程序生成的 PNG：

- **软件图标**：512×512，钢青渐变圆角方块 + 宋体「羽」+ 细光环 + 暖金圆点，27 px 标题栏下仍能看出单字
- **欢迎页徽章**：256×256，细双环 + 一点光星，贴在欢迎页右上方，只在欢迎页出现

## 配色

参考图的取色非常集中：99% 的彩色像素落在 195–210° 这一小段冷蓝里，只有极少量暖白/暖金高光。于是这套主题只用三枚锚点：

| 用途 | 色值 | 来源 / 落点 |
| --- | --- | --- |
| 主强调 | `#2f6e86` | 墙面钢青（图中 `#4d7084`）压深，用于按钮、链接、选中、标题装饰 |
| 副强调 | `#a8813f` | 光晕与瞳色里的那一点暖金，用于标题下划线、表头、引用角标、落款 |
| 应用底 | `#d7e5ec` | 雾灰（`#b6bcc1`）往蓝里推，标题栏、侧栏、状态栏都在这一档里排 |
| 阅读纸 | `#fcfdfb` | 羽翼与光晕的暖白（`#e3e2e0` / `#f8f6f1`），只留一点暖 |
| 正文 | `#152730` | 图中最深的钢青（`#142731`），比纯黑柔和 |

22 个组件颜色由这五枚锚点（两强调 + 三中性）按固定关系推导（`_build/palette.py`），四级文字沿主色色相排布，避免往暖灰里漂。
所有对比度都按实际色值算过：正文/纸张 15.1、次要 7.8、辅助 4.9、弱化 2.9、主强调/纸张 5.6、
副强调/纸张 3.5、按钮字/主强调 5.5、代码字/代码底 13.0、九种高亮 3.2–5.9。

## 设计约定

1. **浅色固定**：`theme.mode = "light"`，22 个组件颜色按浅色给定。切到深色模式时界面仍是这套浅色配色，这是主题包的预期行为（与 `_palette-suite` 六套一致）。
2. **只取色，不取图**：`assets/` 里只有两个手写 SVG，没有任何位图；图标与徽章是新画的 PNG，不是参考图的裁切或描摹。
3. **全部离线**：没有远程字体、远程图片、`@import`；`style.css` 里唯一的 `!important` 用来指定按钮文字色（应用默认按亮度一刀切，浅色强调色会得到对比不足的暖白字）。
4. **按钮只用安全 API**：「落款」用 `app.insert()` 插入当天日期，「选中成引」用 `app.replaceSelection()` 把选区变成引用；不读写文件、不发网络请求。
5. **不改界面结构**：`uiHidden` 为空，导入后功能与默认主题一致；贴纸 `scope` 是 `welcome`，读文档时不会挡字。

## 重新生成 / 校验

```powershell
$py = "C:\Users\alp0_\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$node = "C:\Users\alp0_\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
$team = "D:\dev\tools\moread-plugin-and-themepacks\ThemePacks\白羽苍穹.moread-theme"

& $py "$team\_build\palette.py"      # 打印 22 色与对比度，写 palette_report.txt
& $py "$team\_build\build.py"        # 写 theme.json / style.css / home.md / assets 并打包 ZIP
& $py "$team\_build\validate.py"     # 按墨阅导入规则检查结构、资源、对比度、体积

& $node "$team\_build\preview.mjs"   # 生成预览 HTML（默认找 ../../../mdreader-pro 的样式表）
& $node "$team\_build\test_buttons.mjs"  # 用 mock app 跑一遍按钮脚本
& $py "$team\_build\card.py"         # 配色速查卡 _build/palette_card.png

powershell -NoProfile -ExecutionPolicy Bypass -File "$team\_build\verify.ps1"  # 真实实例导入验证
```

`build.py` 只依赖 Pillow 与标准库；`preview.mjs` 通过 `MOREAD_APP_DIR` 找墨阅源码（默认 `D:\dev\tools\mdreader-pro`），
预览截图用无头 Edge 渲染 `_build/preview_*.html`（1280×820），产物见 `_build/preview_welcome.png`、`_build/preview_reading.png`。
`verify.ps1` 会用隔离配置目录 `tmp\theme-verify-baiyu` 启动开发实例，导入 ZIP、点掉确认框，
读回 `--accent` / `--paper` / `--ink` / 主页、贴纸与按钮，截图存 `_build/verify/`。

## 导入

墨阅 →「主题工作室 → 主题包 → 导入主题包」，选 `白羽苍穹.moread-theme.zip`；也可以把 ZIP 拖进窗口，
或 `MoRead.exe --import-theme="<zip 路径>"`。导入会整体替换当前主题（配色、组件颜色、图标、贴纸、按钮、主页、CSS），**不改文档**。
因为包里带脚本按钮，导入时会先弹确认框，可点「仅导入外观」跳过按钮。

## 目录

```
白羽苍穹.moread-theme/
├── theme.json        # 清单（含图标与徽章 data URL）
├── style.css         # 样式层
├── home.md           # 欢迎页
├── assets/
│   ├── sky.svg       # 主页主图（自绘）
│   └── mist.svg      # 霜纹平铺（自绘）
└── _build/
    ├── palette.py        # 锚点 → 22 色 + 对比度报告
    ├── artwork.py        # SVG 主图、霜纹、图标、徽章、QA 对照图
    ├── build.py          # 生成包目录与 ZIP
    ├── validate.py       # 导入规则 + 对比度 + 体积/版权约束
    ├── preview.mjs       # 预览 HTML
    ├── test_buttons.mjs  # 按钮脚本的 mock 测试
    ├── card.py           # 配色速查卡
    ├── verify.ps1        # 真实实例导入验证
    ├── palette_card.png  # 配色速查卡（不进入 ZIP）
    └── preview_*.png     # 预览截图（不进入 ZIP）
```
