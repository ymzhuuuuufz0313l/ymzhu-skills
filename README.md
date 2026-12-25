# ymzhu-skills

ymzhu（HK1V11 芯片数字后端）的 Agent Skill 库。每个目录一个 skill（`SKILL.md` 为入口），供 OpenCode / DeepSeek Harness / Kimi 等 Agent 按触发词自动加载，沉淀日常芯片后端 + 工程工作流中反复用到的规则和模板。

## 任务路由表（2026-11-18 加；接手任务先查这张表，命中就走对应 skill，不要凭记忆开工）

| 你会怎么说 / 任务长什么样 | 走哪个 skill | 进去后第一件事 |
|---|---|---|
| 「做个网站 / 新站 / 加一个站点 / 用我喜欢的风格」 | `blueprint-ui-style` | 按 [页面与模板](blueprint-ui-style/references/sitebuild.md) 组装，首页采用 HV2M23，内页采用 420b「整体架构」 |
| 「改一下站点 / 统一风格 / 页面美化 / 改组件」 | `blueprint-ui-style` | 依据 [改版范围](blueprint-ui-style/references/sitebuild.md) 和 [组件](blueprint-ui-style/references/components.md) 覆盖首页及各类内页。指定页面或组件时只改该范围 |
| 「目录整理 / 新开工程建目录骨架 / 这个放哪 / 落位 / 根目录白名单」 | `project-control` | 新工程直接跑 `scripts/pc.py init`；老工程先盘点事实、出旧→新映射表给用户确认再动 |
| 「加动画版 / 动效 / 静动双版」 | `blueprint-ui-style` | 读 [动画规范](blueprint-ui-style/references/anim-v4.md) 与站内 `images/anim/MOTION_KIT.md`（旧版在 `anim/`） |
| 「改图 / 重生成图 / 图里数字不对 / 图跟正文不一致 / 环形图加起来不对 / 归档旧图」 | `blueprint-ui-style` | 按 [图生成与发布](blueprint-ui-style/references/figure-pipeline.md) 用生成器 `--out` 预览并与当前版比较。明确要求上站后再发布 |
| 「用户明确要求审计站点 / 全站核对 / 扫一遍这些图 / 图体检」 | `blueprint-ui-style` | 读 [全站审计](blueprint-ui-style/references/site-audit.md) 的 A0–A9。普通改图和改站由 Codex 自主检查，无须审查报告 |
| 「跑闸门 / preflight / 能不能交付 / 改完图要交付 / 推送前检查」 | `hk1v11-delivery-gate` | preflight → git add（显式路径）→ commit → push → ls-remote |
| 「派子代理 / 分发 subagent / 用户明确要求团队并行 / 上下文爆了 / 成员死了」 | `subagent-dispatch` | 选模型 + 上下文纪律（成员侧切片落盘 + 主代理侧 2~3 路封顶、派完就 `wait_agent`、不读大 md 正文）+ 并发纪律 |
| 「多路并行调研 / 分头调查后出方案 / 每路把结论写成独立 md」 | `subagent-dispatch` | 读 §并行调研 / 实现的 md 交付模式：各线写各自独立 md，关闭消息 ≤3~5 行 + 路径，captain 只写 readme |
| 「记录变更 / 更新 CHANGES / 签名规则」 | `workflow-maintainer` | CHANGES 追加式 + 文件尾签名 |
| 「做表格图 / 条形图 / 环形图 / donut / PowerPro 图」 | `pil-table-render` | 选第一节还是第二节，禁逐行几何覆盖 |
| **「SVG PNG 都要 / 出 PNG / 位图 / 表格图 PNG」**（不论图型） | `pil-table-render` **必加载**（可叠加 `blueprint-ui-style`） | **表格 / 条形 / 环形图等** PNG 渲染方法只认 pil-table-render：`G.S=4` 超采样，禁 rsvg 直出；两 skill 无交叉指针，漏载即糊图（11-30 / 12-02 两次事故）。**例外**：Visio 工程图模板（`visio-eng-diagram`）的 PNG 预览是 Pillow 2x 同源直出，**不适用 `G.S=4`**，`pil-table-render` 只作通用可读性底线 |
| **「画时序图 / 逻辑时序图 / 波形图 / 流程图 / 设计思路图 / 工程流程图 / Visio 可编辑工程图（vsdx）/ xlsx 图文册」** | `visio-eng-diagram`（**时序图、流程图默认模板**；PNG 预览按本模板 **Pillow 2x 同源直出**，**不适用 `G.S=4`**，`pil-table-render` 只作通用可读性底线） | 读 §定位与路由 + §标准流程：`assets/` 核心库与骨架复制到条目 `gen/`、seed 放条目 `assets/`，改 build 脚本 → 跑 vsdx+png（+xlsx）→ `verify.py` ALL PASS → `read_image` 目检中文无豆腐块/无重叠越界；上站另按 §上站规则（布局与落位由站点线定）。注意：已验证样本仅时序图/设计思路·流程图；**架构图不默认用本模板**；用户明确要求 Visio/vsdx 交付架构图时须注明试作 `03.420b验证架构图_Visio新模板试作` 不如 fireworks（2026-12-21 裁定），或建议改用 fireworks |
| 「架构图 / 系统架构图 / 模块结构图 / 模块框图 / 功能框图 / 数据通路·通道架构 / 要 SVG 或网页内嵌或动画的图 / 不要 Visio / 状态机图 / 数据流图 / UML / ER / 网络拓扑 / 时间线 / 寄存器图 / 地址映射图 / 复位域图 / 时钟域图等通用技术示意图 / 非工程语境的泛称「流程图」」 | `fireworks-tech-graph`（**架构图默认**） | 架构图（系统架构、模块结构/框图、功能框图、数据通路/通道架构等）默认走 fireworks（2026-12-21 ymzhu 看过 Visio 试作后裁定：架构图 fireworks 效果更好）；时序图/流程图工程交付默认改走 `visio-eng-diagram`；要 SVG/网页内嵌/动画或不要 Visio 时也走 fireworks；状态机图/数据流图/UML/ER/拓扑/时间线/寄存器图/地址映射图与非工程语境的泛称「流程图」仍走它；站点内嵌/动效 SVG 仍归 `blueprint-ui-style`；只说时序图/流程图但上下文是站点动效/SVG、或拿不准要不要 Visio 时先问一句；复位域图/时钟域图/状态机图/UML/ER/拓扑等通用技术示意图一律归 fireworks，不用 visio-eng-diagram |
| 「team-share 加文章 / 发布文章 / 更新知识库」 | `team-share` | 按页面类型选择发布流程，按改动自主检查 |

> 路由失效的典型症状：**没加载 skill 就开始手改站点/图**；**出了 PNG 但没载 pil-table-render（糊图）**。凡任务里出现"站点 / 页面 / 图 / PNG / donut / 归档 / 推送 / 审计"任一词，先回到本表；**按"产物类型"查一次（有 PNG → pil-table-render），再按"图型"查一次**，两个 skill 可以叠加。Codex/ChatGPT 执行图或站点任务时，技能不再强制独立审查、A0–A9 全量审计或审查报告，由执行者按风险自主检查；用户明确要求审查时除外。



## 使用方式

- 把本目录整体放到 Agent 的全局 skills 目录（本机镜像：`C:\Users\zhuyanming\.dsh\skills`、`~/.config/opencode/skills`、`~/.kimi/skills`）。
- 不需要手动调用：说对应触发词（如"检查 RTL"、"写日报"、"服务器包"）即命中；每个 `SKILL.md` 头部都列了触发词。
- 新增 skill 时：独立目录 + `SKILL.md`，职责尽量合并进已有 skill，避免拆太碎；**新增后必须回填上面「任务路由表」**（否则以后的任务找不到入口）。
- **改动任何 skill 后必跑 `python check_skills.py`（exit 0 才算可提交）**：校验 frontmatter/尾签名唯一/全 LF/路由表↔目录双向一致/references 指针有效；`--negatest` 自证有牙。

## Skill 一览（26 个）

### 芯片设计 / RTL

| Skill | 做什么 |
|---|---|
| `rtl-code-review` | RTL 变更对抗性评审：时序风险/可维护性/综合友好度/接口一致性，severity 分级 + pass/fail 门禁 |
| `rtl-signal-trace` | 信号跨模块路径追踪（文本搜索）+ CDC 风险标记 + 模块依赖图/file_list 校验 |
| `regmap-pipeline` | 寄存器单一事实源：`regmap.md` → 寄存器文档（MD + CMSIS-SVD）+ SVA 断言 + RTL↔表一致性检查 |
| `spec-traceability` | spec↔code 轻量追溯：REQ_ID 分配/唯一性、spec hash 漂移检测、版本一致性审计 |
| `digital-backend-pitfalls` | 数字后端经验坑集：cell 引用稳定性（post-route 探针/999 哨兵）、跨工具 SDC、ICG 复位机制、蓝/红路径约束矩阵（DC/PT vs Innovus/ICC） |
| `netlist-metal-eco` | 网表级金属层 ECO：死锥分析找可复用门（`&~`/AND2B1/NAND2B1）+ 三步金属层重接线 + 极性判定 + 驱动/时序/功能风险闸门；判断"只改走线可不可行" |
| `power-clinic` | DC 后网表（pre-APR）功耗会诊与 ECO：PowerPro 四场景 × 网表时钟网谱系 × RTL 定性三方交叉体检 → 网表裸挂 flop 底表 + EN 回溯 + RTL「DC 不敢做」四类/「FF 冗余」四形态 → ECO 候选清单（用户拍板）→ 网表先行加叶子级 ICG/删冗余寄存器（CTS 树不动）→ RTL 跟上 → Yosys miter + LEC + case 三道证据；树级时钟/架构重构/PTPX 不在范围 |
| `xilinx-suite` | Xilinx(AMD) FPGA/MPSoC 全工具链参考：Vivado XDC 约束、Tcl、综合实现、报告分析、CDC/时序例外（源自 MIT 开源库，按 HK1V11 VU440 场景改编） |
| `server-pack-overlay` | 服务器回传包（PACK_TAR_*.tar.gz）提取 + 合并式覆盖规则（SYNTHESIS/HDL/DV_TCON_C 三类包口径） |
| `version-archive` | 多版本归档目录维护规则：目录内 CHANGES.md 总览 + README 版本速查表 + 双轨记录 |
| `pil-table-render` | PIL 表格图渲染规范（两节）：一、PowerPro / teal 表头表格图（字体一致性/基线对齐/评审避坑）；二、STA csv 表格图（PT summary csv → to-signoff 同款表格图）+ 功耗/违例对比条形图 + 组成环形图（matplotlib） |
| `team-share` | team-share VitePress 知识库维护 + 独立公开文章发布 |
| `email-report-style` | 替 ymzhu 起草对内工程邮件（回复/汇报），样本库 samples/ |
| `self-extract-deploy` | 服务器回传自解压 installer（zlib+base64 单文件粘贴解出多文件） |

### 工作流 / 记录

| Skill | 做什么 |
|---|---|
| `hk1v11-delivery-gate` | HK1V11 的 L0–L3 交付分级、preflight 与回传 overlay 校验；交付完成不依赖 VM 或服务器运行 case |
| `daily-report` | 把当天对话/工作整理进 `E:\每日记录\` 的日报/周报/遗留问题体系 |
| `workflow-maintainer` | 维护工作流偏好、变更日志（CHANGES.md）、文件尾签名规则 |
| `report-organizer` | 整理 Markdown 报告并按规则移入 `E:/report` |
| `project-init` | 新开空目录时初始化整套 AGENTS.md 项目上下文体系（根级/.kimi/子模块 + README） |
| `feature-sandbox` | 为新增独立功能/模块建隔离开发工作区，不污染主项目 changelog |

### 多智能体协作

| Skill | 做什么 |
|---|---|
| `subagent-dispatch` | 派发 subagent 前的模型选择与确认协议（**2026-12-23 起：GLM 全系停用；默认 xxw/DeepSeek，仅不可用时 fallback xxw/Qwen**）；含上下文纪律（成员侧 + 主代理侧：2~3 路封顶、派完就等、阶段性压缩、`create_goal` + 多 session）、并发纪律、并行调研/实现的 md 交付模式（2026-12-18） |

### 可视化 / UI

| Skill | 做什么 |
|---|---|
| `blueprint-ui-style` | 用户首选的蓝图工程风（blueprint engineering aesthetic）：网站、HTML 报告、页面美化统一画风 |
> 审计协议 A0–A9 已并入 `blueprint-ui-style/references/site-audit.md`（2026-11-18 Q4=B 拍板，原独立 skill 撤销）。普通图/站点改动由 Codex/ChatGPT 自主检查，只有用户明确要求全站审计时才按 A0–A9 全量执行。
| `visio-eng-diagram` | **时序图 / 流程图默认模板（2026-12-21 起，Visio 试作后收窄）**：时序图（逻辑时序图/波形图）、流程图（设计思路图/工程流程图）→ Visio 原生可编辑 `.vsdx` + Pillow 2x 同源 PNG 预览（模板认可口径，不适用 `G.S=4`），可配 xlsx 图文册；核心库 `ngstyle.py`/`drawing.py`/种子/骨架自包含在 `assets/`（卡片为直角矩形、波形原语在 `build_timing.py`）。**已验证样本仅时序图（逻辑时序）与设计思路/流程图**；**架构图（系统架构图、模块结构图/模块框图、功能框图、数据通路/通道架构等）不默认承接，默认归 `fireworks-tech-graph`**（2026-12-21 用户看过 `03.420b验证架构图_Visio新模板试作` 后裁定不如 fireworks）；用户明确要求 Visio/vsdx 架构图时可试作但须注明该裁定；上站仍按 `blueprint-ui-style` 图版生命周期、布局与落位由站点线按该站现状定 |
| `fireworks-tech-graph` | 技术图（架构/数据流/状态机/ER/拓扑/时间线等）生成并导出 SVG+PNG；**架构图默认（2026-12-21 ymzhu 确认效果更好）**——系统架构图、模块结构图/模块框图、功能框图、数据通路/通道架构等默认走它；要 SVG/网页内嵌/动画、不要 Visio 时也优先；状态机图/数据流图/UML/ER/网络拓扑/时间线/寄存器图/地址映射图等通用技术示意图仍走它；时序图/流程图工程交付默认走 `visio-eng-diagram`（非工程语境/动效场景仍可用 fireworks）；复位域图/时钟域图等复位、时钟域示意及状态机图/UML/ER/拓扑等通用技术示意图一律归它（不在 visio-eng-diagram 默认范围） |
| `project-control` | 工程目录骨架与落位规则：根目录白名单、回传五目录、内部分享/外部分享/GITHUB 命名、script 与 docs 维护、自检脚本；内部分享条目允许 Excel/Visio/EMF/PNG 图表交付物（readme 写清源/预览/重跑） |

### 工具 / 杂项

| Skill | 做什么 |
|---|---|
| `office-com-reader` | 读取加密/受保护的 Office（xlsx/docx/pptx）与 PDF：原生 COM API + pypdf + Acrobat COM 兜底，兼容企业 DLP 透明加密 |
<!-- ymzhu 2026-12-25 10:53 -->
