# 站点图生成与发布

仅在生成图、更新站点图或改动图表数据时查阅。作图与上站的范围见第 6 节。普通页面改版按实际改动自查。

- 逻辑时钟树、时序图和工程流程图用 `visio-eng-diagram`。架构图与一般技术示意图用 `fireworks-tech-graph`，内嵌图使用本站色板。
- PNG 采用 `pil-table-render`。表格、条形和环形图用纸色方案与 `G.S=4`，旧图沿用该站约定的色板。站点 SVG 转 PNG 用 Edge DPR2，避免 rsvg 直出。Visio 模板的预览由 Pillow 从同一坐标以 2× 直接输出。

## 1. 图版生命周期与归档标准

```
<站点>/
├── images/
│   ├── svg/<name>.svg            # 当前生效版全集（静态，生成器输出）—— 2026-11-30 起统一进 svg/
│   ├── anim/<name>.svg           # 当前生效版全集（动画版：同源骨架 + kit）
│   ├── png/<name>.png            # 当前生效版位图（可缺；必须与 svg/ 同版）
│   ├── archive/<旧版内容日YYYYMMDD>/   # 被替换的旧版整套（只追加）；orphan/ 放零引用件
│   └── tools/gen_<name>.py       # 生成器（脚本头写清"生成哪几张图"）
└── <page>.html                    # 只引用 images/anim/ 主名 + ?v=<版本串>；静态版由 fx.js 回推 images/svg/
```

1. 当前版沿用主名，HTML 继续链接原路径。新站按上表分目录存放，`images/` 顶层不放图。
2. 换版前按旧版内容日期整套归档，文件名带版本标签。零引用图进 `archive/<清理日>/orphan/`，保留原件。
3. 当前 PNG 与静态图同版。没有 SVG 源的站点主图可用 PNG 主名。站内 QA 截图进 `archive/qa/<日期>/`，根目录不放裸图。
4. 新生成器放 `images/tools/`，脚本头写明产物。旧图缺生成器时先补齐，避免手改 SVG。
5. 归档只追加，历史文件不移动、不改写、不删除。
6. 快照同名时加指纹后缀，内容完全相同则跳过。
7. 站点写入统一使用第 3 节的 `_siteio.py` 或等价工具。
8. 生成器按第 2 节识别漂移，默认拒绝覆盖。
9. 数据单向流动。生成器只读上游数据，图、表、正文引用同一口径。几何与标签由数据推导，避免逐行覆盖和重复存值。
10. `fx.js` 与 `check_anim_pairs.py` 共用静态版查找顺序。`images/anim/<n>` 先试 `images/svg/<n>`，再试旧版 `images/<n>`。`image/anim/<n>`、`anim/<n>` 分别对应 `image/<n>`、`<n>`。预载成功再切换，丢弃过期请求。老站保留可用路径，迁移时同步调整生成器、注入器和引用，实测静态切换。

## 2. 生成器 CLI 契约（每个生成器都必须有）

```python
# gen_<name>.py —— 契约：默认幂等；--out 可重定向；--check 只判不写；DRIFT 拒写
# 用法：
#   python gen_<name>.py                 # 幂等写站点，内容没变则打印 SKIPPED
#   python gen_<name>.py --out DIR       # 从零重生（可复现性验证用）
#   python gen_<name>.py --check         # 只比对，漂移则 exit 1（CI 用）
#   python gen_<name>.py --allow-drift   # 显式越权覆盖漂移文件（事故恢复用）
```

三条硬性行为，缺一条不算合格：

1. **默认幂等**：内容逐字节相同 → 打印 `SKIPPED <path>`，不写盘、不改 mtime。
2. **`--out` 可重定向**：同一份输入跑两次到两个空目录，md5 必须相同（这是"从零可复现"的唯一证据）。
3. **漂移态拒写**：目标文件存在且其内嵌指纹 ≠ 本生成器预期指纹 → 打印 `DRIFT <path>` 并 `exit 2`；
   只有 `--allow-drift` 才写。**防止"改了代码顺手覆盖掉别人的线上图"**。

## 3. 单一写入出口 `_siteio.py`（站点必备）

```python
from pathlib import Path
import hashlib, shutil

def write_text_lf(path: Path, text: str) -> bool:
    """强制 LF 写入；内容相同则跳过。返回是否真的写了。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = text.replace("\r\n", "\n")
    if path.exists():
        cur = path.read_bytes()
        if cur == data.encode("utf-8"):
            print(f"SKIPPED {path}")
            return False
    # newline="" 是关键：否则 Windows 会把 \n 写成 \r\n
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(data)
    print(f"WRITTEN {path}")
    return True

def archive_snapshot(src: Path, archive_dir: Path, tag: str) -> Path:
    """快照只追加，同名已存在则加指纹后缀，绝不覆盖。"""
    archive_dir.mkdir(parents=True, exist_ok=True)
    stem, suf = src.stem, src.suffix
    dst = archive_dir / f"{stem}_{tag}{suf}"
    if dst.exists():
        h = hashlib.md5(src.read_bytes()).hexdigest()[:8]
        dst = archive_dir / f"{stem}_{tag}_{h}{suf}"
        if dst.exists():
            print(f"SKIPPED {dst}")
            return dst
    shutil.copy2(src, dst)
    print(f"ARCHIVED {dst}")
    return dst

def strip_tail_sigs(text: str) -> str:
    """只在写盘前调用：去掉末尾的 ymzhu 签名注释，保证"生成内容"可逐字节复现。"""
    import re
    return re.sub(r"\n?<!--\s*ymzhu \d{4}-\d{2}-\d{2} \d{2}:\d{2}\s*-->\s*$", "", text)
```

**签名与可复现的关系**：生成器产出内容不含签名 → 落盘后再统一追加一行尾签名（`write_page_one_sig`）。
这样 `--out` 结果与线上文件的差异只允许"尾签名那一行"，其余必须 `cmp` 一致。

## 4. 数据层校验（放在数据源脚本里，不放在站点）

```python
# 组成图：Σ片 必须等于中心值，百分比分母 = 中心值
total = sum(v for _, v in slices)
center = data["total_uw"]
assert abs(total - center) < 1e-6, f"slice sum {total} != center {center}"
assert abs(sum(p for _, p in pcts) - 100.0) < 0.05, "percentages must sum to 100.0"

# 口径变更护栏：残差片必须显式登记，且不许为负
residual = center - sum(registered)
if residual < 0:
    raise SystemExit(f"negative residual {residual}: 数据源口径不一致")
```

## 5. 验证门（按改动范围自查）

1. 双版 SVG 同名成对，资源路径可达。
2. 切换前后图片 `getBoundingClientRect()` 保持一致。
3. 动效检查覆盖入场后的稳态，见 [动画规范](anim-v4.md)。
4. SVG 可解析，静动版 `<text>` 多重集一致，重跑结果可复现。
5. 写检查脚本时用明确的根路径，报告扫描数。空输入或注入真实错误时返回非零退出码，定位到具体文件，输出结论和退出码一致。
6. 数字与正文、表格同源。组成图的各部分之和、百分比分母都等于中心值，示例见第 4 节。
7. 同步更新受影响引用的 `?v=`。独立的 `search-index.json` 和 `.js` 用同一脚本生成，以 `--check` 核对。直接读取章节数据的站点沿用原机制。
8. 改动生成器时按第 2 节检查空目录重建、与采纳版的差异和默认运行的幂等性。

## 5.1 网站图注内容边界

网站图片下方的图注和图内脚注都按信息价值取舍：

- 默认写标题、必要口径或来源、以及读者必须知道的一条解释。
- 删除正文已写过的句子、生成过程、低价值元数据、重复图例和无法帮助读图的背景介绍。
- 单位、时间/版本、范围、现役与提案的区别、假设、异常、限制条件，以及不解释就会误读的关系必须保留。
- 允许因复杂图增加说明，但每一行都应回答“读者看图时为什么需要知道这件事”。

## 6. 作图与上站

### 6.0 确认数据来源

核对采用的报告、运行批次或日期标签及是否上站。已有明确指示就沿用，来源或口径有歧义时再询问。报告入库与上图采用分开处理。

### 6.1 仅作图、改图或换数据

将原生成器用 `--out` 输出到临时目录，与当前版比较。调整数据源或生成器后提供预览。此时不写入 `team-share-public/`，不归档，不改 HTML、缓存串或索引。

### 6.2 用户明确要求上站

1. 用 `--check` 核对差异，确认旧版内容日期。先按第 1 节归档旧版整套图。
2. 按主名更新静态版，重跑动效生成器，已有 PNG 同步更新。
3. 同步修改受影响的图注、表格、正文及派生结论，更新缓存串与相关索引。按此次改动自查。

### 6.3 守卫去硬编码（改一个数不许触发连锁手改）

- 生成器里的"期望值"（行数、代表数值、列索引）一律**从 rows.py 派生**（`len(ROWS) == _PCR.EXPECTED_FULL`、`exp = [r[-1] for r in ROWS]`），禁止字面量 `== 29` / `vals[14] == "36.66"`。字面量守卫 = 每次换数据都要手改守卫，守卫就成了负担而不是护栏。
- 和值/分解守卫容差**按报告精度自动推**：先看 Total 列有几位小数，容差 = 该位数的半个单位（1 位→0.1，2 位→0.02）。V22 `powerpro.log` 的 Internal/Total 只给 1 位，别拿 0.02 卡它。
- 列布局用**列名索引**不用数字下标（`col_w[COL["v22_3g"]]`），加一列不该牵动所有下标。
- 守卫拦住时**先看是守卫旧了还是数据错了**，两种都常见；不要绕，改守卫要说明理由。

<!-- ymzhu 2026-12-25 10:32 -->
