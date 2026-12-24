---
name: team-share
description: 维护 team-share VitePress 知识库与 team-share-public 独立技术文章。用于添加文章、更新知识库、公开分享、导出单页、建站、维护站点和发布文章。多页站优先参考 420b 首页与整体架构页，历史注记默认折叠。
---

# Team Share Skill

> 用户首选 `hk1v11-longcode-420b-verification` 首页与整体架构页。结合 `blueprint-ui-style` 使用，具体组件见 `blueprint-ui-style/references/sitebuild.md`。Codex/ChatGPT 按改动自主检查，普通改站无须独立审查、全量审计或审查报告。

## Trigger

- "team-share", "添加文章", "更新知识库", "发布文章", "add article", "new article" → Workflow A（主知识库）
- "分享文章", "公开分享", "导出单页", "share article", "publish to public", "独立页面" → Workflow B（独立公开文章）

## Workflow A: Add/update article in main knowledge base

1. 从用户请求提取 title、slug、正文。
2. 写 `E:\project\team-share\docs\<slug>.md`。
3. 更新侧边栏 `E:\project\team-share\docs\.vitepress\config.js`。
4. `cd "E:\project\team-share"` → `git add -A -- <本次明确路径>` → `git commit -m "add/update article: <slug>"` → `git push origin main`。
5. 报告 URL：`https://ymzhuuuuufz0313l.github.io/team-share/<slug>.html`

## Workflow B: Publish a standalone public article

用户明确要把单篇文章公开分享、且不暴露主知识库时使用。每篇文章一个独立目录。

1. **提取元数据**：title、slug、正文、图片。只给了主题没给内容 → 先向用户要内容。
2. **前置检查**：GitHub 仓库 `https://github.com/ymzhuuuuufz0313l/team-share-public` 必须存在（不存在 → 让用户先建）；本地 `E:\project\team-share-public\`。
3. **选骨架**　多页技术站参考 `E:\project\team-share-public\hk1v11-longcode-420b-verification\` 的 `index.html`、`architecture.html`、`css/style.css`、`js/site.js`、`js/lightbox.js` 和 `vendor/marked.min.js`。`site-template/` 提供通用目录与动效引擎。短篇单页可沿用 `page.html` 和配套样式脚本。
4. **按主题组织**　首页使用琥珀短标识、暖白大标题、一句导语和相关示意。下方放关键指标、分组目录与图解。单行顶栏共用首页、主题下拉、搜索和动效开关。用 `groups` 与 `chapters` 维护全部章节、关键词和顺序，章数多时分组，确保每章都能从菜单和搜索进入。
5. **填内容**　替换示例数据、主题示意及其初始化、站名、搜索例词、链接与页脚。每章 `data-page` 对应文件名去掉扩展名。正文去掉 VitePress 页头，放进 `<script type="text/template" id="md">`。当前结论、限制、待办和必要解释留在正文，历史注记默认折叠。
6. **fx 特效引擎**：首页与章节页已自带 `fx.css` / `fx.js` 双 tag，**禁止删除、禁止改引擎文件**；`?v=` 取全仓库当前统一值。规范见仓库根级 `PAGE_FX.md`。
7. **根占位页**：`E:\project\team-share-public\index.html` 不存在则建一个简单占位页；并在根导航登记新文章入口。
8. **更新** `README.md`，加上文章 URL。
9. **发布前门禁（强制）**：`python E:\project\team-share-public\scripts\check_article.py <slug>`，**必须 exit 0 才能提交**。门禁失败 → 修页面，不许绕过。若本次涉及 fx 引擎（fx.css/fx.js）修改：加跑 `python E:\project\team-share-public\scripts\check_fx_clip.py` 亦必须 exit 0（clip:text 恒定着色门禁，fxFlowShine 始/终态残缺事故 2026-11-05 后新增，规则详见 team-share-public 根级 PAGE_FX.md §5.6）；引擎副本同步后须 md5 校验 9 处一致（PAGE_FX §0）。
10. **提交推送**：`cd "E:\project\team-share-public"` → `git add -A -- <本次明确路径>` → `git commit -m "Add shared article: <slug>"` → `git push origin main`。push 失败且原因是远程仓库不存在 → 让用户先建仓库。
11. **GitHub Pages**（未配置时指导用户）：仓库 Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)`。
12. **报告 URL**：`https://ymzhuuuuufz0313l.github.io/team-share-public/<slug>/`

## Important Rules

- 主知识库：`E:\project\team-share\`，URL `https://ymzhuuuuufz0313l.github.io/team-share/`
- 独立文章：`E:\project\team-share-public\<slug>\`，URL `https://ymzhuuuuufz0313l.github.io/team-share-public/<slug>/`
- slug 与章节文件名用 kebab-case 或拼音；每篇文章独立目录；独立文章内**不要**链接回主知识库。
- **视觉风格**　技术站点统一参考 420b 首页和 `architecture.html` 的“深色首屏 + 暖纸正文”。用细网格、柔和光晕与内容层次衔接墨蓝标题区和暖纸阅读区。单行导航和各页共用 `css/style.css`。明暗主题和动效设置见 `blueprint-ui-style/references/design-tokens.md`。局部修订保留原站其余外观。
- **标题编号（强制）**：h2 `## 1. xxx`，h3 `### 1.1 xxx`，h4 `#### 1.1.1`，跟随父级编号；TOC 取自标题文本，所以 TOC 里也要看得到编号。
- **标题级别一致（强制）**：语义同级的标题必须同一 heading 级别；每个 sheet 内编号独立从 1 开始。
- **多页标题**　章节分组和章号放在 h1 上方的小字行，h1 只写主题。页内 h2 从 1 开始。调整标题后同步检查页内目录、`#toc-N` 链接和正文交叉引用。
- **本页目录**　左栏仅显示本页 h2/h3，支持子节折叠和滚动高亮。跨页入口放顶部导航和页末。窄屏用独立的菜单和本页目录按钮，两个抽屉互斥。
- **图片 lightbox（强制）**：每个含图页面必须能 点击放大 / 滚轮缩放 / 拖拽 / Esc 与点遮罩关闭——由模板 `js/lightbox.js` 提供；缺了视为页面未完成，更新旧页面发现没有要顺手补上。
- **fx 双 tag（强制）**：每个页面必须带 `fx.css` / `fx.js` 双 tag（骨架已带）；缺失 = 特效层和动/静切换静默丢失，视为页面未完成。
- **缓存**　共享资源更新时同步修改引用的 `?v=`。沿用原站已有的缓存设置。

## 旧站组件速查表

以下类名适用于使用 `site-template/css/style.css` 的站点。首选的 420b 版按 `blueprint-ui-style/references/components.md` 组装。

| 组件 | 类名 | 用途 |
|---|---|---|
| 状态徽章 | `.badge` + `.badge-ok`（已解决）/ `.badge-warn`（待跟进）/ `.badge-bad` / `.badge-info` / `.badge-reco` | 状态标记，可放表格单元格内 |
| 侧别徽章 | `.badge` + `.badge-rtl` / `.badge-tx` / `.badge-dv` | 问题归属侧 |
| 统计条 | `.statbar > .stat > .num + .lbl` | 关键数字总览 |
| 步骤流程 | `.flow > .fbox` + `.farrow` | 几步的线性流程 |
| 时间线 | `.timeline > .titem > .tdate` | 事件进展 |
| 问题卡片 | `.pcard`（`.warn` 待跟进 / `.danger`）`> .prow > .k` | 现象 / 定位 / 解决分行 |
| 状态跟踪总账 | `.st-details > details > summary + .st-body`，日期 `.st-date` | 简单展示 + 复杂细节分离 |

- 旧页面里的旧类名 = 同义：`badge-fixed`→`badge-ok`、`badge-pending`→`badge-warn`、`pcard.pending`→`pcard.warn`。新页面用新名。
### 历史注记与追溯

- 参考 `hk1v11-lc-cpuwr-history/diagrams.html`。同一主题的旧规划、版本差异、已完成项和核对依据合并到一个 `<details>`，省略 `open`。用 `<summary>` 标明主题、版本或时段。局部记录紧随正文，整页变更记录放页末，最新在前。
- 保留现行结论、关键节点、必要口径和待办。导航标题和锚点置于框外。只有一句有用的补充就直接显示。使用 marked 渲染时，summary 后和闭合标签前留空行，确保表格与列表正常渲染。

## 配图决策（先判断要不要图，再决定怎么画）

- **不画**：文字、代码、表格能讲清的，不配图。宁缺毋滥，不为配图而配图。
- **简单图**（几步线性流程、简单进展、简单对比）：用速查表里的 flow / timeline / badge / statbar / pcard 组件，**不调用** `fireworks-tech-graph`。
- **流程图 / 调用关系 / 层次结构**：优先 **Graphviz** 自动布局（避免手写 SVG 坐标错位）——`winget install graphviz`；写 DOT（可用 cluster 分组，范例 `team-share-public/scripts/script_flow.dot`）；`dot -Tsvg in.dot -o out.svg`；引用 `./out.svg`。
- **架构图 / 数据流图 / 时序图 / UML**：调用 `fireworks-tech-graph` skill，按其「Workflow (Always Follow This Order)」章执行，产出 SVG（优先于 PNG）。站点内嵌图仍按本条用 fireworks 出 SVG；要可编辑 Visio（`.vsdx`）交付的流程图/时序图默认走 `visio-eng-diagram`。
- **寄存器 / 地址映射图**：地址级特殊属性（如一个地址同时含两个 `chip_sel` 的字段）用「左侧色条 + 浅色背景带」：每个特殊地址一种强调色；地址标签同色加粗；caption 说明色条含义。仅限地址级；字段级差异（如 `LC_REG_MAPPING` 回拼字段）用红框或星标。示例：
  ```xml
  <rect x="90" y="308" width="810" height="122" fill="#ef4444" opacity="0.08" rx="8"/>
  <rect x="90" y="308" width="6" height="122" fill="#ef4444" rx="3"/>
  <text x="170" y="328" text-anchor="end" font-size="14" font-weight="700" fill="#ef4444">0x02 (2)</text>
  ```
- **动画 SVG（2026-10-26 定稿）**：适合动画的图（有自上而下阅读顺序、有明确高亮点；寄存器大图、拍重组网格、多阶段流程 / 时序图）除静态 SVG 外**必须**再产出动画版。硬约束：
  1. 纯 CSS、无 script、零数据改动、终态 = 静态图；静态版是事实源并保留为 fallback，页面 `<img>` 指向动画版（`anim/<name>.svg`）。
  2. **必须有常驻循环特效**（图常在页面下半部，一次性入场等用户滚到时已播完）；入场效果一律一次性、不循环。
  3. **用文字光带，不用扫光带**：光只在文字字形内滑过（与首页标题同技法），亮峰白色，**禁红棕/琥珀色亮带、禁整块色带擦过面板**；**短箭头（可见长度 < 80px）不加走线 / 流点特效**，要表达流向改用方框接力点亮（2026-11-02 定稿，见根级 `PAGE_FX.md` §3）。
  4. 规格唯一来源：**`blueprint-ui-style`「动画/静态双版 SVG 站点架构」章（v4）**——效果种类、周期、速度、颜色、目录都以它为准（如禁止缩放类动画、目录用 `anim/`）；配方见站内 `images/anim/MOTION_KIT.md` 或旧版 `anim/MOTION_KIT.md` §4，通用技法见 `fireworks-tech-graph`「Animated SVG (for web-facing diagrams)」章。
- PIL 生成的表格图（teal 表头 / PowerPro 对比图类）：按 `pil-table-render` skill 执行。

## 按改动选择的自查项

1. 公开文章按仓库要求运行 `check_article.py <slug>`。若修改共享引擎，另核对引擎副本、引用和 `check_fx_clip.py`。
2. 配图可点击放大、缩放、拖动和退出，关闭后正文恢复原位。
3. 目录链接落到对应标题，收起子节时高亮父项。历史注记默认关闭，鼠标和键盘都能开合。
4. 导航标明当前页。每章可由分组和搜索到达。窄屏下菜单和本页目录互斥，页面无横向溢出。
5. 顶栏只有一个 `#motionToggle`，420b 骨架预留按钮并由 `fx.js` 绑定，旧版缺少按钮时由引擎补齐。检查 `?motion=static` 下的完整性。
6. **改图/换图三连**（2026-11-18 加）：`?v=` bump / 旧图快照进 `images/archive/<日期>/`（只追加）/ 按 `blueprint-ui-style` 的验证门及图版生命周期检查相关资源。
7. **搜索索引同源**　420b 风格站点直接读取章节数据。另有独立索引的站点，`search-index.json` 与 `.js` 由同一脚本产出 + `--check` 守漂移（规则本体见 `blueprint-ui-style` 验证门 7）。
8. **图内数字 == 正文数字**：同一量一种写法；Σ片==中心值、分母==中心（不变式本体见 `blueprint-ui-style/references/figure-pipeline.md`）。改数字时正文/表/图同一次提交一起改。
9. **站点体检（按风险）**：改已建站点的图或数字时，Codex/ChatGPT 自主做与改动相关的检查即可。只有用户明确要求全站审计或图体检时，才按 `blueprint-ui-style/references/site-audit.md` 的 A0–A9 逐项执行。
10. **网站图注**：图注默认只写标题、必要口径/来源和关键解释。正文已说明的内容、过程信息、低价值元数据和重复图例删掉。单位、时间/版本、范围、现役/提案、假设、异常和不解释就会误读的关系必须保留。

<!-- ymzhu 2026-12-24 20:08 -->
