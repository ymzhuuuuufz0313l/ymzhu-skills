# 逻辑时钟树与 uncertainty 覆盖

读者沿连线追查每个时钟的来源，再看旁边的标记，确认哪些对象还要核对。下面的示例使用虚构名称。和 [HV2M23 的原图](https://ymzhuuuuufz0313l.github.io/team-share-public/synthesis-integration-flow-guide/image/hv2m23_uncertainty_tree.svg) 一样，时钟名、信号名和电路符号都能在 Visio 中单独编辑。

![四个分区展示分频、门控、测试选择和独立时钟](clock-tree.svg)

## 先跑示例

在 `visio-eng-diagram` 目录下运行。Python 3.10 以上生成静态和动效 SVG 只需要标准库。默认输出到当前目录的 `clock_tree_out/`。

```shell
python assets/skeletons/build_clock_tree.py
python assets/skeletons/build_clock_tree.py --office
python assets/skeletons/build_clock_tree.py my_clocks.json --name rx_clock --out review --office
```

| 文件 | 用途 |
|---|---|
| `rx_clock.svg` 和 `anim/rx_clock.svg` | 同一份坐标。动效强调连线与缺项，支持系统减少动态效果设置 |
| `rx_clock.png` | 2 倍预览，添加 `--office` 后生成 |
| `rx_clock_v1.vsdx` | 可编辑 Visio，每个时钟是一组原生图形。重复运行且内容未变时沿用版本，有变化递增 |
| `share_rx_clock.vsdx` | 最新版本的副本，日常用它打开和分享 |

`--office` 依赖 Pillow 9.2 或更新版本、同目录的 `assets/visio_seed.vsdx` 和中文、等宽字体。Windows 默认寻找微软雅黑和 Consolas，也支持 Noto Sans CJK SC 与 Liberation Mono / DejaVu Sans Mono。字体缺失时可设置 `CLOCK_TREE_FONTS` 指向含常规和粗体字体的目录。创建文件无需安装 Visio。`--check` 只校验输入、布局和 SVG 结构，不写文件。

## 只有时钟清单时

把下面内容存成 `my_clocks.json`。不写 `bands`，脚本自动按 `master` 展开分支，并把没有派生支路的主时钟排在最后。它不从名称猜测具体电路。

```json
{
  "title": "RX   /   逻辑时钟树",
  "meta": "示例数据",
  "modes": ["FUNC", "TEST"],
  "clocks": {
    "REF": {"setup": 0.4, "hold": 0.15},
    "DIV2": {"master": "REF", "transform": "div(2)", "direct": 2, "seq": [1, 1]},
    "PHASE": {"master": "DIV2", "transform": "edges(2 4 5)", "direct": 0, "seq": [0, 1]},
    "OSC": {}
  }
}
```

- `clocks` 按时钟对象名建表。省略 `master` 或给空字符串表示主时钟。派生时钟填真实 master。`transform` 可写 `div(2)`、`edges(1 3 4)` 或已核对的变换说明。
- `direct` 统计已确认存在的直接 setup 和 hold 两项，分别可取 0、1、2。也可逐项给 `setup` 和 `hold`，用布尔值、数值或 `null`。数值 0 表示存在显式零值，`false` 或 `null` 表示缺项。只给一项时另一项视为缺失。两种方式都给时须一致。
- 青色 R 和蓝色 G 分别表示两项齐全的主时钟和派生时钟。任一项缺失用琥珀色 !。完全没提供覆盖信息用灰色 ?。有命令不代表预算合理，还要查实际路径、时钟对约束和例外。
- `seq` 是逐模式时序引脚标志，按 `modes` 的顺序填 0 / 1。只填两个标志且省略 `modes` 时兼容 1P、2P。省略 `seq` 表示没有引脚统计。若不同模式的直接覆盖不同，请分别出图。
- 可直接输入公开的 [HV2M23 图表数据](https://ymzhuuuuufz0313l.github.io/team-share-public/synthesis-integration-flow-guide/image/tools/data/hv2m23_clock_audit.json)。此时得到按 PT master 排列的时钟树。要表现 RTL 级路径，需补充分区和电路。

## 有 RTL 依据时

复制 [完整示例](../assets/skeletons/clock_tree.example.json)，改 `clocks` 和 `bands`。每个分区写 `title`，可加右侧 `note`。`rows` 中每一行从左往右描述信号经过的器件。`columns` 控制每行并排几条链。独立主时钟用 `roots` 数组。脚本按对象名和分支数自动排布，不需要坐标。

| 写法 | 含义 |
|---|---|
| `"CLK"` 或 `{"clock":"CLK","note":"0 端"}` | 绘制一次时钟对象，可带补充说明 |
| `{"ff":[["D_REF"],["CLK"]],"edge":"fall","label":"DIV2_NEG"}` | 先 D 后 CK，指定 `rise` 或 `fall`。后续派生关系取 CK 一侧 |
| `{"mux":[["A"],["B"]],"sel":"TEST_SEL"}` | 上方为 0 输入，下方为 1 输入。两个输入都是完整信号链 |
| `{"fork":[["G0"],["G1"]]}` | 一根总线分出两条或更多支路。写在链末，可嵌套。共用目标引脚的多个时钟也用它分别画出 |
| `{"div":"÷1.5","detail":"{1 3 4}"}` | 分频器及边沿说明。按实际边沿填写 |
| `{"buf":"BUF"}`、`{"inv":"INV"}` | 缓冲和反相 |
| `{"icg":"CLK_EN"}`、`{"and":"WR_EN"}` | 门控单元及与门，控制信号用红字 |
| `{"out":"A"}`、`{"in":"A"}` | 跨区续接。先在链末定义一次输出，后面可在多条链头复用对应输入 |
| `{"net":"DCLK"}` | 普通信号终点，不参与时钟对象统计 |

一个对象只能落图一次。出现重复键、未知 master、循环、漏画、端口悬空或与输入链冲突的 master 时，命令会报错。脚本不读 RTL、SDC 或 STA 报告，也不验证选通条件和分频算法。图上的门级细节、模式与时钟预算均需有原始证据。

## 复制到项目和回归

将 `assets/clock_tree.py`、`assets/clock_tree_office.py` 和 `assets/skeletons/build_clock_tree.py` 放进同一 `gen/`，在其旁边保留 `assets/visio_seed.vsdx`。用 `python gen/build_clock_tree.py my_clocks.json --office` 构建。示例作为默认输入时，把 `clock_tree.example.json` 也复制进 `gen/`。可用 `--seed` 指向同一模板的其他副本。

在本目录用 `python -B tests/test_clock_tree.py -v` 回归。示例图与脚本输出逐字核对。缺少 Pillow 或字体时仅跳过 Office 用例。

<!-- ymzhu 2026-12-24 19:17 -->
