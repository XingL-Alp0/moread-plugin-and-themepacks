'use strict';

/**
 * English UI plugin: translates the application chrome in place.
 *
 * The script runs inside the renderer (after the app is ready) and only walks
 * UI surfaces — the editor, preview, custom home page, tabs and user file names
 * are skipped. Original strings are kept in memory so disabling restores them.
 */

const STORAGE_KEY = 'moread.lang';

const SKIP_SELECTOR = [
  '.cm-editor',
  '.cm-content',
  '#preview',
  '.markdown-body',
  '.custom-home',
  '.tab',
  '.recent-item',
  '.favorite-item',
  '.note-item',
  'script',
  'style'
].join(',');

const DICT = {
  '和': 'and',
  '或将': 'or drag',
  '很轻': 'softly',
  '墨阅': 'MoRead',
  '墨阅 MoRead': 'MoRead',
  '打开': 'Open',
  '清空': 'Clear',
  '阅读': 'Reading',
  '分栏': 'Split',
  '编辑': 'Edit',
  '正文': 'Body',
  '格式': 'Format',
  '插件': 'Plugins',
  '同步': 'Sync',
  '表格': 'Table',
  '设置': 'Settings',
  '加粗': 'Bold',
  '斜体': 'Italic',
  '引用': 'Quote',
  '颜色': 'Colour',
  '应用': 'Apply',
  '外观': 'Appearance',
  '主题': 'Theme',
  '浅色': 'Light',
  '深色': 'Dark',
  '全部': 'All',
  '异常': 'Failed',
  '新建': 'New',
  '保存': 'Save',
  '查找': 'Find',
  '版本': 'Version',
  '完成': 'Done',
  '标题': 'Heading',
  '色彩': 'Colour',
  '主页': 'Home',
  '样式': 'Style',
  '图标': 'Icon',
  '贴纸': 'Stickers',
  '按钮': 'Buttons',
  '界面': 'Interface',
  '插入': 'Insert',
  '内容': 'Content',
  '取消': 'Cancel',
  '行内': 'Inline',
  '结构': 'Structure',
  '源码': 'Source',
  '上移': 'Move up',
  '下移': 'Move down',
  '圆角': 'Rounded',
  '圆形': 'Circle',
  '方形': 'Square',
  '删除': 'Delete',
  '注册': 'Register',
  '更多': 'More',
  '链接': 'Link',
  '撤销': 'Undo',
  '恢复': 'Redo',
  '关闭': 'Close',
  '主色': 'Primary',
  '辅色': 'Secondary',
  '收藏夹': 'Favorites',
  '笔记夹': 'Notes',
  '可视化': 'Visual',
  '已保存': 'Saved',
  '图片…': 'Image…',
  '链接…': 'Link…',
  '分割线': 'Horizontal rule',
  '删除线': 'Strikethrough',
  '已启用': 'Enabled',
  '已停用': 'Disabled',
  '快捷键': 'Shortcuts',
  '另存为': 'Save as',
  '知道了': 'Got it',
  '主题包': 'Theme pack',
  '导出为': 'Export as',
  '，内含': ', containing',
  '无边框': 'Borderless',
  '六边形': 'Hexagon',
  '颜色值': 'Colour value',
  '新建文档': 'New document',
  '最近打开': 'Recent',
  '收藏当前': 'Favorite current',
  '新建笔记': 'New note',
  '文档大纲': 'Outline',
  '展开全部': 'Expand all',
  '收起全部': 'Collapse all',
  '标题 1': 'Heading 1',
  '标题 2': 'Heading 2',
  '标题 3': 'Heading 3',
  '标题 4': 'Heading 4',
  '把想法，': 'Turn ideas, ',
  '公式、代码、颜色与纸上的文字，': 'Math, code, colour and paper, ',
  '还没有收藏。点「收藏当前」或「添加路径…」把文档路径存进来。': 'No favorites yet. Use “Favorite current” or “Add path…” to save document paths.',
  '打开文件': 'Open file',
  '另存为…': 'Save as…',
  '代码块…': 'Code block…',
  '行内代码': 'Inline code',
  '无序列表': 'Bullet list',
  '有序列表': 'Numbered list',
  '任务列表': 'Task list',
  '文字颜色': 'Text colour',
  '文字高亮': 'Highlight',
  '更多颜色': 'More colours',
  '跟随系统': 'System',
  '自动换行': 'Wrap lines',
  '同步滚动': 'Sync scrolling',
  '自动保存': 'Auto-save',
  '尚未关联': 'Not associated',
  '插件管理': 'Plugins',
  '关闭标签': 'Close tab',
  '收起侧栏': 'Hide sidebar',
  '显示主页': 'Show home',
  '# 标题': '# Heading',
  '`代码`': '`code`',
  '块级公式': 'Display math',
  '主题色调': 'Theme tone',
  '主强调色': 'Primary accent',
  '副强调色': 'Secondary accent',
  '恢复默认': 'Reset to default',
  '快速配色': 'Quick palette',
  '全部继承': 'Inherit all',
  '主页内容': 'Home content',
  '插入图片': 'Insert image',
  '效果预览': 'Preview',
  '软件图标': 'App icon',
  '当前图标': 'Current icon',
  '上传图片': 'Upload image',
  '填入示例': 'Fill example',
  '添加按钮': 'Add button',
  '主题包库': 'Theme pack library',
  '当前主题': 'Current theme',
  '主题名称': 'Theme name',
  '分享建议': 'Sharing note',
  '界面元素': 'UI elements',
  '全部显示': 'Show all',
  '插入元素': 'Insert element',
  '独立公式': 'Display math',
  '删除公式': 'Delete math',
  '仅此图表': 'This diagram only',
  '＋ 子项': '+ Child',
  '＋ 同级': '+ Sibling',
  '＋ 连线': '+ Edge',
  '← 提升': '← Promote',
  '降级 →': 'Demote →',
  '删除图表': 'Delete diagram',
  '复制源码': 'Copy source',
  '检查中…': 'Checking…',
  '设为默认': 'Set as default',
  '取消关联': 'Unassociate',
  '切换主题': 'Toggle theme',
  '更多操作': 'More actions',
  '段落级别': 'Paragraph level',
  '格式菜单': 'Format menu',
  '插入表格': 'Insert table',
  '插入内容': 'Insert content',
  '屏幕取色': 'Colour picker',
  '搜索插件': 'Search plugins',
  '筛选插件': 'Filter plugins',
  '节点形状': 'Node shape',
  '未打开文档': 'No document',
  '添加路径…': 'Add path…',
  '新建文件夹': 'New folder',
  '导出纯文本': 'Export plain text',
  '主题工作室': 'Theme Studio',
  '公式编辑器': 'Math editor',
  '编辑器字号': 'Editor font size',
  '编辑与阅读': 'Editing & reading',
  '写作与阅读': 'Writing & reading',
  '显示与主题': 'Display & theme',
  '生成的色集': 'Generated palette',
  '图片地址。': 'image URL.',
  '页面样式包': 'Page stylesheet',
  '启用样式包': 'Enable stylesheet',
  '自定义按钮': 'Custom buttons',
  '导入主题包': 'Import theme pack',
  '图表编辑器': 'Diagram editor',
  '保存更改？': 'Save changes?',
  '导出 ZIP': 'Export ZIP',
  '点击关联墨阅': 'Click to associate',
  '约 1 分钟': '~1 min',
  '分享当前文档': 'Share current document',
  '导出 PDF': 'Export PDF',
  '帮助与快捷键': 'Help & shortcuts',
  '默认打开方式': 'Default app',
  '重新扫描插件': 'Rescan plugins',
  '打开插件目录': 'Open plugin folder',
  '打开配置目录': 'Open config folder',
  '**粗体**': '**bold**',
  '从主题色生成': 'Derive from accents',
  'CSS 内容': 'CSS',
  '上传贴纸图片': 'Upload sticker image',
  '从剪贴板导入': 'Import from clipboard',
  '专注阅读布局': 'Focus layout',
  '风从窗边经过，': 'Wind drifts past the window,',
  '继续上次的阅读': 'Continue reading',
  '还没有最近文档': 'No recent documents',
  '导出 HTML': 'Export HTML',
  '在文件夹中显示': 'Reveal in folder',
  '从磁盘重新载入': 'Reload from disk',
  '注册为打开方式': 'Register as default app',
  '正在加载插件…': 'Loading plugins…',
  '加粗 / 斜体': 'Bold / italic',
  '放大 / 缩小': 'Zoom in / out',
  '设置会自动保存': 'Settings save automatically',
  '使用自定义主页': 'Use custom home page',
  '导出 .zip': 'Export .zip',
  '复制 JSON': 'Copy JSON',
  '显示或隐藏侧栏': 'Show or hide sidebar',
  '.md 打开方式': '.md default app',
  '打开默认应用设置': 'Open default apps settings',
  '复制 LaTeX': 'Copy LaTeX',
  '# 关于秋天的备忘': '# Notes on autumn',
  '注册为默认打开方式': 'Register as default app',
  '预览字号会同步调整': 'Preview size follows',
  '链接 / 行内代码': 'Links / inline code',
  '导入 CSS 文件': 'Import CSS file',
  '主题设置会自动保存': 'Theme settings save automatically',
  '文字颜色 / 高亮': 'Text colour / highlight',
  '把 .md 交给墨阅': 'Hand .md files to MoRead',
  '行内公式…（编辑器）': 'Inline math… (editor)',
  '块级公式…（编辑器）': 'Display math… (editor)',
  'Mermaid 图表': 'Mermaid diagram',
  '长行不出现横向滚动条': 'No horizontal scrolling',
  '安装插件（.zip）': 'Install plugin (.zip)',
  '组件颜色（单独覆盖）': 'Component colours (overrides)',
  '图片；也兼容导入旧版': 'images; legacy packs import too',
  '文档有未保存的更改。': 'The document has unsaved changes.',
  '让 .md 找到墨阅': 'Let .md find MoRead',
  '正在读取当前关联状态': 'Reading association status',
  '第 1 行，第 1 列': 'Ln 1, Col 1',
  'Markdown 小抄': 'Markdown cheat sheet',
  '高亮、徽章、第二层强调': 'Highlights, badges, secondary emphasis',
  '主页 Markdown': 'Home Markdown',
  '地址；受安全策略限制，': 'URL; restricted by policy,',
  '加粗 (Ctrl+B)': 'Bold (Ctrl+B)',
  '斜体 (Ctrl+I)': 'Italic (Ctrl+I)',
  '链接 (Ctrl+K)': 'Link (Ctrl+K)',
  '撤销 (Ctrl+Z)': 'Undo (Ctrl+Z)',
  '恢复 (Ctrl+Y)': 'Redo (Ctrl+Y)',
  '保存 (Ctrl+S)': 'Save (Ctrl+S)',
  '图标，例如 ✦ 或 ⏱': 'icon, e.g. ✦ or ⏱',
  '写成 Markdown.': 'into Markdown.',
  '编辑器和预览保持同步位置': 'Editor and preview stay in sync',
  '新建 / 打开 / 保存': 'New / open / save',
  '把当前主题存为新的主题包': 'Save the current theme as a new pack',
  '按钮名称，例如：插入日期': 'Button label, e.g. Insert date',
  '都安静地待在这一个窗口里。': 'all live quietly in one window.',
  'Ctrl+Enter 确认': 'Ctrl+Enter to confirm',
  '阅读模式 (Ctrl+1)': 'Reading (Ctrl+1)',
  '分栏模式 (Ctrl+2)': 'Split (Ctrl+2)',
  '编辑模式 (Ctrl+3)': 'Source (Ctrl+3)',
  '行内代码 (Ctrl+`)': 'Inline code (Ctrl+`)',
  '拖动调整分栏宽度，双击复位': 'Drag to resize, double-click to reset',
  '搜索插件名称、作者或 ID': 'Search plugins by name, author or ID',
  '松手，打开 Markdown': 'Drop to open Markdown',
  '按钮、链接、选中态、标题装饰': 'Buttons, links, selection, headings',
  '远程样式与远程字体会被拦截。': 'Remote styles and fonts are blocked.',
  '可视化编辑 (Ctrl+4)': 'Visual (Ctrl+4)',
  '行内公式（双击公式可再次编辑）': 'Inline math (double-click to edit)',
  'HTML 代码块可点击「预览」': 'HTML blocks can be previewed',
  '跟随系统，或固定为浅色 / 深色': 'Follow system, or fix light / dark',
  '停止输入 1.5 秒后保存已有文件': 'Save existing files 1.5s after typing stops',
  '主页 (Ctrl+Shift+H)': 'Home (Ctrl+Shift+H)',
  '阅读 / 分栏 / 编辑 / 可视化': 'Reading / split / source / visual',
  '选中文字后应用；不选中则插入示例文字。': 'Applies to the selection; inserts sample text otherwise.',
  '写入当前用户的文件关联与「打开方式」。': 'Writes file associations for the current user.',
  '公式编辑器 (Ctrl+Shift+M)': 'Math editor (Ctrl+Shift+M)',
  '输入 LaTeX，例如 E = mc^2': 'Enter LaTeX, e.g. E = mc^2',
  '点击左侧符号插入，Ctrl+Enter 确认': 'Click a symbol to insert; Ctrl+Enter to confirm',
  '从主强调色与副强调色生成整套界面颜色，实时生效。': 'Generate the whole palette from the two accents in real time.',
  '主题包。切换主题包只影响外观，不会改动任何文档。': 'Theme packs. Switching only changes the look, never documents.',
  '显示 / 隐藏侧栏 (Ctrl+Shift+B)': 'Show / hide sidebar (Ctrl+Shift+B)',
  '配色跟随主题 › 组件颜色 · 图表主色 / 辅色': 'Colours follow the theme › component colours · diagram accents',
  '只导入可信来源的 CSS：样式可以隐藏按钮、遮挡界面。': 'Only import CSS you trust: styles can hide buttons or cover the UI.',
  '将 .md、.markdown、.mdown 注册到墨阅': 'Register .md, .markdown and .mdown with MoRead',
  '添加到界面上的装饰贴纸。添加后可直接拖动，双击贴纸删除。': 'Decorative stickers. Drag to move, double-click to remove.',
  '文件拖进窗口 · KaTeX 公式 · 语法高亮 · 取色器': 'Drag files in · KaTeX · syntax highlighting · colour picker',
  '可视化模式：直接在渲染结果上编辑，再转回 Markdown。': 'Visual mode: edit the rendered page, then convert back to Markdown.',
  '更换标题栏图标与当前窗口图标。任务栏固定图标由安装包资源决定。': 'Change the title-bar and window icon. The taskbar icon comes from the installer.',
  '主页图片会复制到该主题包自己的资源目录，删除主题包时一并清理。': "Home images are copied into the pack's assets and removed with it.",
  'Windows 会打开系统设置，请选择「墨阅 MoRead」。': 'Windows opens Settings; choose “MoRead” there.',
  '隐藏不需要的界面元素，获得更专注的阅读空间。内容本身不会被隐藏。': 'Hide UI elements for a calmer reading space. Content is never hidden.',
  '建议上传正方形 PNG / JPG / WebP，最大 1 MB。': 'Upload a square PNG / JPG / WebP, max 1 MB.',
  '支持 .md / .markdown / .mdown / .txt': 'Supports .md / .markdown / .mdown / .txt',
  '主题包（含主页与图片），也可以直接把主题包或 CSS 拖进窗口导入。': 'Theme packs (home page and images included); you can also drag a pack or CSS into the window.',
  '先点「从主题色生成」得到整套组件颜色，再保存/导出，换机后效果一致。': 'Click “Derive from accents” to fill component colours, then save/export for a consistent look elsewhere.',
  '样式会插到页面最后，优先级高于内置样式。CSS 里引用图片请用绝对路径或': 'The stylesheet is appended last and outranks built-ins. For images use absolute paths or',
  '不设置时跟随主题与主/副强调色自动生成；单独设置后该组件将使用自定义颜色。': 'Unset follows the theme accents; once set, the component uses the custom colour.',
  '按钮会在右下角出现，点击时在当前窗口执行 JavaScript。只添加你信任的代码。': 'Buttons appear in the bottom-right and run JavaScript in this window. Only add code you trust.',
  '导入一份 CSS，直接作用在墨阅界面上。适合调整圆角、阴影、间距，或做一整套视觉风格。': 'Import CSS that applies to MoRead itself — radii, shadows, spacing, or a whole visual style.',
  '把 Markdown 文件交给你常用的编辑器。关联是当前用户级别的，不需要管理员权限。': 'Hand Markdown files to your editor. Associations are per-user and need no admin rights.',
  '图片建议用「插入图片」添加：文件会复制到墨阅的主题资源目录，导出主题包时一起打包。也可直接写': 'Prefer “Insert image”: files are copied into the theme assets and packed on export. Or write',
  '自定义按钮的 JavaScript、CSS 样式都会包含在主题包里，导入陌生主题包前请确认来源可信。': 'Button JavaScript and CSS ship inside the pack; verify the source before importing an unfamiliar pack.',
  '用 Markdown 替换欢迎页的内容：可以放标题、说明、图片、链接和公式。留空或关闭时显示默认主页。': 'Replace the welcome page with Markdown: headings, text, images, links, math. Empty or off shows the default home.',
  '导入的主题会保存到本地库，可以随时切换、修改后覆盖更新，或者删除。每个主题包的主页与图片各自独立存放。': 'Imported themes are kept in a local library you can switch, overwrite or delete. Home pages and images are stored per pack.',
  'Windows 10/11 会对默认应用做保护：注册完成后，在系统设置里选择「墨阅 MoRead」并设为默认。': 'Windows 10/11 protects default apps: after registering, pick “MoRead” in Settings and make it the default.',
  '插件是可执行本地代码的扩展：能增加 Markdown 自定义元素和脚本按钮，脚本按钮在被点击时可读写本机文件。只安装和启用可信来源的插件。': 'Plugins are local executable extensions: they add Markdown elements and script buttons that can read and write local files. Only install and enable trusted plugins.',
  '右上角调色板按钮打开主题工作室：自定义主/副强调色、软件图标、贴纸、自定义 JS 按钮、隐藏界面元素，还能写自定义主页和导入 CSS 样式包。整套主题可以导出为': 'The palette button opens the Theme Studio: accents, app icon, stickers, custom JS buttons, hidden UI, a custom home page and CSS. Export the whole theme as a',
  '元素': 'Elements',
  '命令': 'Commands',
  '权限': 'Permissions',
  '入口': 'Entry',
  '目录': 'Folder',
  '资源': 'Resources',
  '未声明': 'Not declared',
  '无': 'None',
  '详情': 'Details',
  '收起': 'Collapse',
  '卸载': 'Uninstall',
  '卸载插件': 'Uninstall plugin',
  '覆盖安装': 'Overwrite',
  '仅运行一次': 'Run once',
  '信任并运行': 'Trust and run',
  '用户安装': 'User',
  '内置': 'Built-in',
  '已加载': 'Loaded',
  '未加载': 'Not loaded',
  '加载失败': 'Load failed',
  '停用': 'Disable',
  '启用': 'Enable',
  '收藏': 'Favorite',
  '重命名': 'Rename',
  '分享': 'Share',
  '导出': 'Export',
  '导入': 'Import',
  '复制': 'Copy',
  '粘贴': 'Paste',
  '确认': 'Confirm',
  '安装一个 .zip 插件包，或把插件目录放进用户数据目录的 plugins/ 下。启用后会出现在格式栏。': 'Install a .zip plugin package, or copy a plugin folder into plugins/ under the user data directory. Enabled plugins appear in the format bar.',
  '点「安装插件（.zip）」选择插件包；Android 版插件保存在应用私有目录。启用后会出现在格式栏。': 'Tap “Install plugin (.zip)” to choose a package; on Android plugins live in app-private storage. Enabled plugins appear in the format bar.',
  '插件是可执行本地代码的扩展：能增加 Markdown 自定义元素和脚本按钮，脚本按钮在被点击时可读写本机文件。只安装和启用可信来源的插件。': 'Plugins are local executable extensions: they add Markdown elements and script buttons that can read and write local files. Only install and enable trusted plugins.',
  '内置插件只能停用，不能卸载。': 'Bundled plugins can only be disabled, not uninstalled.',
  '正文文字': 'Body text',
  '次要文字': 'Secondary text',
  '辅助文字': 'Muted text',
  '弱化文字': 'Faint text',
  '组件颜色': 'Component colours',
  '页面样式': 'Page style',
  '标题装饰': 'Heading decoration',
  '强调色': 'Accent',
  '文档': 'Document',
  '文件': 'File',
  '编辑': 'Edit',
  '查看': 'View',
  '帮助': 'Help',
  '关于': 'About',
  '语言': 'Language',
  '英文': 'English',
  '中文': 'Chinese',
  '切换为中文': 'Switch to Chinese'
};

const PATTERNS = [
  [/^(\d+) 个元素 · (\d+) 个按钮(?: · (\d+) 个命令)?(?: · (\d+) 个资源)?$/, (m) => {
    let text = `${m[1]} ${plural(m[1], 'element', 'elements')} · ${m[2]} ${plural(m[2], 'button', 'buttons')}`;
    if (m[3] !== undefined && m[3] !== '0') text += ` · ${m[3]} ${plural(m[3], 'command', 'commands')}`;
    if (m[4] !== undefined && m[4] !== '0') text += ` · ${m[4]} ${plural(m[4], 'resource', 'resources')}`;
    return text;
  }],
  [/^(.+) · (\d+) 个元素 · (\d+) 个按钮(?: · (\d+) 个命令)?(?: · (\d+) 个资源)?$/, (m) => {
    let text = `${m[1]} · ${m[2]} ${plural(m[2], 'element', 'elements')} · ${m[3]} ${plural(m[3], 'button', 'buttons')}`;
    if (m[4] !== undefined && m[4] !== '0') text += ` · ${m[4]} ${plural(m[4], 'command', 'commands')}`;
    if (m[5] !== undefined && m[5] !== '0') text += ` · ${m[5]} ${plural(m[5], 'resource', 'resources')}`;
    return text;
  }],
  [/^共 (\d+) 个插件(?: · (\d+) 个已启用)?(?: · (\d+) 个加载失败)?(?: · 筛选后 (\d+) 个)?$/, (m) => {
    let text = `${m[1]} ${plural(m[1], 'plugin', 'plugins')}`;
    if (m[2] !== undefined) text += ` · ${m[2]} enabled`;
    if (m[3] !== undefined && m[3] !== '0') text += ` · ${m[3]} failed`;
    if (m[4] !== undefined) text += ` · ${m[4]} shown`;
    return text;
  }],
  [/^(\d+) 个元素$/, (m) => `${m[1]} ${plural(m[1], 'element', 'elements')}`],
  [/^(\d+) 个按钮$/, (m) => `${m[1]} ${plural(m[1], 'button', 'buttons')}`],
  [/^(\d+) 个命令$/, (m) => `${m[1]} ${plural(m[1], 'command', 'commands')}`],
  [/^(\d+) 个资源$/, (m) => `${m[1]} ${plural(m[1], 'resource', 'resources')}`],
  [/^(\d+) 字 · (\d+) 字符 · 约 (\d+) 分钟$/, (m) => `${m[1]} words · ${m[2]} chars · ~${m[3]} min`],
  [/^(\d+) 字$/, '$1 words'],
  [/^(\d+) 字符$/, '$1 chars'],
  [/^第 (\d+) 行，第 (\d+) 列$/, (m) => `Ln ${m[1]}, Col ${m[2]}`],
  [/^(.*) — 墨阅 MoRead$/, '$1 — MoRead'],
  [/^(\d+) 分钟前$/, (m) => `${m[1]} min ago`],
  [/^(\d+) 小时前$/, (m) => `${m[1]} h ago`],
  [/^(\d+) 天前$/, (m) => `${m[1]} d ago`],
  [/^刚刚$/, 'just now'],
  [/^昨天$/, 'yesterday'],
  [/^已执行「(.+)」$/, 'Ran “$1”'],
  [/^已新建空白文档$/, 'New blank document'],
  [/^已安装插件「(.+)」/, 'Installed plugin “$1”'],
  [/^已卸载「(.+)」$/, 'Uninstalled “$1”'],
  [/^已复制$/, 'Copied'],
  [/^已保存$/, 'Saved'],
  [/^PDF 已导出$/, 'PDF exported'],
  [/^HTML 已导出$/, 'HTML exported'],
  [/^纯文本已导出$/, 'Plain text exported'],
  [/^加载失败：(.+)$/, 'Load failed: $1'],
  [/^(.+) 已导出$/, '$1 exported'],
  [/^当前平台不支持插件管理（仅桌面端可用）。$/, 'Plugin management is unavailable on this platform.'],
  [/^还没有安装插件$/, 'No plugins installed yet'],
  [/^没有匹配的插件$/, 'No matching plugins'],
  [/^没有已启用的插件$/, 'No enabled plugins'],
  [/^没有已停用的插件$/, 'No disabled plugins'],
  [/^没有加载失败的插件$/, 'No failed plugins'],
  [/^运行这个脚本？$/, 'Run this script?'],
  [/^覆盖已安装的插件？$/, 'Overwrite the installed plugin?'],
  [/^卸载这个插件？$/, 'Uninstall this plugin?'],
  [/^删除这个笔记？$/, 'Delete this note?'],
  [/^删除这个文件夹？$/, 'Delete this folder?'],
  [/^保存更改？$/, 'Save changes?'],
  [/^「(.+)」来自(.+)。脚本以当前窗口权限执行，可以读写本机文件、访问网络。$/, (m) => `“${m[1]}” comes from ${m[2]}. Scripts run with this window's privileges and can read/write local files and access the network.`],
  [/^「(.+)」会从用户插件目录删除，它提供的元素、按钮和命令随后消失。$/, (m) => `“${m[1]}” will be removed from the user plugin folder; its elements, buttons and commands disappear.`],
  [/^「(.+)」已经安装(?:（版本 (.+)）)?，继续会用插件包里的版本替换它。$/, (m) => `“${m[1]}” is already installed${m[2] ? ` (version ${m[2]})` : ''}; continuing replaces it with the version in the package.`],
  [/^先打开一个文档$/, 'Open a document first'],
  [/^无法打开文件：(.+)$/, 'Cannot open file: $1'],
  [/^打开文件失败：(.+)$/, 'Failed to open file: $1'],
  [/^导出失败：(.+)$/, 'Export failed: $1'],
  [/^导出 PDF 失败：(.+)$/, 'PDF export failed: $1'],
  [/^安装失败：(.+)$/, 'Install failed: $1'],
  [/^卸载失败：(.+)$/, 'Uninstall failed: $1'],
  [/^插件操作失败：(.+)$/, 'Plugin action failed: $1'],
  [/^脚本执行失败：(.+)$/, 'Script failed: $1']
];

let enabled = false;
let observer = null;
const textOriginals = new Map();
const attrOriginals = new Map();

function isSkipped(node) {
  const element = node.nodeType === 1 ? node : node.parentElement;
  if (!element) return false;
  try {
    return Boolean(element.closest(SKIP_SELECTOR));
  } catch {
    return false;
  }
}

const PHRASES = [
  ['（工具）', ' (tools)'],
  ['（导入）', ' (import)'],
  ['（导出）', ' (export)'],
  ['切换为中文', 'Switch to Chinese'],
  ['英文界面', 'English interface'],
  ['未找到', 'not found']
];

function replacePhrases(text) {
  let next = text;
  for (const [from, to] of PHRASES) {
    if (next.includes(from)) next = next.split(from).join(to);
  }
  next = next.replace(/\((tools|import|export)\)、/g, '($1), ');
  return next === text ? null : next;
}

function plural(count, one, many) {
  return String(count) === '1' ? one : many;
}

function translateValue(value) {
  const text = value.trim();
  if (!text) return null;
  if (Object.prototype.hasOwnProperty.call(DICT, text)) return DICT[text];
  for (const [pattern, replacement] of PATTERNS) {
    const match = pattern.exec(text);
    if (!match) continue;
    return typeof replacement === 'function' ? replacement(match) : text.replace(pattern, replacement);
  }
  return replacePhrases(text);
}

const TIME_RE = /^(刚刚|昨天|\d+ (?:分钟|小时|天)前)$/;

function translateTextNode(node) {
  const current = node.nodeValue;
  if (!current || !/[\u4e00-\u9fa5]/.test(current)) return;
  const trimmed = current.trim();
  const isTime = TIME_RE.test(trimmed);
  if (!isTime && isSkipped(node)) return;
  const next = translateValue(trimmed);
  if (next === null) return;
  const updated = current.replace(trimmed, next);
  if (updated === current) return;
  if (!textOriginals.has(node)) textOriginals.set(node, current);
  node.nodeValue = updated;
}

function translateAttribute(element, name) {
  if (isSkipped(element)) return;
  const value = element.getAttribute(name);
  if (!value || !/[\u4e00-\u9fa5]/.test(value)) return;
  const next = translateValue(value.trim());
  if (next === null) return;
  const updated = value.replace(value.trim(), next);
  if (updated === value) return;
  let record = attrOriginals.get(element);
  if (!record) {
    record = {};
    attrOriginals.set(element, record);
  }
  if (!(name in record)) record[name] = value;
  element.setAttribute(name, updated);
}

function translateElementAttributes(root) {
  const elements = root.querySelectorAll ? [root, ...root.querySelectorAll('[title],[placeholder],[aria-label]')] : [root];
  for (const element of elements) {
    if (!element || element.nodeType !== 1) continue;
    for (const name of ['title', 'placeholder', 'aria-label']) {
      if (element.hasAttribute(name)) translateAttribute(element, name);
    }
  }
}

function walk(root) {
  if (!root) return;
  if (root.nodeType === 3) {
    translateTextNode(root);
    return;
  }
  if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;
  if (root.nodeType === 1 && isSkipped(root)) return;
  if (root.nodeType === 1) translateElementAttributes(root);
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const node of nodes) translateTextNode(node);
  if (root.querySelectorAll) {
    for (const element of root.querySelectorAll('[title],[placeholder],[aria-label]')) {
      for (const name of ['title', 'placeholder', 'aria-label']) {
        if (element.hasAttribute(name)) translateAttribute(element, name);
      }
    }
  }
}

function restore() {
  for (const [node, original] of textOriginals) {
    try {
      if (node.isConnected) node.nodeValue = original;
    } catch {
      // ignore
    }
  }
  textOriginals.clear();
  for (const [element, record] of attrOriginals) {
    try {
      if (!element.isConnected) continue;
      for (const [name, value] of Object.entries(record)) element.setAttribute(name, value);
    } catch {
      // ignore
    }
  }
  attrOriginals.clear();
}

function enable(persist = true) {
  if (enabled) return;
  enabled = true;
  if (persist) localStorage.setItem(STORAGE_KEY, 'en');
  translateElementAttributes(document.documentElement);
  walk(document.body);
  observer = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      if (mutation.type === 'characterData') translateTextNode(mutation.target);
      else if (mutation.type === 'attributes') translateAttribute(mutation.target, mutation.attributeName);
      else {
        for (const node of mutation.addedNodes) walk(node);
      }
    }
  });
  observer.observe(document.body, {
    subtree: true,
    childList: true,
    characterData: true,
    attributes: true,
    attributeFilter: ['title', 'placeholder', 'aria-label']
  });
}

function disable(persist = true) {
  if (!enabled) {
    if (persist) localStorage.setItem(STORAGE_KEY, 'zh');
    return;
  }
  enabled = false;
  if (observer) {
    observer.disconnect();
    observer = null;
  }
  restore();
  if (persist) localStorage.setItem(STORAGE_KEY, 'zh');
}

module.exports = {
  activate(plugin) {
    window.__moreadEn = { enable, disable, enabled: () => enabled };
    const pref = localStorage.getItem(STORAGE_KEY);
    if (pref === 'zh') return;
    /* A zip install expects English immediately; the bundled copy waits for an
       explicit choice so it never changes the language for existing users. */
    if (pref === 'en' || plugin?.metadata?.source === 'user') enable(true);
  },

  deactivate() {
    disable(false);
    delete window.__moreadEn;
  }
};
