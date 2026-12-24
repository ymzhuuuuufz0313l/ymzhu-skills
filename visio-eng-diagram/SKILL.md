---
name: visio-eng-diagram
description: 时序图、逻辑波形图、设计思路图和工程流程图的默认模板，支持门级电路加波形的面板图、逻辑时钟树、分频和门控支路、派生时钟、clock tree 与 uncertainty 约束覆盖图。输出原生可编辑 Visio（vsdx）和 Pillow 2x 同源 PNG，可配 xlsx 图文册。逻辑时钟树另有 JSON 自动排版和静动 SVG。系统架构、模块框图、数据通路、UML、网络拓扑等默认由 fireworks-tech-graph 处理。站点页面和发布由 blueprint-ui-style 处理。
---

# Visio 工程图交付模板（visio-eng-diagram）—— 时序图、流程图、逻辑时钟树与面板图

> **来源**：2026-12-18 NG Unlock 方案的时序图 / 设计思路图解（`E:\project\HK1V11\内部分享\20261218\09.NG解锁新方案_设计思路图解\`，同款 `08.NG解锁旧方案_设计思路图解\`）用户很满意。**2026-12-21 ymzhu 拍板**：以后时序图、流程图按这个新模板做，沉淀为独立 skill。**同日 ymzhu 看过 420b 验证架构图的 Visio 试作（`E:\project\HK1V11\内部分享\20261221\03.420b验证架构图_Visio新模板试作`，`arch_*.vsdx/png`、gen/reports）后修正口径**：试作架构图不如 fireworks，架构图仍默认用 `fireworks-tech-graph`；本模板收窄为只默认承接时序图与流程图。

## 逻辑时钟树（2026-12-24）

画主时钟、派生关系、分频支路、门控、复用或 uncertainty 覆盖时，优先看 [时钟树脚本与完整示例](references/clock-tree.md)。这是用户认可的 HV2M23 逻辑时钟树画法。时钟域架构图、CDC 拓扑和物理 CTS 布局仍按其各自用途选图。

- 在本目录运行 `python assets/skeletons/build_clock_tree.py --office` 即可出示例。换项目时传入 JSON 文件。仅需静态与动效 SVG 时省略 `--office`。
- 有时钟清单即可自动画 master 树。拿到 RTL 依据后，在 `bands` 中补充 FF、MUX、ICG、AND、分支和同名跨区端口。两种方式都不需要指定坐标。
- 青色 R、蓝色 G 表示主时钟、派生时钟的直接 setup 和 hold 已覆盖。琥珀色 ! 表示有缺项，灰色 ? 表示尚未核实。单独核对时序引脚模式、路径实际扣减和例外。
- 这条专用流程使用 `clock_tree.py` 和 `clock_tree_office.py`，可直接运行，不依赖下文的 ngstyle 或 drawing 骨架。建站、更新页面或发布仍按站点流程处理。

## 定位与路由（先看）

- **本 skill 提供时序图、流程图默认模板及逻辑时钟树专用模板**：一张图原生落在 Visio（`.vsdx`，每个标签/卡片/波形都是真实可编辑形状），同一套坐标同时用 Pillow 直出 2x PNG 预览；适合内部分享条目、评审、邮件配图、设计说明配图。**不默认承接架构类图**（见下）。
- **已验证（有用户认可的 08/09 样本）**：
  - **时序图（逻辑时序图）**：Panel A/B 分带、信号行、阶段底带、六边形帧片/总线片段、阶跃波形、条件沿红圈编号 + 脚注说明。样本：`09.../new_timing.vsdx/.png`，骨架 `assets/skeletons/build_timing.py`。
  - **设计思路图 / 工程流程图**：编号分区带（①②③…）、分类着色卡片、箭头、虚线"已删除 / 反事实"框、图例与脚注。样本：`09.../new_flow.vsdx/.png`，骨架 `assets/skeletons/build_flow.py`。
- **面板图（2026-12-22 新增，样例待 ymzhu 验收）**：一格 = 上半格门级小电路 + 下半格对应波形，等大面板按 3 列 × N 行排满一页；标题只写「项目 / 模式 / 主题」+ 一行条件，脚注 ≤4 行，信息画在图里（ymzhu 看过 Excel_Scripts「Pix Clock Out」页后的要求：「下面的废话少，信息都在图里面；标题的废话也少」）。样本：`内部分享/20261222/02.1V11时钟结构图解/clock_panels.vsdx/.png`（独立审查 PASS；ymzhu 看过初版后指出波形行贴合，v2 已修行距），工具包 `assets/panel_kit.py`，骨架 `assets/skeletons/build_panels.py`。
- **不默认承接架构类图（归 `fireworks-tech-graph`）**：架构图——系统架构图、模块结构图/模块框图、功能框图、数据通路/通道架构等——**默认不要用本模板画，一律走 `fireworks-tech-graph`**。本模板已有时序图、流程图及逻辑时钟树样本（08/09）；系统架构未验证，且 2026-12-21 的 Visio 试作（`03.420b验证架构图_Visio新模板试作`）被用户判定效果不如 fireworks，故架构类图不再作为本模板的默认方向。**例外**：用户**明确要求**用 Visio / 可编辑 `.vsdx` 形式交付某张架构图时，可试用本模板，但须在交付说明写明"试作 `03.420b验证架构图_Visio新模板试作` 显示效果不如 fireworks，用户 2026-12-21 裁定架构图默认 fireworks"，或建议改用 fireworks。
- **架构图默认 `fireworks-tech-graph`**（2026-12-21 ymzhu 裁定：架构图 fireworks 效果更好）：系统架构图、模块结构图/模块框图、功能框图、数据通路/通道架构等默认归它；状态机图、数据流图、UML、ER、网络拓扑、时间线、寄存器图/地址映射图等通用技术示意图，以及要 SVG / 网页内嵌 / 动画、或不要 Visio 的场景，也归它。
- **`blueprint-ui-style`**：管站点页面与站内动效双版图（SVG 静态 + 动画）。新图如果要上网站，按本 skill §上站规则。
- **`pil-table-render`**：表格图 / 条形图 / 环形图 / donut 仍归它。本模板的 PNG 预览由 Pillow 从同一 Visio 坐标按 **2x** 直出，是模板认可口径，**不适用 `G.S=4` /「像素=逻辑×4」**；`pil-table-render` 对本模板只作通用可读性底线（中文微软雅黑/英文 Arial、1:1 目检字形、禁 rsvg 直出重渲染），渲染倍率与同源方式按本 skill。
- **不适用**：架构类图（默认 fireworks）、表格图/组成图、站点内嵌/动画 SVG、照片/插画、把逻辑示意图冒充仿真波形。

## 模板库（自包含在 `assets/`）

| 文件 | 作用 | 要点 |
|---|---|---|
| `assets/clock_tree.py`、`assets/clock_tree_office.py` | 逻辑时钟树的自动布局和原生 Visio 导出 | [用法和预览](references/clock-tree.md) · [入口](assets/skeletons/build_clock_tree.py) · [JSON 示例](assets/skeletons/clock_tree.example.json) |
| `assets/ngstyle.py` | 配色、字体度量、标签、基础图元（`poly/box/lane/arrow/wire/disc/cross`）、卡片、pill、标题行、页脚、`begin/finish` 输出 | 卡片是**直角矩形**（`box()` 实现，不是圆角）；**不含波形原语**。按文本是否含 CJK 自动选微软雅黑 `msyh/msyhbd` 或 Arial；`fit_size`/`card` 自动缩字防溢出；导入时 monkey-patch `drawing.label`，**必须先 `import ngstyle` 再 `import drawing`**，之后 `D.label` 才带中文字体 |
| `assets/drawing.py` | 同一坐标写 Visio 原生页面 XML → `.vsdx`，同时 Pillow 2x 预览；底层 `group/rect/poly/label/wire/net/dot/inv/ff/mux/icg/header/save/begin/finish` 等原语 | `assets` 目录固定取 `Path(__file__).resolve().parents[1]/'assets'` → 任务里库放 `<条目>/gen/`，种子必须放 `<条目>/assets/visio_seed.vsdx`；`header()` 里硬编码了 `HK1V11 / `，非 HK1V11 项目要改；PNG 固定 2x（逻辑 W×H → 像素 2W×2H） |
| `assets/visio_seed.vsdx` | Visio 种子模板（页 XML、字体表、主题等从它复制） | 复制到任务条目 `assets/`，不要只留在 skill 目录 |
| `assets/skeletons/build_timing.py` | 时序图骨架（NG 新方案实例：Panel A/B、信号行、阶段底带、帧片、红圈条件沿、脚注、页脚） | 拷进任务 `gen/` 改名/重写内容；保留结构，替换全部 NG 事实。**波形原语 `step`/`pulse`/`busrow` 定义在本骨架**（`:55`/`:66`/`:73`），不在 ngstyle.py |
| `assets/skeletons/build_flow.py` | 设计思路/工程流程图骨架（编号分区带、分类着色直角卡片、箭头、虚线反事实框、脚注） | 同上；样本出处 09 `new_flow.*` |
| `assets/panel_kit.py` | 面板式工具包：页 / 面板网格、门级小符号（ICG / INV / BUF / DFF / AND / OR / MUX / 比较器卡）、波形行（刻度、阶跃、六边形总线、高亮带、断轴第二时间窗）、页脚、来源「静」标、`check_layout()` 几何自检（含连线穿符号、相邻行净空） | `import ngstyle` → `import drawing` → `import panel_kit`；行距 `ROW_PITCH=24`、振幅 `AMP=6.6`（峰峰 = 行距 × 0.55），保证相邻行净空 |
| `assets/skeletons/build_panels.py` | 面板图骨架（3×2 六个 DEMO 面板：门级+波形、纯波形、第二时间窗、比较器卡、页脚、静标、采样解码；每块带 REPLACE HERE 注释，输出名可传参） | 拷进任务 `gen/` 后改内容；**波形逐拍数据放条目内 JSON，脚本从文件读，不硬编码电平** |

**只读参考（留在工作区，不必拷进 skill）**：

- `E:\project\HK1V11\内部分享\20261218\09.NG解锁新方案_设计思路图解\gen\build_xlsx.py`（约 70KB）：3 sheet 图文册生成器（openpyxl + 内嵌 PNG + 表格式说明），需按新条目重写内容；同目录 `verify.py` 是该样本的自动自检（zip/XML/形状数/字体/PNG 尺寸/xlsx 内嵌图字节一致，177 项），换项目要重写 `EXPECT`/`PICS`/`PNG` 等期望表，不要直接跑。
- 样本产物：同目录 `new_timing.png`、`new_flow.png`、`new_timing.vsdx`、`new_flow.vsdx`、`新方案图解.xlsx`、`readme.md`；旧方案 08 的 `gen/kit.py`、`gen_timing.py`、`gen_flow.py` 为同源前身。该目录是时序图和流程图的参考。逻辑时钟树见本库内置示例。
- 出处：`E:\project\HK1V11\GITHUB\Excel_Scripts\src\drawing.py`（原生写 Visio 页面 XML 的手法和 `header/ff/mux/icg` 等原件），以及其上一级目录的指南 `E:\project\HK1V11\GITHUB\Excel_Scripts\Excel自动生成脚本编写指南.md`——**§5**（画可核对的时序图；在 Excel 内保留可编辑 Visio：原生与预览来自同一轮绘制）、**§6**（把验收写进脚本）。08 的 `drawing.py` 由它改造而来，09 在其上分出 `ngstyle.py` 风格层与 `build_*.py` 内容层。
- `assets/` 复制说明：源文件里 `drawing.py`、`build_timing.py`、`build_flow.py` 原为 CRLF，入库时统一转为 UTF-8 LF，可运行性不变（已 AST 校验 + `import ngstyle` 通过）；`ngstyle.py`、`build_timing.py`、`build_flow.py` 保留原尾签 `# ymzhu 2026-12-18 17:30`，`drawing.py` 原件无尾签，入库时补 `# ymzhu 2026-12-21 17:40`。出处条目日期 2026-12-18。

## 时序图、流程图与面板图的标准流程

1. **读事实源，先列清单**。要画的每个信号名/位宽、模块、连线、条件、删除项都要有出处；逐条记 `文件:行号`，并标注口径：现役 RTL / 提案副本 / 建议电路（未实现）/ 已删除旧逻辑（反事实）/ 黑盒假设（待确认）。清单不完整不动笔；**不凭印象补信号**。
2. **搭条目骨架**（生成器与产物同放内部分享条目，例如 `内部分享/<YYYYMMDD>/<NN.中文说明>/`，条目必带 `readme.md`）：
   ```bash
   SK="C:/Users/zhuyanming/.dsh/skills/visio-eng-diagram"
   ITEM="E:/project/HK1V11/内部分享/<YYYYMMDD>/<NN.条目名>"
   mkdir -p "$ITEM/gen" "$ITEM/assets"
   cp "$SK/assets/ngstyle.py" "$SK/assets/drawing.py" "$ITEM/gen/"
   cp "$SK/assets/skeletons/build_timing.py" "$ITEM/gen/"   # 或 build_flow.py
   cp "$SK/assets/panel_kit.py" "$ITEM/gen/"          # 画面板图时，与 ngstyle.py / drawing.py 同目录
   cp "$SK/assets/skeletons/build_panels.py" "$ITEM/gen/"   # 或 build_flow.py
   cp "$SK/assets/visio_seed.vsdx" "$ITEM/assets/"          # 必须在条目 assets/，不是 gen/assets/
   ```
   判据：`gen/` 有库 + 构建脚本，`assets/visio_seed.vsdx` 与 09 样本字节一致（sha256 `5f367b851e82510a…`）。
3. **读骨架再改写**。只读需要的段（`grep -n '^def \|^# ----\|^# ====' gen/build_*.py`），不要整篇吞。保留骨架里的构图原语与分带结构，替换所有内容：文件头 docstring（英文）、`W/H`、`S.begin(title, desc, W, H)` 标题与右侧元信息、`S.footer(...)` 左数据来源/右免责声明、信号行/底带/帧片/卡片/条件沿/脚注、输出名 `S.finish('<name>', ROOT)`。`<name>` 自定（如 `timing`、`flow`、`new_timing`），不要机械沿用 NG 的 `new_*`。脚本注释/docstring 一律英文，图中中文才用中文。传统骨架默认承接已验证的时序图（骨架 `assets/skeletons/build_timing.py`）与流程图（骨架 `assets/skeletons/build_flow.py`）两类；其它图型（含架构类，默认归 `fireworks-tech-graph`）若要 Visio 版，须用户明确要求且属试作，交付说明标"模板首次用于该图型（试作，待样例验证）"，不写成已验证。
4. **跑生成**（在条目根目录执行，骨架自带 `os.chdir(ROOT)`）：`python gen/build_timing.py`、`python gen/build_flow.py`、`python gen/build_panels.py`。判据：退出码 0，打印 `wrote <name>.vsdx (... shapes) and <name>.png`，条目根出现 `<name>.vsdx` 与 `<name>.png`；`work/` 自动生成预览中间件。需要图文册时，仿 `build_xlsx.py` 写 `gen/build_xlsx.py`：3 个 sheet（总览 / 流程与接线 / 时序），图用本轮 PNG 内嵌，正文表格式要点均回指事实 `文件:行号`；判据：`python gen/build_xlsx.py` 退出码 0 且生成 `图文册.xlsx`。
5. **自检 `verify.py`**。样本的 `verify.py` 是期望表驱动的（针对 NG 名字和文本），新条目复制后必须重写期望：VSDX zip 可读、页面 XML 可解析、形状数/页尺寸；字体表含 `Microsoft YaHei`/`Arial`；PNG 像素尺寸 = 逻辑尺寸 × 2；xlsx 可被 openpyxl 打开、内嵌图片字节 == 磁盘 PNG；关键标题/信号名/免责声明文本存在。判据：`python gen/verify.py` 输出 `RESULT: ALL PASS (N PASS, 0 FAIL)`、退出码 0。没有重写 verify 时不交付。 面板图 verify 还须含：`check_layout()` 0 问题；标为仿真采样的行逐拍回比对 trace 文件（T0 = 第一个采样）。
6. **`read_image` 目检（硬步骤）**。先看整图，再裁/看关键区放大（可读 `work/preview_<name>.png`、`work/*_zoom*.png` 或对成品裁块）：中文渲染无豆腐块/方框；标题条、Panel 标题、信号名、底带文字、脚注无重叠、无越界、无截断；箭头/红圈编号/脚注编号一一对应；xlsx 各 sheet 图文不压字。脚本打印的 `[warn out of bounds]` / `out of bounds` / `short run` 一律当作缺陷修掉。若环境能开 Visio，抽查一个形状能否选中/移动并保存副本（不能开就在交付说明写"未做 Visio GUI 编辑抽检，仅 XML/结构自检"）。
7. **落盘说明并清理**。条目内**必须写 `readme.md`**（可按需另加主文档；不能只写主文档不写 readme）：按 `project-control` 图表交付物要求**逐件说明源 / 预览 / 重跑命令**，并写来源与口径、图逐区/逐行解释、事实 `文件:行号`、现役 vs 提案/建议、verify 结论、目检结论、文件清单。删除 `gen/__pycache__/`；`work/` 可留作目检证据也可清，不列为交付物。交付物尾签：md `<!-- ymzhu YYYY-MM-DD HH:MM -->`、py `# ymzhu YYYY-MM-DD HH:MM`（真实时间，替换不累积）。

**完成判据（全部成立才算交付）**：`<name>.vsdx` + `<name>.png`（+ 约定的 xlsx）存在且由同一条目 `gen/` 可重跑复现；`verify.py` ALL PASS；`read_image` 目检通过；条目 `readme.md` 落盘且逐件说明源/预览/重跑命令；`__pycache__` 已清；尾签正确；新图型交付说明已标"试作/待样例验证"（若适用）；如用户明确要求独立审查，再按相应协议执行。Codex/ChatGPT 默认自行检查并在交付中说明关键结论。逐项清单见 `references/checklist.md`。

## 硬规则（违反任何一条 = 不交付）

- **不虚构**：信号名、位宽、线号、寄存器、条件、周期/先后关系只取自事实源；图上每条事实在说明或图脚注给出 `文件:行号`；没核实的一律标"待确认/假设"，不写成事实。
- **现役 vs 提案/建议必须区分标注**：图例/标题/页脚/脚注至少两处说明。样本约定：实线 + 深色 = 已实现/现役 RTL；琥珀或虚线 = 建议/提案电路；灰色 = 宏黑盒假设；红叉 + 虚线 = 已删除旧逻辑（反事实对照，仅作对照，标"已删除/已废除"）。建议的 reset owner、2FF 同步器、hold 展宽等必须写"建议示意，非已实现 RTL / 未实现"。
- **逻辑示意，不是仿真**：时序图页脚必须出现 `logical timing, not simulation`（可加 `no RTL simulation was run`）；事件压缩轴/非等周期在 Panel 标题写明"逻辑示意，横轴按事件压缩，不是等周期采样"；不得把示意画成实测波形或编造周期数/频点数值。流程图页脚同理 `logical flow, not simulation`。
- **标题条 + 日期/元信息 + Panel 分带 + 页脚**：每条图顶部有标题条（左标题、右元信息含日期与限定语，如 proposal / 建议 / logical timing）；时序图 Panel A/B 各自带标题与分带，流程图用编号分区带（①②③④）；页脚左 = 数据来源（文件:行号/条目），右 = 免责声明 + 内容日期。
- **字体与 2x 同源超采样（不适用 `G.S=4`）**：中文用微软雅黑（`msyh.ttc/msyhbd.ttc`，Visio 字体名 `Microsoft YaHei`），ASCII 文本用 Arial（`arial.ttf/arialbd.ttf`）；PNG 由 Pillow 从同一 Visio 坐标按 **2x** 直出（逻辑 2040×1400 → PNG 4080×2800），不把预览放大后再用，不用 rsvg/cairosvg 重渲染，不手改 PNG/SVG/VSDX。这是本模板的认可口径，**不套用 `pil-table-render` 的 `G.S=4` /「像素=逻辑×4」**（`G.S` 只约束 `_gen_be_review_images` 表格/条形/环形渲染器）；`pil-table-render` 对本模板只作通用可读性底线（字体、1:1 目检、禁 rsvg 重渲染）。改图 = 改 `gen/build_*.py` 重跑。长文本用 `S.card` 的自动缩字或 `S.fit_size` 量宽，不硬塞。
- **同一条目 `gen/` + 产物同放、可复现**：生成器、库、seed、vsdx、png、xlsx、说明 md 都在同一条目下；`python gen/build_*.py` 在干净副本上幂等重建（日期用内容日写死进标题/页脚，不用运行时刻进图）。交付前清理 `__pycache__`（不入库、不拷贝）。
- **编码与签名**：md 中文；py 注释/docstring 英文；所有文本 UTF-8 无 BOM、LF；尾签按类型（md `<!-- ymzhu YYYY-MM-DD HH:MM -->`、py `# ymzhu YYYY-MM-DD HH:MM`），同一文件只留最新一行在末尾；复用库自带的原尾签保持不动。
- **面板图的信息密度（ymzhu 2026-12-22）**：面板标题只写「项目 / 模式 / 主题」+ 右侧一行条件 + 至多一行来源说明；脚注每面板 ≤4 行，只留带 `文件:行号` 的必要事实；不设「读法 / 图例」说明框，不写解释句——能画的画进图里（电路、波形、高亮拍、行内标注）。相邻波形行必须留净空（2026-12-22 初版 `SD_CLK` 与 `SD_CLK_INV` 贴合，被用户指出）。
- **波形来源必须可辨**：仿真采样来的行与 RTL 静态推导的行在图上一眼分开（静态行名后加灰字「静」）；页脚写明 trace 出处与「本图未重跑仿真」；T0 对齐 trace 的第一个采样，复位段（i<0）不画成 T0–T2（2026-12-22 首版整体偏 3 拍，独立审查抓出）。
- **Codex/ChatGPT 自主检查**：按本 skill 产出的图由执行者自行检查图↔事实源、现役/建议标注、文字越界重叠、可复现与自检证据。独立审查、审查者分离和 `verdict=PASS` 不作为默认交付门，只有用户明确要求或外部流程明确要求时才启用。

## 上站规则（仅当用户明确批准上网站才触发）

**作图阶段不碰站点**：用户只说"作图 / 改图 / 换个数据 / 出个预览" → 只出内部分享条目，**不写站点任何文件、不归档、不碰 `?v=` 与索引**。只有用户明确批准"上站 / 更新网站"才进入上站流程。

**新模板产出的图获批准上网站时**（例如 `team-share-public/hk1v11-lc-cpuwr-history` 或其他站点）：站点可能处于**旧布局**、**v4 三目录布局**或**迁移中**；`images/svg/`、`images/anim/`、`images/png/` 等目录是否存在，一律**以现场 `ls`/审计为准**；**新图入站位置由站点线决定**。必须按 `blueprint-ui-style` §图版生命周期与归档标准 + 该站自身 `images/` 约定执行；**由站点线（独立 subagent，按站点审计方案）实施**，作图线不把 vsdx/png/xlsx 随手拷进站点。

- **先核对该站现行布局（现场 `ls` / 审计为准，不要背示例）**：站点可能仍是旧布局（例如静态 SVG 在 `images/` 顶层、动画在 `images/anim/`，另有 `images/archive/`、`images/tools/`、`images/data/`、`_siteio.py`），也可能已是 v4 三目录布局（`images/svg/`、`images/anim/`、`images/png/` 为当前生效版全集），或正处于两者之间的迁移中；`images/svg/`、`images/anim/`、`images/png/` 等目录是否存在、`images/png/` 是否已有落图，**一律以现场 `ls`/审计为准**，本 skill 不硬编码任何站点的当前状态。blueprint 规则 10 两布局皆认：**不要给站点新建未经确认的目录，不要误以为必须凑三目录，也不得擅自迁移旧布局**。Visio 图能否以 PNG-only 主图入站、放哪个目录（含是否使用或新增 `images/png/`），由站点线按现场布局 + `blueprint-ui-style` 规则 1/3/10 + 审计结论拍板，本 skill 不预设落位。
- **当前版**放站点线指定的站内当前目录（以现场布局为准；不预设 `images/png/<name>.png` 之类落位）。v4 新站 `images/` 顶层不放任何图；旧布局站保持既有顶层结构，不因本图改造布局（是否迁移由站点线另行决定）。
- **被替换的旧版整套快照**进该站 `images/archive/<旧版内容日YYYYMMDD>/`：日期用**被替换旧版自己的内容日**，不是归档动作日；同名快照加指纹后缀，不覆盖；**任何图永不删除**，归档只增不改不删；孤儿件进 `archive/<清理日>/orphan/`。
- **生成器与输入归站内 `tools/`、`data/`**（站点既有目录以现场为准，如 `images/tools/`、`images/data/`；v4 按站点约定），源→生成器→图→页面单向；生成器内嵌指纹、默认幂等。
- **单一写入出口 + DRIFT**：站点所有落盘统一走 `_siteio.py` 式工具（blueprint 规则 7，模板见 `blueprint-ui-style/references/figure-pipeline.md` §3）；生成器检测到漂移（DRIFT 态）**拒写**，仅显式 `--allow-drift` 越权覆盖并留痕（blueprint 规则 8）。
- **换版同步**：bump 引用处 `?v=` 版本参数，同步更新索引与搜索（如 `generate_search_index`）。
- **跑站点校验门**：以该站实际门为准（如 `check_article`、`check_anim_pairs`、`check_fx_clip`、站点自检脚本），exit 0 才可提交。
- **站点检查**：站点改动由 Codex/ChatGPT 自主检查与本次改动相关的资源、链接、缓存串、数据和页面渲染。只有用户明确要求独立审查或全站审计时，才按 `blueprint-ui-style/references/site-audit.md`（A0–A9）和 `blueprint-ui-style` 相关验证门执行；上站顺序（两个停点）见 `blueprint-ui-style/references/figure-pipeline.md` §6.2。
- 冲突口径：归档/站点流程细节以 `blueprint-ui-style` 及站点约定为准；Visio 模板如何出图、如何自检以本 skill 为准；PNG 通用可读性底线参考 `pil-table-render`，但倍率按本 skill 的 2x 同源直出，不适用 `G.S=4`。

<!-- ymzhu 2026-12-24 19:18 -->
