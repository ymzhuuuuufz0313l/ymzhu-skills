# visio-eng-diagram 交付自检清单

> 逐项打勾并留证据（命令输出/目检截图/文件路径）。任一项不过 = 未完成。
> 审查者 ≠ 制作者；审查结论 verdict=PASS 才可交付/上报。修订单：2026-12-21 按独立评审 R1–R10。

## A. 事实与口径

- [ ] A1 图上每个信号名、位宽、模块名、寄存器/状态、条件、删除项都能回指事实源，说明/图注给出 `文件:行号`。
- [ ] A2 无凭记忆补出的信号、线号、周期数、频点；未核实的写"待确认/假设"，黑盒宏输出标"宏输出，待确认"。
- [ ] A3 现役 RTL、提案副本、建议电路（未实现）、已删除旧逻辑（反事实）、黑盒假设在图上可区分（颜色/线型/红叉/灰底），图例或页脚/脚注明文说明。
- [ ] A4 建议电路明确写"建议/示意，非已实现 RTL"；未改成正式 RTL 时说明里不写"已实现"。
- [ ] A5 图型口径如实：本模板只默认承接时序图（逻辑时序）与设计思路图/流程图，08/09 已验收样本也仅这两类；架构图（系统架构图、模块结构图/模块框图、功能框图、数据通路/通道架构等）默认归 `fireworks-tech-graph`，不得用本模板默认画、不宣称已验证。用户明确要求 Visio/可编辑 `.vsdx` 交付架构图而试用本模板时，交付说明须写"试作 `03.420b验证架构图_Visio新模板试作` 显示效果不如 fireworks，用户 2026-12-21 裁定架构图默认 fireworks"。

## B. 版式与内容

- [ ] B1 标题条含标题 + 日期/元信息（proposal / 建议 / 口径等限定语）。
- [ ] B2 时序图有 Panel A/B 分带与各自标题；有信号行、阶段底带、六边形帧片/总线区间、阶跃边沿；条件沿用红圈编号并配脚注一一对应。
- [ ] B3 流程图有编号分区带（①②③…）+ 各自数据来源；分类着色卡片（直角矩形，模板不含圆角）；箭头方向正确；已删除/反事实用虚线框并标"已删除/已废除"。
- [ ] B4 时序图页脚含 `logical timing, not simulation`（可加 no RTL simulation was run）；事件压缩轴/非等周期在 Panel 标题写明；不冒充实测/仿真波形。
- [ ] B5 流程图页脚含 `logical flow, not simulation` 与现役/建议线型图例。
- [ ] B6 页脚左 = 数据来源（文件:行号/条目），右 = 免责声明 + 内容日期。
- [ ] B7 波形原语 `step/pulse/busrow` 来自 `build_timing.py` 骨架（不在 ngstyle.py）；卡片为直角矩形；需要圆角时自行改库并重跑目检，不改产物。

## C. 产物与可复现

- [ ] C1 条目内 `gen/ngstyle.py`、`gen/drawing.py`、`gen/build_*.py` 与 `assets/visio_seed.vsdx` 齐全；seed 在条目 `assets/`（不是 `gen/assets/`）。
- [ ] C2 在条目根 `python gen/build_timing.py` / `build_flow.py` 退出码 0，生成 `<name>.vsdx` 与 `<name>.png` 在条目根。
- [ ] C3 PNG 像素尺寸 = 逻辑尺寸 × 2（如 2040×1400 → 4080×2800；模板认可口径，不套用 `G.S=4`）；Visio 文件非空、VSDX zip 可读、`visio/pages/page1.xml` 可解析。
- [ ] C4 需要图文册时 `图文册.xlsx` 由 `gen/build_xlsx.py` 生成，3 个 sheet，内嵌图字节与磁盘 PNG 一致（openpyxl 可打开）。
- [ ] C5 `python gen/verify.py` 输出 `RESULT: ALL PASS (N PASS, 0 FAIL)` 且退出码 0；期望表已按本项目重写（不是照搬 NG 的 `EXPECT`/`PICS`）。
- [ ] C6 干净目录重跑可复现；脚本无运行时刻混入图中内容；`gen/__pycache__` 已清理。
- [ ] C7 条目 `readme.md` 已写（条目必备，可按需另加主文档），逐件说明源 / 预览 / 重跑命令，并含：事实来源与口径、逐区/逐行图释、现役 vs 建议、verify 结论、目检结论、文件清单。

## D. 编码与签名

- [ ] D1 所有文本 UTF-8 无 BOM、LF（`\r\n` 计数为 0）；md 中文、py 注释/docstring 英文。
- [ ] D2 尾签：md `<!-- ymzhu YYYY-MM-DD HH:MM -->`、py `# ymzhu YYYY-MM-DD HH:MM`，真实时间，位于文件末尾且仅一份；复用库保留原尾签（`ngstyle.py`、`build_*.py` 为 `# ymzhu 2026-12-18 17:30`，`drawing.py` 入库补 `# ymzhu 2026-12-21 17:40`）。

## E. 目检（`read_image`，不能只看脚本日志）

- [ ] E1 整图：标题条、Panel 标题、信号名、底带文字、卡片、脚注、页脚中文渲染正常，无豆腐块/方框/乱码。
- [ ] E2 无文字重叠、越界、截断、压线；长文本已缩字或换行；脚本 `[warn out of bounds]` / `out of bounds` / `short run` 已清零。
- [ ] E3 箭头指向、红圈编号 ↔ 脚注编号、线型图例 ↔ 实际线条一致。
- [ ] E4（能开 Visio 时）抽查形状可选中/移动/保存副本；不能开则在说明里写明未做 GUI 编辑抽检。

## F. 上站（仅用户明确批准后；由站点线实施）

- [ ] F1 有用户明确批准上站的指令；作图阶段未写站点、未归档、未动 `?v=`/索引。
- [ ] F2 先现场 `ls`/审计核对该站现行布局（可能处于旧布局、v4 三目录布局或迁移中；`images/svg/`、`images/anim/`、`images/png/` 等是否存在以现场为准，不照抄示例或旧结论）；新图入站位置由站点线按现场布局 + `blueprint-ui-style` 规则 1/3/10 + 审计结论决定，不预设落位、不擅自新建目录或迁移；v4 新站 `images/` 顶层无散图。
- [ ] F3 旧版整套快照进该站 `images/archive/<旧版内容日YYYYMMDD>/`，日期是旧版内容日；同名加指纹不覆盖；无删除。
- [ ] F4 生成器/输入归站内 `tools/`、`data/`（站点既有目录以现场为准，如 `images/tools/`、`images/data/`；v4 按站点约定）；单向分层；站点落盘统一走 `_siteio.py` 单一写入出口；DRIFT 态拒写、仅 `--allow-drift` 越权并留痕。
- [ ] F5 已 bump `?v=`，索引与搜索已同步。
- [ ] F6 站点校验门全过（exit 0），有输出证据。
- [ ] F7 独立审查（审查者 ≠ 制作者）verdict=PASS，报告落盘；审查协议按 `blueprint-ui-style/references/site-audit.md`（A0–A9）+ `blueprint-ui-style` §验证门 1–8。

<!-- ymzhu 2026-12-21 18:39 -->
