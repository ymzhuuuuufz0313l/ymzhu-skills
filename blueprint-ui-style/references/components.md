# 站点组件模板

> 2026-12-24 首选参考为 `E:\project\team-share-public\hk1v11-longcode-420b-verification\`。先看 `index.html`、`architecture.html` 与同站的 `css/style.css`、`js/site.js`、`js/lightbox.js`。标题和页面尺寸见 `design-tokens.md`。

### Token 增补（在原配色表之上）

- `--muted` 浅色改 `#5b6675`（对比度 5.2:1 过 AA）；`--warn` 从 accent 拆出：浅 `#8a5305` / 深 `#eab308`（警告≠强调，避免琥珀泛滥）。
- 动效时序三档：`--t-fast: .12s / --t-med: .18s / --t-slow: .28s`，全站 transition 统一引用。
- `body { font-variant-numeric: tabular-nums }` 全局表格数字对齐；`.article > p { max-width: 46em }`（CJK ≈46 字/行）。

### 首页标题与内容

- `.hero-inner` 左栏依次放小字版本行、短标识与中文标题、一句导语、主次阅读入口。右栏用与主题直接相关的简明示意图，宽度比 1.17∶1。没有可靠示意时省略右栏并调整布局。
- 有可核实的关键指标时，让一条 `.metrics` 横跨墨蓝首屏与暖纸正文的交界，点击直达证据。420b 桌面版上移 52px，窄屏上移 40px。没有指标时，用留白和分组标题直接引入目录。
- `.home-grid` 左边用 `.chapter-group` 分组列出编号、标题和短说明。右边用 `.gallery` 切换图解，`.updates` 只保留重要进展。窄屏优先让读者看到目录。

### 顶部导航与章节

- `.navbar` 单行吸顶。左侧是图标和站名，中间是首页与主题下拉组，右侧是搜索（`/`）和动效开关。标明当前分组和章节，保留鼠标悬停、点击固定、方向键、Esc 和点外关闭。导航不放 GitHub 标志。
- 目录、下拉菜单、关键词搜索、上下章共用 `js/site.js` 的 `groups` 与 `chapters` 数据。换站时同步替换搜索示例、链接、页脚、站名及无障碍标签。章节多时继续分组，确保每章都能找到。
- `.reading` 桌面左侧 244px 吸顶本页目录，右侧正文。目录显示 h2/h3、支持折叠子节和滚动高亮。标题上方小字显示主题与章号，h1 只写主题，先给一句结论，再展开图表、必要口径与证据。页尾放上下章。
- 桌面目录和文章共用页面底色，靠留白、字号与细分隔线划分层次。避免给两栏各套一整块带阴影的白卡。图表、折叠框和窄屏抽屉可用 `--surface`，目录当前项用 `--accent-soft`。
- ≤1040px 时本页目录收到浮动按钮，≤850px 顶部导航改为菜单、首页首屏单列，≤680px 目录和图解上下排列。两个抽屉互斥。表格、代码块内部可横滚，整页保持不横滚。

### 历史注记

参考 `hk1v11-lc-cpuwr-history/diagrams.html` 的“1111v1 字段核对与历史注记”。同一主题只用一个折叠框，默认收起。标题说明点开能看到什么，正文保留当前判断和必要例外。例子取自 420b 的执行阶段页。

```html
<p>0924 直接扩展到 190 个用例，1022 再补 2 个。原七阶段计划未采用。</p>
<details>
  <summary>07-13 的七阶段规划</summary>
  <p>原计划按 P1 至 P7 推进，覆盖基础发送、帧结构、解码、异常场景、多通道、分辨率和隔离回归。</p>
</details>
```

使用原生展开标记和键盘交互，沿用纸色、细边框和可见焦点。导航标题和锚点留在框外。若正文由 marked 渲染，summary 后和闭合标签前各留一空行，确认表格与列表能正常展开。排障时间线本身是主题时保留关键里程碑，只收起追溯资料。

### 表格与代码

- 沿用 `js/site.js` 的 `formatTable()`。宽表在可聚焦的 `.table-wrap` 内滚动，超过 40 行的表格用 `.table-tall` 保持表头可见。至少 80% 单元格为数值时用 `.numeric` 右对齐。
- 代码块由 `formatCode()` 添加语言标签和复制按钮。日志和纯文本采用 `.code-block.log`。保存真实换行，复制失败时显示提示。

### 图片（lightbox 查看器 + 纸色图表，双加分项）

- **lightbox v2**：点击全屏 → **滚轮以光标为锚缩放**（0.5–12×，`offsetLeft/Top` 是布局值不受 transform 影响）+ **拖动平移** + **双指捏合**（增量中点锚定，复用同一 `zoomAt(cx,cy,f)`）+ 双击/`0` 复位 + ←/→ 换图 + ESC/×/点空白关（**点图片本体不关**——点击即关是反模式）。`show()/hide()` 必须清指针状态（防幽灵捏合）。正文图使用可聚焦的放大按钮，保留键盘操作与替代文字。
- **v4.3 清晰缩放（铁律，2026-10-29）**：lightbox 放大 SVG **禁止 `transform: scale()`**，必须改真实布局尺寸——`width/height = 基准×s`（缩放期间解除 `max-width/height` 钳制，`s===1` 时清空），transform 只写 `translate`。依据：Chromium 按「布局尺寸×DPR」重栅格化 `<img>` 里的 SVG，布局尺寸放大在高 DPR 屏（Windows 125%/150%）必走矢量重栅格；transform 缩放在高 DPR 有"先按布局尺寸光栅化再拉伸位图纹理"路径 → 发糊（DPR=1 实测两法逐像素等价，均为矢量级清晰；但用户屏普遍 DPR>1）。实现模板（三处硬性细节）：① 基准尺寸懒捕获 `baseW = clientWidth || naturalWidth`；② **baseW 为 0（图未加载完）不得设 width/height**（否则 0px 图片消失）；③ `reset()/换图` 必须清零 `baseW/baseH`（否则沿用上一张图的基准）。首选实现见 `hk1v11-longcode-420b-verification/js/lightbox.js`。
- **动画 SVG（双版架构）**：站点配图一律走「动画/静态双版 SVG 站点架构（v4）」章——静态版为事实源，`<img>` 指向 `anim/` 动画版，切换零重载（2026-10-28 定稿）。
- **图表配色 = 站点色板**（消灭白底 matplotlib 孤岛）：
```python
PAPER='#f4f1ea'; INK='#1c2534'; MUTED='#5b6675'; C_A='#0e7490'; C_B='#b45309'
plt.rcParams.update({'text.color':INK,'figure.facecolor':PAPER,'axes.facecolor':PAPER,
  'savefig.facecolor':PAPER,'xtick.color':MUTED,'axes.edgecolor':'#c9bfa8'})
# savefig(..., facecolor=PAPER)；楔形边 SURFACE #fffdf7；网格 #ddd6c8
```
- PIL 表格图：fork 共享渲染函数仅换色板（墨头条+纸底+语义行底：焦点行 `#e8edfb` 淡蓝、次焦点 `#f7e8d4` 柔琥珀、关键列 `#065f70` 深绿加粗），**数据行逐行照抄禁改**，超采样 `S=4` 防缩放糊（字体=size×S，等效字号=字带px×显示宽/图宽）。
- 暗色主题：纸底 PNG 加 surface 框线过渡（`.lb-thumb` 暗色 padding+border+圆角）。

### 既有卡片式站点维护（新站优先用分组目录）

- `chapter-card` 基类 + `.card-span`（通栏）/`.card-hero`（大数卡，`.title` 32px）/`.card-center`/`.card-mini`（`.title` 20px）；**非链接卡 `:not(a):hover` 不升起**（升起误导点击）。
- **badge 方向语义**：纯百分比 delta 加箭头（改善 `▼ −97.6%` badge-ok），**比值（×1.35）不加箭头**；带文字标签（"hold −96.8%"）不加。
- tag 语义变体：`.tag-warn/.tag-bad/.tag-info/.tag-muted`（中性标签不占用琥珀强调色）。
- 学习路径/入口页：8 步 `card-mini` 网格（STEP N + 标题 + 一句话），锚点跳详情。

<!-- ymzhu 2026-12-24 20:07 -->
