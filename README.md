# 墨阅插件与主题包

墨阅（MoRead）的插件与主题包发布仓库。应用本体：[XingL-Alp0/MoReader](https://github.com/XingL-Alp0/MoReader)。

- 插件源码与成品：`Plugin/<插件 id>/`
- 主题包源码与成品：`ThemePacks/`
- 插件成品也会上传到 [Releases](https://github.com/XingL-Alp0/moread-plugin-and-themepacks/releases)，每个插件一个独立 Release。

## 插件

| 插件 | 版本 | 功能 | 安装包 |
| --- | --- | --- | --- |
| 示例插件 · 提示卡 | 1.0.0 | `[note title=… content=…]` 提示卡 + 插入按钮 | `Plugin/moread-sample/Release/moread-sample-1.0.0.zip` |
| 更多分割线 | 1.0.0 | `[hr style=wave\|dots\|double]`，演示 `resources` 资源引用 | `Plugin/moread-dividers/Release/moread-dividers-1.0.0.zip` |
| 办公格式工具 | 1.1.0 | 导入 Word（`.docx/.docm`）、导出 PDF、插入分页线 | `Plugin/moread-office/Release/moread-office-1.1.0.zip` |
| English UI | 1.0.0 | 用 `renderer` 脚本把界面切换成英文，可切回中文 | `Plugin/moread-en/Release/moread-en-1.0.0.zip` |

安装：墨阅「设置 → 插件管理 → 安装插件（.zip）」选择对应 zip。桌面与 Android 通用；Android 只能通过 zip 安装到应用私有目录。

每个插件的 GitHub Release（可直接下载 zip）：

- [moread-sample 1.0.0](https://github.com/XingL-Alp0/moread-plugin-and-themepacks/releases/tag/plugin-moread-sample-v1.0.0)
- [moread-dividers 1.0.0](https://github.com/XingL-Alp0/moread-plugin-and-themepacks/releases/tag/plugin-moread-dividers-v1.0.0)
- [moread-office 1.1.0](https://github.com/XingL-Alp0/moread-plugin-and-themepacks/releases/tag/plugin-moread-office-v1.1.0)
- [moread-en 1.0.0](https://github.com/XingL-Alp0/moread-plugin-and-themepacks/releases/tag/plugin-moread-en-v1.0.0)

- 插件启用后，桌面格式栏出现该插件的图标按钮，手机收进「插件」下拉。
- 有 `commands` 的插件会在「更多」菜单增加导入 / 导出 / 工具命令（导入命令也会出现在欢迎页）。
- 插件是可执行本地代码，墨阅不做沙箱；只安装可信来源。

## 主题包

| 主题 | 模式 | 成品 |
| --- | --- | --- |
| 宣纸 · 朱砂 | 浅色 | `ThemePacks/宣纸朱砂.moread-theme.zip` |
| 青瓷 · 烟雨 | 浅色 | `ThemePacks/青瓷烟雨.moread-theme.zip` |
| 藕荷 · 晚照 | 浅色 | `ThemePacks/藕荷晚照.moread-theme.zip` |
| 墨夜 · 深蓝 | 深色 | `ThemePacks/墨夜深蓝.moread-theme.zip` |
| 松烟 · 青苔 | 深色 | `ThemePacks/松烟青苔.moread-theme.zip` |
| 落霞 · 陶土 | 深色 | `ThemePacks/落霞陶土.moread-theme.zip` |
| 星璃 · 星月书库 | 深色 · 角色主题 | `ThemePacks/星璃_星月书库.moread-theme.zip` |

导入：「主题工作室 → 主题包 → 导入主题包」，或把 zip 拖进窗口。导入会整体替换当前主题，不改文档。

六套配色主题包由 `ThemePacks/_palette-suite/` 生成，细节见该目录的 README。

## 目录结构

```text
Plugin/
  moread-sample/
    plugin.json / index.js / README.md / assets/
    Release/moread-sample-1.0.0.zip
  moread-dividers/ ...
  moread-office/ ...
  moread-en/
ThemePacks/
  宣纸朱砂.moread-theme/          # 源码：theme.json、style.css、home.md、assets/
  宣纸朱砂.moread-theme.zip       # 成品
  ...
  _palette-suite/                 # 六套配色的生成与校验脚本
scripts/
  pack-plugin.ps1
```

## 从源码打包插件

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/pack-plugin.ps1 Plugin/moread-en
```

产物写入 `Plugin/<id>/Release/<id>-<version>.zip`，`plugin.json` 位于压缩包根目录，可直接安装。

## 主题包开发

主题包字段、限制与排错见主仓库的 [主题包制作指导](https://github.com/XingL-Alp0/MoReader/blob/main/docs/主题包制作指导.md)；插件开发见 [插件制作指导](https://github.com/XingL-Alp0/MoReader/blob/main/插件制作指导.md)。

## 许可

GPL-3.0-only，见 [LICENSE](LICENSE)。
