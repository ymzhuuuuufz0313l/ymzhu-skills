---
name: visio-eng-diagram
description: 工程交付图默认模板（2026-12-21 ymzhu 拍板）——时序图（逻辑时序图）、模块结构图/模块框图、复位域图、工程流程图/设计思路图，产出 Visio 原生可编辑 .vsdx + Pillow 2x 同源 PNG 预览，可配 xlsx 图文册。触发词：时序图、逻辑时序图、波形图、模块结构图、模块框图、复位域图、时钟域图、工程流程图、设计思路图解、Visio、vsdx、可编辑工程图、xlsx 图文册、PNG 预览。系统架构图、要 SVG/网页内嵌/动画的图用备选 `fireworks-tech-graph`；站点内嵌/动效 SVG 与页面仍归 `blueprint-ui-style`。
---

# Visio 工程交付图（visio-eng-diagram）—— 默认模板

> **来源**：2026-12-18 NG Unlock 方案的时序图 / 设计思路图解（`E:\project\HK1V11\内部分享\20261218\09.NG解锁新方案_设计思路图解\`，同款 `08.NG解锁旧方案_设计思路图解\`）用户很满意。**2026-12-21 ymzhu 拍板**：以后画时序图、模块结构图都按这个新模板做，沉淀为独立 skill；`fireworks-tech-graph` 降为**备选**。

## 定位与路由（先看）

- **本 skill = 工程交付图的默认模板**：一张图原生落在 Visio（`.vsdx`，每个标签/卡片/波形都是真实可编辑形状），同一套坐标同时用 Pillow 直出 2x PNG 预览；适合内部分享条目、评审、邮件配图、设计说明配图。
- **能做且已验证**：
  - **时序图**（逻辑时序图）：Panel A/B 分带、信号行、阶段底带、六边形帧片/总线片段、阶跃波形、条件沿红圈编号 + 脚注说明。
  - **模块结构图 / 模块框图 / 复位域图 / 工程流程图 / 设计思路图**：编号分区带（①②③…）、分类着色圆角卡、箭头、虚线"已删除 / 反事实"框、图例与脚注。
- **尚未验证**：**系统架构图**。新模板还没做过系统架构图，**不要宣称它覆盖系统架构图**——系统架构图仍优先用备选 `fireworks-tech-graph`；若确要用本模板试验，交付说明里明确写"试验/未验证"。
- **备选 `fireworks-tech-graph`**：系统架构图、要 SVG / 网页内嵌 / 动画、或不要 Visio 的场景优先。
- **`blueprint-ui-style`**：管站点页面与站内动效双版图（SVG 静态 + 动画）。新图如果要上网站，按本 skill §上站规则。
- **`pil-table-render`**：表格图 / 条形图 / 环形图 / donut 仍归它；本模板的 PNG 预览（Pillow 2x 直出）按本 skill，通用 PNG 底线（超采样、字体、可读性）仍适用。
- **不适用**：表格图/组成图、站点内嵌/动画 SVG、照片/插画、把逻辑示意图冒充仿真波形。

## 模板库（自包含在 `assets/`）

| 文件 | 作用 | 要点 |
|---|---|---|
| `assets/ngstyle.py` | 配色、字体、标题条、圆角卡、pill、分区带、页脚、波形/箭头/虚线原语 | 按文本是否含 CJK 自动选微软雅黑 `msyh/msyhbd` 或 Arial；`fit_size`/`card` 自动缩字防溢出；导入时 monkey-patch `drawing.label`，**必须先 `import ngstyle` 再 `import drawing`**，之后 `D.label` 才带中文字体 |
| `assets/drawing.py` | 同一坐标写 Visio 原生页面 XML → `.vsdx`，同时 Pillow 2x 预览；底层 `group/rect/poly/label/wire/net/dot/inv/ff/mux/icg/header/save/begin/finish` 等原语 | `assets` 目录固定取 `Path(__file__).resolve().parents[1]/'assets'` → 任务里库放 `<条目>/gen/`，种子必须放 `<条目>/assets/visio_seed.vsdx`；`header()` 里硬编码了 `HK1V11 / `，非 HK1V11 项目要改；PNG 固定 2x（逻辑 W×H → 像素 2W×2H） |
| `assets/visio_seed.vsdx` | Visio 种子模板（页 XML、字体表、主题等从它复制） | 复制到任务条目 `assets/`，不要只留在 skill 目录 |
| `assets/skeletons/build_timing.py` | 时序图骨架（NG 新方案实例：Panel A/B、信号行、阶段底带、帧片、红圈条件沿、脚注、页脚） | 拷进任务 `gen/` 改名/重写内容；保留结构，替换全部 NG 事实 |
| `assets/skeletons/build_flow.py` | 流程图/设计思路骨架（编号分区带、分类着色圆角卡、箭头、虚线反事实框、脚注） | 同上 |

**只读参考（留在工作区，不必拷进 skill）**：

- `E:\project\HK1V11\内部分享\20261218\09.NG解锁新方案_设计思路图解\gen\build_xlsx.py`（约 70KB）：3 sheet 图文册生成器（openpyxl + 内嵌 PNG + 表格式说明），需按新条目重写内容；同目录 `verify.py` 是该样本的自动自检（zip/XML/形状数/字体/PNG 尺寸/xlsx 内嵌图字节一致，177 项），换项目要重写 `EXPECT`/`PICS`/`PNG` 等期望表，不要直接跑。
- 样本产物：同目录 `new_timing.png`、`new_flow.png`、`new_timing.vsdx`、`new_flow.vsdx`、`新方案图解.xlsx`、`readme.md`；旧方案 08 的 `gen/kit.py`、`gen_timing.py`、`gen_flow.py` 为同源前身。
- 出处：`E:\project\HK1V11\GITHUB\Excel_Scripts\src\drawing.py`（原生写 Visio 页面 XML 的手法和 `header/ff/mux/icg` 等原件）及同目录 `Excel自动生成脚本编写指南.md` §5（时序图要可核对；Visio 原生与预览来自同一轮绘制；把验收写进脚本）。08 的 `drawing.py` 由它改造而来，09 在其上分出 `ngstyle.py` 风格层与 `build_*.py` 内容层。
- `assets/` 复制说明：源文件里 `drawing.py`、`build_timing.py`、`build_flow.py` 原为 CRLF，入库时统一转为 UTF-8 LF，可运行性不变（已 AST 校验 + `import ngstyle` 通过）；`ngstyle.py`、`build_timing.py`、`build_flow.py` 保留原尾签 `# ymzhu 2026-12-18 17:30`，`drawing.py` 原件无尾签，入库时补 `# ymzhu 2026-12-21 17:40`。出处条目日期 2026-12-18。

## 标准流程（按顺序，每步有完成判据）

1. **读事实源，先列清单**。要画的每个信号名/位宽、模块、连线、条件、删除项都要有出处；逐条记 `文件:行号`，并标注口径：现役 RTL / 提案副本 / 建议电路（未实现）/ 已删除旧逻辑（反事实）/ 黑盒假设（待确认）。清单不完整不动笔；**不凭印象补信号**。
2. **搭条目骨架**（生成器与产物同放内部分享条目，例如 `内部分享/<YYYYMMDD>/<NN.中文说明>/`）：
   ```bash
   SK="C:/Users/zhuyanming/.dsh/skills/visio-eng-diagram"
   ITEM="E:/project/HK1V11/内部分享/<YYYYMMDD>/<NN.条目名>"
   mkdir -p "$ITEM/gen" "$ITEM/assets"
   cp "$SK/assets/ngstyle.py" "$SK/assets/drawing.py" "$ITEM/gen/"
   cp "$SK/assets/skeletons/build_timing.py" "$ITEM/gen/"   # 或 build_flow.py
   cp "$SK/assets/visio_seed.vsdx" "$ITEM/assets/"          # 必须在条目 assets/，不是 gen/assets/
   ```
   判据：`gen/` 有库 + 构建脚本，`assets/visio_seed.vsdx` 与 09 样本字节一致（sha256 `5f367b851e82510a…`）。
3. **读骨架再改写**。只读需要的段（`grep -n '^def \|^# ----\|^# ====' gen/build_*.py`），不要整篇吞。保留骨架里的构图原语与分带结构，替换所有内容：文件头 docstring（英文）、`W/H`、`S.begin(title, desc, W, H)` 标题与右侧元信息、`S.footer(...)` 左数据来源/右免责声明、信号行/底带/帧片/卡片/条件沿/脚注、输出名 `S.finish('<name>', ROOT)`。`<name>` 自定（如 `timing`、`flow`、`new_timing`），不要机械沿用 NG 的 `new_*`。脚本注释/docstring 一律英文，图中中文才用中文。
4. **跑生成**（在条目根目录执行，骨架自带 `os.chdir(ROOT)`）：`python gen/build_timing.py`、`python gen/build_flow.py`。判据：退出码 0，打印 `wrote <name>.vsdx (... shapes) and <name>.png`，条目根出现 `<name>.vsdx` 与 `<name>.png`；`work/` 自动生成预览中间件。需要图文册时，仿 `build_xlsx.py` 写 `gen/build_xlsx.py`：3 个 sheet（总览 / 流程与接线 / 时序），图用本轮 PNG 内嵌，正文表格式要点均回指事实 `文件:行号`；判据：`python gen/build_xlsx.py` 退出码 0 且生成 `图文册.xlsx`。
5. **自检 `verify.py`**。样本的 `verify.py` 是期望表驱动的（针对 NG 名字和文本），新条目复制后必须重写期望：VSZX zip 可读、页面 XML 可解析、形状数/页尺寸；字体表含 `Microsoft YaHei`/`Arial`；PNG 像素尺寸 = 逻辑尺寸 × 2；xlsx 可被 openpyxl 打开、内嵌图片字节 == 磁盘 PNG；关键标题/信号名/免责声明文本存在。判据：`python gen/verify.py` 输出 `RESULT: ALL PASS (N PASS, 0 FAIL)`、退出码 0。没有重写 verify 时不交付。
6. **`read_image` 目检（硬步骤）**。先看整图，再裁/看关键区放大（可读 `work/preview_<name>.png`、`work/*_zoom*.png` 或对成品裁块）：中文渲染无豆腐块/方框；标题条、Panel 标题、信号名、底带文字、脚注无重叠、无越界、无截断；箭头/红圈编号/脚注编号一一对应；xlsx 各 sheet 图文不压字。脚本打印的 `[warn out of bounds]` / `out of bounds` / `short run` 一律当作缺陷修掉。若环境能开 Visio，抽查一个形状能否选中/移动并保存副本（不能开就在交付说明写"未做 Visio GUI 编辑抽检，仅 XML/结构自检"）。
7. **落盘说明并清理**。条目内写中文说明 md（主文档或 readme）：来源与口径、图逐区/逐行解释、事实 `文件:行号`、现役 vs 提案/建议、重跑命令、verify 结论、目检结论、文件清单。删除 `gen/__pycache__/`；`work/` 可留作目检证据也可清，不列为交付物。交付物尾签：md `<!-- ymzhu YYYY-MM-DD HH:MM -->`、py `# ymzhu YYYY-MM-DD HH:MM`（真实时间，替换不累积）。

**完成判据（全部成立才算交付）**：`<name>.vsdx` + `<name>.png`（+ 约定的 xlsx）存在且由同一条目 `gen/` 可重跑复现；`verify.py` ALL PASS；`read_image` 目检通过；说明 md 落盘；`__pycache__` 已清；尾签正确；需要审查时独立审查 verdict=PASS。逐项清单见 `references/checklist.md`。

## 硬规则（违反任何一条 = 不交付）

- **不虚构**：信号名、位宽、线号、寄存器、条件、周期/先后关系只取自事实源；图上每条事实在说明或图脚注给出 `文件:行号`；没核实的一律标"待确认/假设"，不写成事实。
- **现役 vs 提案/建议必须区分标注**：图例/标题/页脚/脚注至少两处说明。样本约定：实线 + 深色 = 已实现/现役 RTL；琥珀或虚线 = 建议/提案电路；灰色 = 宏黑盒假设；红叉 + 虚线 = 已删除旧逻辑（反事实对照，仅作对照，标"已删除/已废除"）。建议的 reset owner、2FF 同步器、hold 展宽等必须写"建议示意，非已实现 RTL / 未实现"。
- **逻辑示意，不是仿真**：时序图页脚必须出现 `logical timing, not simulation`（可加 `no RTL simulation was run`）；事件压缩轴/非等周期在 Panel 标题写明"逻辑示意，横轴按事件压缩，不是等周期采样"；不得把示意画成实测波形或编造周期数/频点数值。流程图页脚同理 `logical flow, not simulation`。
- **标题条 + 日期/元信息 + Panel 分带 + 页脚**：每条图顶部有标题条（左标题、右元信息含日期与限定语，如 proposal / 建议 / logical timing）；时序图 Panel A/B 各自带标题与分带，流程图用编号分区带（①②③④）；页脚左 = 数据来源（文件:行号/条目），右 = 免责声明 + 内容日期。
- **字体与超采样**：中文用微软雅黑（`msyh.ttc/msyhbd.ttc`，Visio 字体名 `Microsoft YaHei`），ASCII 文本用 Arial（`arial.ttf/arialbd.ttf`）；PNG 由 Pillow 从同一坐标按 **2x** 直出（逻辑 2040×1400 → PNG 4080×2800），不把预览放大后再用，不用 rsvg/cairosvg 重渲染，不手改 PNG/SVG/VSDX。改图 = 改 `gen/build_*.py` 重跑。长文本用 `S.card` 的自动缩字或 `S.fit_size` 量宽，不硬塞。
- **同一条目 `gen/` + 产物同放、可复现**：生成器、库、seed、vsdx、png、xlsx、说明 md 都在同一条目下；`python gen/build_*.py` 在干净副本上幂等重建（日期用内容日写死进标题/页脚，不用运行时刻进图）。交付前清理 `__pycache__`（不入库、不拷贝）。
- **编码与签名**：md 中文；py 注释/docstring 英文；所有文本 UTF-8 无 BOM、LF；尾签按类型（md `<!-- ymzhu YYYY-MM-DD HH:MM -->`、py `# ymzhu YYYY-MM-DD HH:MM`），同一文件只留最新一行在末尾；复用库自带的原尾签保持不动。
- **独立审查**：按本 skill 产出的图交付前须独立审查（审查者 ≠ 制作者，verdict=PASS 才算完成）；审查核图↔事实源、现役/建议标注、文字越界重叠、可复现与自检证据。

## 上站规则（仅当用户明确批准上网站才触发）

**作图阶段不碰站点**：用户只说"作图 / 改图 / 换个数据 / 出个预览" → 只出内部分享条目，**不写站点任何文件、不归档、不碰 `?v=` 与索引**。只有用户明确批准"上站 / 更新网站"才进入上站流程。

**新模板产出的图获批准上网站时**（如 `team-share-public/hk1v11-lc-cpuwr-history`），必须按 `blueprint-ui-style` §图版生命周期与归档标准 + 该站自身 `images/` 约定执行；**由站点线（独立 subagent，按站点审计方案）实施**，作图线不把 vsdx/png/xlsx 随手拷进站点。

- **当前版**放站内当前目录（按站点约定，如 `images/png/<name>.png`；双版站点的当前版三目录 `images/svg/`、`images/anim/`、`images/png/` 是当前生效版全集），`images/` 顶层不放任何图。
- **被替换的旧版整套快照**进 `images/archive/<旧版内容日YYYYMMDD>/`：日期用**被替换旧版自己的内容日**，不是归档动作日；同名快照加指纹后缀，不覆盖；**任何图永不删除**，归档只增不改不删；孤儿件进 `archive/<清理日>/orphan/`。
- **生成器与输入归站内 `tools/`、`data/`**（按站点约定，如 `images/tools/`），源→生成器→图→页面单向；生成器可判漂移、默认幂等。
- **换版同步**：bump 引用处 `?v=` 版本参数，同步更新索引与搜索（如 `generate_search_index`）。
- **跑站点校验门**：以该站实际门为准（如 `check_article`、`check_anim_pairs`、`check_fx_clip`、站点自检脚本），exit 0 才可提交。
- **独立审查**：站点改动须独立审查（审查者 ≠ 制作者），verdict=PASS 才算完成；审查协议见 `blueprint-ui-style/references/figure-pipeline.md` 与站点校验门清单。
- 归档流程细节冲突时以 `blueprint-ui-style` 及站点约定为准；Visio 模板如何出图、如何自检以本 skill 为准；PNG 通用底线同时遵守 `pil-table-render`。

<!-- ymzhu 2026-12-21 17:41 -->
