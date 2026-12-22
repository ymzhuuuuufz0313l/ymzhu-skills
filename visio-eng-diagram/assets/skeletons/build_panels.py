"""build_panels.py -- generic 3 x 2 panel-sheet skeleton for gen/panel_kit.py (v2).

Every panel is DEMO placeholder content.  To turn it into a real sheet, edit
only the panel blocks below; the structure (title bar, footer, grid, zones,
self-check, save) stays.  Each block starts with a "REPLACE HERE" comment.

REPLACE HERE (page): title left = project / sheet topic; title right = date +
qualifier; footer left = data source (file:line), footer right = disclaimer;
prov_note = what the grey "static" row tag means.

Run from the item root:  python gen/build_panels.py [name]
Outputs (work/): <name>.vsdx, <name>.png (2x), geom_<name>.json   (default name: panels)
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'gen'))

from panel_kit import BLUE, CTL, FOOT_H, TEAL, Panels, step_segs  # noqa: E402

# ---- REPLACE HERE: output name (default 'panels'); pass another name as argv[1] ----
NAME = sys.argv[1] if len(sys.argv) > 1 else 'panels'

DATE = '2026-12-22'                       # content date, fixed (never the run time)
DISC = 'logical timing, not simulation'

# ---- REPLACE HERE (page): left title, right meta, footer left / right, prov note ----
TITLE_L = 'HK1V11 / DEMO 面板骨架'
TITLE_R = '%s · DEMO 占位事实 · %s' % (DATE, DISC)
FOOT_L = '数据来源：DEMO（替换为 trace 文件 · RTL 文件，静态推导）'
FOOT_R = '%s · trace = 既有采样，本图未重跑仿真；灰标 = RTL 静态推导' % DISC
PROV_NOTE = '静 = RTL 静态推导，非采样'

k = Panels(NAME, 3, 2, TITLE_L, TITLE_R, col_w=660, row_h=520, logic_h=160,
           footer_h=FOOT_H, prov_note=PROV_NOTE)
k.layered = True          # wires under symbol bodies, labels on top
k.label_snap = 10         # a net label farther than 10 px from any line is reported


def clk(cycles):
    """Clock pieces: high in the first half of every listed cycle."""
    return [s for c in cycles for s in ((c, c + 0.5, 1), (c + 0.5, c + 1, 0))]


# =============================================================== panel (0,0)
# REPLACE HERE: title = 项目 / 模式 / 主题；cond = 一行条件；note = 一行说明（trace 口径）
p = k.panel(0, 0, 'DEMO / Gated clock', 'SP = 1 / DEMO_CLKGEN',
            'DEMO trace：i = T，T0..T11（每拍升沿后 / 降沿后 2 采样）', tint='blue')
L = p.logic
# REPLACE HERE: key path only -- start cards, gates on the path, output card.
# Wave rows come from your fact file (trace / RTL rules), never typed by hand.
src = L.port(24, 110, 'clk_lane', 'in')
g = L.icg(180, 110, 'PIX_CLK')
L.ena(180, 110, 'DEMO_EN')
L.w(src['port'], g['CLK'])
d = L.dff(290, 110, 'd_en')
L.w(g['Q'], d['D'])
out = L.port(400, 110, 'PIX_CLK_OUT', 'out')
L.w(d['Q'], out['port'])
W = p.wave
W.ruler(8)
W.highlight(3, 5)
W.mark(3, 'en')
W.row('DCLK', clk(range(8)), prov='trace')
W.row('DEMO_EN', step_segs('0000001111111111', 8, spc=2), CTL, prov='static')
W.bus('DATA[7:0]', [(0, 3, '3C'), (3, 5, 'A5'), (5, 6, '1E'), (6, 8, '0F')], BLUE, prov='trace')
W.row('PIX_CLK_OUT', [(0, 3, 0)] + clk(range(3, 8)), TEAL, prov='trace')
# REPLACE HERE: footnotes <= 4 lines, each a fact with file:line
p.foot(['DEMO fact: enable registered before the gate (demo.v:10)',
        'DEMO fact: PIX_CLK_OUT = ICG(DCLK, DEMO_EN) (demo.v:20)',
        'trace：DEMO 采样（未重跑）；灰标 = RTL 静态推导，未仿真'])

# =============================================================== panel (1,0)
# REPLACE HERE: waveform-only panel -- no circuit, the rows carry the content
p = k.panel(1, 0, 'DEMO / Wave only', 'SP = 0 / R_DEMO = 0', 'DEMO trace：i = T，T0..T13（每拍 2 采样）')
p.logic.caption('DEMO: no circuit in this panel, waveform carries the content')
W = p.wave
W.ruler(14)
W.highlight(4, 6)
W.mark(4, 'set')
W.mark(9, 'clr')
W.row('DCLK', clk(range(14)), prov='trace')
W.row('CFG_DONE', [(0, 4, 0), (4, 14, 1)], TEAL, prov='static')
W.bus('PACK_STATE', [(0, 4, 'CFG0'), (4, 9, 'CFG1'), (9, 14, 'PIX')], BLUE, prov='trace')
W.row('VALID', [(0, 4, 'x'), (4, 5, 0), (5, 6, 1), (6, 7, 0), (7, 8, 1), (8, 9, 0), (9, 14, 'x')])
W.row('DATA_START', [(0, 9, 0), (9, 9.5, 1), (9.5, 14, 0)], CTL, prov='trace')
W.bus('DATA[23:0]', [(0, 2, '00000'), (2, 4, '171F15'), (4, 6, '9159E0'), (6, 8, 'A2B3C4'),
                     (8, 10, '84B789'), (10, 12, '37B537'), (12, 14, '0FA7AF')], TEAL, prov='trace')
p.foot(['DEMO fact: placeholder row set (demo.v:30)'])

# =============================================================== panel (2,0)
# REPLACE HERE: second time window -- late cycles after the main window, axis broken
p = k.panel(2, 0, 'DEMO / Late window', 'SP = 0 / DEMO',
            'DEMO：主窗 T0..T7，断轴后接待看拍 T116..T123', tint='green')
L = p.logic
h = L.port(24, 110, 'hold_req', 'in')
b = L.buf(150, 110)
L.w(h['port'], b['A'])
o = L.port(250, 110, 'PIX_CLK_OUT', 'out')
L.w(b['Y'], o['port'])
W = p.wave
W.ruler(8)
W.window(116, 124)
W.highlight(118, 120)
W.mark(117, 'release')
W.row('DCLK', clk(list(range(8)) + list(range(116, 124))), prov='trace')
W.row('hold_req', [(0, 3, 0), (3, 8, 1), (116, 118, 1), (118, 124, 0)], CTL, prov='static')
W.bus('data_cnt', [(0, 4, '0'), (4, 8, '1'), (116, 118, '29'), (118, 120, '2A'), (120, 124, '30')], BLUE, prov='trace')
W.row('PIX_CLK_OUT', [(0, 3, 0)] + clk(range(3, 8)) + [(116, 117, 0)] + clk(range(117, 124)), TEAL,
      prov='trace')
p.foot(['DEMO fact: clock released 2 cycles after hold_req falls (demo.v:61)',
        'DEMO fact: T116-T123 = tail of the same trace, axis broken (demo.v:70)'])

# =============================================================== panel (0,1)
# REPLACE HERE: comparator / condition card feeding a gate
p = k.panel(0, 1, 'DEMO / Compare', 'SP = 0 / DEMO', 'DEMO：比较条件卡 -> ICG 使能', tint='blue')
L = p.logic
c = L.cmp_(24, 150, 'data_cnt <= mid+1')
d = L.dff(250, 150, 'en_pre')
L.ctrl(c['out'], (230, 150), d['D'], text='')
g = L.icg(340, 100)
L.ctrl(d['Q'], (312, 150), (312, 91), g['EN'], text='en')
src = L.port(150, 100, 'DCLK', 'in')
L.w(src['port'], (316, 100), (316, 110), g['CLK'])
out = L.port(430, 100, 'PIX_CLK', 'out')
L.w(g['Q'], out['port'])
W = p.wave
W.ruler(10)
W.highlight(4, 6)
W.mark(4, 'cmp true')
W.row('DCLK', clk(range(10)), prov='trace')
W.bus('data_cnt', [(0, 4, '00'), (4, 6, '01'), (6, 10, '10')], BLUE, prov='trace')
W.row('en', [(0, 4, 0), (4, 10, 1)], CTL, prov='static')
W.row('PIX_CLK_OUT', [(0, 4, 0)] + clk(range(4, 10)), TEAL, prov='trace')
p.foot(['DEMO fact: en_pre <= data_cnt <= mid+1 (demo.v:41)',
        'DEMO fact: PIX_CLK = ICG(DCLK, en) (demo.v:52)'])

# =============================================================== panel (1,1)
# REPLACE HERE: gate chain with region tags; tag cards expose top / bottom ports
p = k.panel(1, 1, 'DEMO / Gate chain', 'SP = 0 / I_DEMO = 111', 'DEMO：INV -> AND -> DFF，OR 在结点汇入', tint='green')
L = p.logic
p1 = L.port(24, 100, 'DCLK', 'in')
iv = L.inv(150, 100)
L.w(p1['port'], iv['A'])
g = L.and2(250, 100)
L.w(iv['Y'], (220, 100), (220, 90), g['A'])
tg = L.port(24, 170, 'DEMO_CLKGEN', 'tag')
L.ctrl(tg['out'], (150, 170), (236, 170), (236, 110), g['B'], text='EN_CFG')
o = L.or2(250, 212)
p2 = L.port(24, 212, 'I_KEEP', 'in')
L.w(p2['port'], (236, 212), (236, 202), o['A'])
L.w(g['Y'], (330, 100))
L.dot(330, 100)
L.w(o['Y'], (330, 212), (330, 100))
L.net_label(338, 112, 'tap')
d = L.dff(400, 140, 'd_gate')
L.w((330, 100), (330, 140), d['D'])
p3 = L.port(500, 140, 'DCLK_DATA', 'out')
L.w(d['Q'], p3['port'])
W = p.wave
W.ruler(12)
W.row('DCLK_SE', clk(range(12)), prov='trace')
W.row('DCLK_DATA', [(0, 2, 0)] + clk(range(2, 12)), TEAL, prov='static')
p.foot(['DEMO fact: AND output is the DFF input (demo.v:41)',
        'DEMO fact: OR input I_KEEP forces the tap (demo.v:52)'])

# =============================================================== panel (2,1)
# REPLACE HERE: rows decoded from a sample sequence (step_segs); spc = samples per cycle
SAMPLES = '0000111100001111'            # DEMO: 8 cycles x 2 samples / cycle
p = k.panel(2, 1, 'DEMO / Samples', 'SP = 1 / DEMO', 'DEMO：由采样序列解码的 step 行（align=edge）')
p.logic.caption('DEMO: every row below is decoded from a sample sequence')
W = p.wave
W.ruler(8)
W.row('sig_a', step_segs(SAMPLES, 8, spc=2), prov='trace')
W.row('sig_a_mid', step_segs(SAMPLES, 8, spc=2, align='mid'), CTL, prov='static')
W.row('sig_b', step_segs('0T1x10T0', 8, spc=1), TEAL, prov='trace')
p.foot(['DEMO fact: step_segs(samples, cycles, spc, align) (demo.v:80)',
        'DEMO fact: T / x = not on this time scale (demo.v:81)'])

k.footer(FOOT_L, FOOT_R)      # one line under the grid: left = source, right = disclaimer

# ---- save: renders waves, runs the self-check, writes work/<name>.* ----
n = k.save(ROOT)
print('%s: %d shapes, %d x %d logical px' % (NAME, n, k.W, k.H))
# ymzhu 2026-12-22 19:22
