# 站点图生成管线参考模板（figure pipeline）

> 2026-11-18 从 team-share 四站审计沉淀。配合 `SKILL.md` 的「§验证门 5–8」与「§图版生命周期规则 6–9」使用。
> 一句话：**图 = 生成器 + 数据源 + 单一写入出口 + 有牙的校验门**，四件事缺一件就会在下一轮返工。
> Codex/ChatGPT 执行例外：普通图或站点改动由执行者自行检查，不把独立审查、A0–A9 全量审计或审查报告作为默认步骤。只有用户明确要求审查，或高风险发布流程明确要求时，才追加相应审查。

## 1. 目录与职责（单向，不许回写）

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

三个目录 = 当前版全集，不论图是哪天做的；`images/` 顶层不放任何图。老站若仍是 `images/<name>.svg` 旧布局，`fx.js` / `check_anim_pairs.py` 两布局皆认（见 SKILL.md §生命周期 10），新图一律落 `svg/`。

数据源放在**上游仓库**（如 `E:/project/HK1V11/script/_chapter_viz/_power_data.py` 或 `power1117b_data.json`），
站点生成器**只读**它，绝不反向写。站点内不允许再存一份数字。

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

## 5. 校验门的"有牙"三连（写完门脚本必须自测）

```text
① 注入真实错误 → 必须红（exit != 0）
② 空输入 / 空扫描集 → 必须 FAIL，不许 PASS
③ 只改一处 → 错误定位必须指到那一处，不许"全绿/全红"
```

带 N=0 自证的扫描门骨架：

```python
scanned = 0
for p in root.rglob("*.svg"):
    scanned += 1
    ...
print(f"scanned {scanned} files")
if scanned == 0:
    print("RESULT: FAIL (scanned 0 files — path wrong or tree empty)")
    sys.exit(1)
```


## 5.1 网站图注内容边界

网站图片下方的图注和图内脚注都按信息价值取舍：

- 默认写标题、必要口径或来源、以及读者必须知道的一条解释。
- 删除正文已写过的句子、生成过程、低价值元数据、重复图例和无法帮助读图的背景介绍。
- 单位、时间/版本、范围、现役与提案的区别、假设、异常、限制条件，以及不解释就会误读的关系必须保留。
- 允许因复杂图增加说明，但每一行都应回答“读者看图时为什么需要知道这件事”。

## 6. 落地顺序（两个停点，不许连做；2026-11-30 ymzhu 指令）

### 6.0 问答前置——数据进来先问，不许猜

新报告/新数据到手，**动手前**列一张小表让用户勾，三件事缺一不可：

| 问 | 例 | 不问会怎样（都出过） |
|---|---|---|
| ① **采纳哪几份** | `rep_dir_1130_45g_short_normal` ✓ / `_3g_short_normal` ✗（频率不响应待重跑） | 坏数据上图 |
| ② **要不要上站** | "先出图给我看" / "直接上站" | 越界写站 |
| ③ **Run 代/标签怎么写** | 1130 跑的、图里仍标 1027 | 标签改错又回退 |

用户已明确的不再问；没明确的一律问。问完再报一次"本次改动 = 哪几个数"，一行一个。

### 6.1 停点 A：只出图（用户说"作图 / 改图 / 换数据"）

1. **报告入库 ≠ 图采用**：先把报告目录拷进上游仓（纯文件拷贝，单独一笔 add），**不改**解析器/rows。入库与采用分开提交。
2. 改数据层（解析器 → json → rows.py，三层单向），**不碰任何站点文件**。
3. 跑生成器 `--out` 到临时目录 → 目检 → `present` 贴图给用户。
4. **到此停**。禁止写 `team-share-public/`、禁止归档、禁止碰 html / `?v=` / 索引。

### 6.2 停点 B：上站（用户明说"上站 / 更新网站"才做）

5. 先 `--check` 看漂移基线（应 DRIFT，这是"线上确实旧"的证据）。
6. 归档旧版：`archive_snapshot.snapshot(src, "<旧版内容日>", 版本标签)`，静态/动画/PNG 各一件，**先归档再覆盖**。
7. 写主名（幂等）→ 重跑 `make_anim_*.py` → 重出 PNG 并同步 `images/png/`。
8. 正文：grep 旧值（不只查数字，查"降 X%"等**派生句**），bump `?v=`，重生成索引 + `--check`。
9. 跑与本次改动相关的门（`_svg_qa` / `validate_kit_v4` / `check_article` / `check_anim_pairs` / `check_fx_clip`）→ Codex 自主检查 → 交付闸门。用户明确要求独立审查或全量审计时，再追加对应协议。

**A→B 之间必须有一次用户确认**。没确认就连做 = 违规，结果对也算违规。

### 6.3 守卫去硬编码（改一个数不许触发连锁手改）

- 生成器里的"期望值"（行数、代表数值、列索引）一律**从 rows.py 派生**（`len(ROWS) == _PCR.EXPECTED_FULL`、`exp = [r[-1] for r in ROWS]`），禁止字面量 `== 29` / `vals[14] == "36.66"`。字面量守卫 = 每次换数据都要手改守卫，守卫就成了负担而不是护栏。
- 和值/分解守卫容差**按报告精度自动推**：先看 Total 列有几位小数，容差 = 该位数的半个单位（1 位→0.1，2 位→0.02）。V22 `powerpro.log` 的 Internal/Total 只给 1 位，别拿 0.02 卡它。
- 列布局用**列名索引**不用数字下标（`col_w[COL["v22_3g"]]`），加一列不该牵动所有下标。
- 守卫拦住时**先看是守卫旧了还是数据错了**，两种都常见；不要绕，改守卫要说明理由。


<!-- ymzhu 2026-12-24 18:07 -->