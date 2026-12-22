"""panel_kit.py -- panel-style engineering sheet kit (visio-eng-diagram template).

One page = a grid of equal-size panels (e.g. 3 columns x 2 rows).  Each panel is
self-contained and carries its own facts, so a sheet needs almost no prose:

    bold title ................. right grey condition ......... one grey note line
    upper zone: small gate-level circuit (ICG / INV / DFF / AND / MUX, red control)
    lower zone: cycle-ruled waveform (T0..Tn grid, hexagon buses, pale highlight)
    bottom: at most 4 small footnote lines (file:line style)

White background, thin black lines, colour only for start cards (light blue),
region tags (light green), control nets (red) and the pale-yellow highlight band.
The same coordinates are written as native Visio page XML (.vsdx) and drawn by
Pillow at 2x (.png).  Import order matters: ngstyle before drawing (done here).

Public API (18 names)
---------------------
Panels(name, cols, rows, page_title_left, page_title_right,
       col_w=660, row_h=520, logic_h=190)
    .panel(col, row, title, cond='', note='', logic_h=None, tint=None) -> Panel
    .check_layout() -> list[str]      problems found in the recorded geometry
    .save(root) -> int                writes work/<name>.vsdx/.png/geom_<name>.json
Panel attributes
    p.logic : LogicZone   p.wave : Wave    p.foot(lines)
LogicZone (panel-local coordinates, origin = panel top-left; thin 1.4 lines)
    .caption(text)
    .port(x, y, text, kind='in'|'out'|'tag', fill=None) -> {'box': (x0,y0,x1,y1), 'port': (x,y)|None}
    .icg(x, y, name='', ena='')   -> ports {'EN', 'CLK', 'Q'}     (y = output axis)
    .inv(x, y) / .buf(x, y)       -> {'A': (x,y), 'Y': (x_out,y)}
    .and2(x, y) / .or2(x, y)      -> {'A': (x,y-10), 'B': (x,y+10), 'Y': (x_out,y)}
    .dff(x, y, name, clk='', rst='', reset_val='') -> {'D','Q'}   (y = D/Q axis)
    .mux2(x, y, sel='', i0='', i1='') -> {'I0': (x,y-10), 'I1': (x,y+10), 'Y': (x_out,y)}
    .w(*pts)        black orthogonal wire
    .ctrl(*pts, text='')  red control wire, text above the longest run
    .dot(x, y)      junction     .net_label(x, y, text, align='l'|'c'|'r', color=INK, bold=False)
Wave (time axis in cycles; call highlight()/mark() in any order, all rows first)
    .ruler(n_cycles, labels='T{}')     cycles 0..n, labels at every even cycle
    .row(name, segs, color=INK)        segs=[(t0,t1,level)], level 0/1/'x' (flat)
    .bus(name, segs, color=BLUE)       segs=[(t0,t1,text)] hexagon value pieces
    .pulse(name, cycles, color=INK)   cycles = count or contiguous list; high first half
    .highlight(t0, t1)                 pale yellow band under everything
    .mark(t, text)                     small note above the ruler
segs must tile 0..n with no gap and no overlap (checked, raises ValueError).
Panel.foot(lines) raises ValueError when more than 4 lines.

v2 additions
------------
Panels(..., footer_h=FOOT_H, prov_note='') + .footer(left, right)   one page footer line
Panels.layered / .label_snap          z-ordered layers / net-label proximity check (px, 0 = off)
Panels attributes  footer_h, prov_note
LogicZone.ena(x, y, name, dx=-18)     red enable name + stub on the ICG latch
LogicZone.cmp_(x, y, text)            comparator / condition card with in/out ports
port() -> {'box', 'port', 'in', 'out', 'top', 'bottom'}
Wave.window(t0, t1)                   second time window after T0..Tn (broken axis)
Wave.row/bus/pulse(..., prov=...)     'static' -> grey ' 静' after the row name
Wave.set_pitch(px)                    row pitch; amplitude = pitch * 0.275 (peak-peak 0.55)
step_segs(samples, cycles=None, spc=None, align='edge', xchars='Tx')   module level
check_geometry() also tests: wire through symbol, net label far from line,
row name alignment, clear space between neighbouring rows, axis-break segments.

Layout constants: Wave.NAME_SIZE = 13, Wave.VAL_SIZE = 12, Wave.T_SIZE = 12,
Wave.ROW_PITCH = 23, Wave.AMP = 9, Wave.BUS_HALF = 15, Wave.NAME_W = 150,
Foot size 12.5 / pitch 18, LogicZone label sizes 10.5-12.5.

Usage: k = Panels('sheet', 3, 2, 'left title', 'right meta'); p = k.panel(0, 0, ...)
       ...; k.save(ROOT).  The script chdir()s to ROOT (library writes work/).
"""
import json
import os
import sys
from math import cos, sin, pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import ngstyle as S  # noqa: E402  (must be imported before drawing)
import drawing as D  # noqa: E402

INK, BLUE, CTL, TEAL, DIM, WHITE = S.INK, S.BLUE, S.CTL, S.TEAL, S.DIM, S.WHITE
GRID1, GRID2 = '#CCD9E4', '#EEF1F3'
HL_FILL, HL_EDGE = '#FFF2D3', '#D38C54'
CARD_IN, CARD_TAG, CARD_OUT = S.CYAN, D.lime, '#F0F3F6'
BUS_FILL_BLUE, BUS_FILL_GREEN = S.CYAN, '#F0F8F3'
TINT_BLUE, TINT_GREEN = '#F6FAFD', '#F5FBF8'

HDR_H, MARGIN, GAP = 78, 24, 22
LW = 1.4                       # thin line weight for circuits
MAX_FOOT = 4
FOOT_SIZE, FOOT_PITCH = 12.5, 18
FOOT_H = 40                      # height reserved by Panels(footer_h=FOOT_H)
STATIC_TAG, STATIC_NAME, STATIC_TRACE = ' 静', '#7B8792', '#8C97A1'
BREAK_W = 26                     # gap of the broken time axis between two windows


def step_segs(samples, cycles=None, spc=None, align='edge', xchars='Tx'):
    """Build step `segs` from a per-sample sequence (one char / int per sample).

    samples : str or list of single chars / ints, read left to right in time
    cycles  : number of cycles the sequence covers (default: len // spc)
    spc     : samples per cycle (default: len // cycles); e.g. 2 for a trace
              sampled after the rising and after the falling edge, 1 for one
              sample per cycle
    align   : 'edge' = sample i is the value from its own sample time i/spc
              (step drawn on the sample time = local build_clock_panels.py rule);
              'mid'  = sample i is the value around the cycle centre, step drawn
              half a sample later (first/last interval clipped to 0..cycles)
    xchars  : characters meaning "not on this time scale / unknown" -> level 'x'
    Adjacent equal levels are merged; the result tiles 0..cycles exactly.
    """
    code = samples if isinstance(samples, str) else ''.join(str(c) for c in samples)
    if spc is None and cycles is None:
        spc, cycles = 1, len(code)
    elif spc is None:
        spc = len(code) // int(cycles)
    elif cycles is None:
        cycles = len(code) // int(spc)
    spc, cycles = int(spc), int(cycles)
    if spc < 1 or spc * cycles != len(code):
        raise ValueError('step_segs: %d samples do not tile %d cycles x %d per cycle' % (len(code), cycles, spc))
    segs, prev = [], None
    for i, ch in enumerate(code):
        lv = 'x' if ch in xchars else int(ch)
        a = i / spc + (0.5 / spc if align == 'mid' else 0.0)
        b = min(float(cycles), a + 1.0 / spc)
        a = max(0.0, a)
        if segs and prev == lv:
            segs[-1] = (segs[-1][0], b, lv)
        else:
            segs.append((a, b, lv))
        prev = lv
    if segs:
        segs[0] = (0.0, segs[0][1], segs[0][2])
    return segs


# --------------------------------------------------------------------------- #
# geometry helpers (shared by the kit and by verify scripts on the geom JSON)
# --------------------------------------------------------------------------- #
def _seg_hits_box(a, b, box, inset=1.0):
    """True when the open segment a-b passes through the box interior."""
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset
    if x1 <= x0 or y1 <= y0:
        return False
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return (t1 - t0) * (abs(dx) + abs(dy)) > 2.0


def _overlap(b1, b2, tol=1.5):
    return (min(b1[2], b2[2]) - max(b1[0], b2[0]) > tol
            and min(b1[3], b2[3]) - max(b1[1], b2[1]) > tol)


def check_geometry(geom):
    """Return a list of problem strings for a recorded geometry dict (empty = ok).

    Checks: every text inside its panel, no text/text overlap, no text crossed
    by a wire / waveform trace / highlight edge, no text over a foreign symbol
    body, waveform segments tile 0..n.  Pure data: verify scripts can re-run it
    on work/geom_<name>.json without drawing.
    """
    out = []
    geom['panels'] = {int(k): v for k, v in geom['panels'].items()}   # JSON turns keys into strings
    items = geom['items']
    texts = [it for it in items if it['kind'] == 'text']
    for t in texts:
        if t['panel'] < 0:
            px0, py0, px1, py1 = 0, 0, geom['page'][0], geom['page'][1]
        else:
            px0, py0, px1, py1 = geom['panels'][t['panel']]
        b = t['box']
        if b[0] < px0 - 1 or b[1] < py0 - 1 or b[2] > px1 + 1 or b[3] > py1 + 1:
            out.append(f"text out of panel: {t['text']!r}")
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if a['panel'] == b['panel'] and _overlap(a['box'], b['box']):
                out.append(f"text overlap: {a['text']!r} / {b['text']!r}")
    for t in texts:
        for it in items:
            if it is t or it.get('panel') != t['panel'] or t['panel'] < 0:
                continue
            if it['kind'] in ('wire', 'trace') and _seg_hits_box(it['a'], it['b'], t['box']):
                out.append(f"text on {it['kind']}: {t['text']!r}")
            elif it['kind'] == 'sym' and it['id'] != t.get('host') and _overlap(it['box'], t['box'], 0.5):
                out.append(f"text over symbol: {t['text']!r}")
    # wires must not run through a symbol body (touching an edge is fine)
    for wg in items:
        if wg['kind'] != 'wire':
            continue
        for it in items:
            if it['kind'] == 'sym' and it['name'] != 'Bus' and it.get('panel') == wg['panel'] \
                    and _wire_crosses(wg, it):
                out.append(f"wire through symbol {it['name']}: {wg['a']}->{wg['b']}")
    # net labels should sit next to a wire / control line of the same panel
    wires = [it for it in items if it['kind'] in ('wire', 'trace')]
    for t in texts:
        if t.get('role') != 'net' or geom.get('label_snap', 0) <= 0:
            continue
        b = t['box']
        d = min((_box_seg_dist(b, w['a'], w['b']) for w in wires if w.get('panel') == t['panel']), default=1e9)
        if d > geom['label_snap']:
            out.append(f"net label far from any line ({d:.0f}px): {t['text']!r}")
    # a wave row name must be centred on the y of its trace
    for t in texts:
        if t.get('row_y') is not None and abs((t['box'][1] + t['box'][3]) / 2 - t['row_y']) > 1.0:
            out.append(f"row name not aligned with its row: {t['text']!r}")
    # neighbouring wave rows keep clear space (>= row_gap x the smaller peak-to-peak)
    for w in geom['waves']:
        rr = sorted(w.get('rows', []), key=lambda r: r[2])
        for a, b in zip(rr, rr[1:]):
            gap = (b[2] - b[3]) - (a[2] + a[3])
            need = geom.get('row_gap', 0.4) * 2 * min(a[3], b[3])
            if gap < need - 1e-6:
                out.append(f"wave rows too close ({gap:.1f}px < {need:.1f}px): {a[0]!r} / {b[0]!r}")
    # segments tile every time window exactly, nothing in the axis break
    for w in geom['waves']:
        n = w['n']
        wins = [tuple(x) for x in w.get('windows', [[0, n]])]
        for name, segs in w['segs']:
            for a, b in wins:
                pos = float(a)
                for s in segs:
                    if s[1] <= a + 1e-9 or s[0] >= b - 1e-9:
                        continue
                    if abs(s[0] - pos) > 1e-9:
                        out.append(f"wave gap/overlap at t={s[0]} in {name!r}")
                    pos = s[1]
                if abs(pos - b) > 1e-9:
                    out.append(f"wave {name!r} ends window {a:g}-{b:g} at t={pos}")
            for s in segs:
                if not any(s[0] >= a - 1e-9 and s[1] <= b + 1e-9 for a, b in wins):
                    out.append(f"wave {name!r} has a segment in the axis break: {s[:2]}")
    return out


def _wire_crosses(wg, sym):
    """True when a recorded wire segment runs through a symbol body.  Allowed:
    a polyline end inside the body (pin entry) and a horizontal wire on the
    symbol axis entering left and leaving right (net drawn behind the body)."""
    a, b, box = wg['a'], wg['b'], sym['box']
    if not _seg_hits_box(a, b, box, inset=2.0):
        return False
    if any(box[0] - 0.5 <= e[0] <= box[2] + 0.5 and box[1] - 0.5 <= e[1] <= box[3] + 0.5 for e in wg.get('ends', [])):
        return False
    ax = sym.get('axis')
    if ax is not None and a[1] == b[1] and abs(a[1] - ax) <= 2.0 \
            and a[0] <= box[0] + 2.0 and b[0] >= box[2] - 2.0:
        return False
    return True


def _box_seg_dist(box, a, b):
    """Distance from a text box to a segment (0 when they touch / cross)."""
    best = 1e9
    xs = (box[0], box[2])
    ys = (box[1], box[3])
    for i in range(41):
        t = i / 40.0
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        dx = max(xs[0] - x, 0.0, x - xs[1])
        dy = max(ys[0] - y, 0.0, y - ys[1])
        best = min(best, (dx * dx + dy * dy) ** 0.5)
    return best


# --------------------------------------------------------------------------- #
# page
# --------------------------------------------------------------------------- #
class Panels:
    layered = False      # True: wires under symbol bodies, labels on top (z-ordered layers)
    label_snap = 0        # > 0: net labels farther than this (px) from any line are reported
    prov_note = ''       # appended to the right footer text by footer()
    footer_h = 0

    def __init__(self, name, cols, rows, page_title_left, page_title_right,
                 col_w=660, row_h=520, logic_h=190, footer_h=0, prov_note=''):
        self.footer_h, self.prov_note, self.label_snap = footer_h, prov_note, 0
        self.name, self.cols, self.rows = name, cols, rows
        self.col_w, self.row_h, self.logic_h = col_w, row_h, logic_h
        self.W = MARGIN * 2 + cols * col_w + (cols - 1) * GAP
        self.H = HDR_H + rows * row_h + (rows - 1) * GAP + MARGIN + footer_h
        D.begin(name, '', self.W, self.H)
        # D.begin() painted the template header; replace it by a one-line bar.
        D.shapes.clear()
        D.pen.rectangle([0, 0, self.W * 2, self.H * 2], fill='white')
        self.items, self.panels, self.waves, self._panellist = [], {}, [], []
        self._nid = 0
        self._text(MARGIN, 34, page_title_left, 24, 'l', True, INK, None)
        self._text(self.W - MARGIN, 36, page_title_right, 14, 'r', False, DIM, None)
        S.wire((MARGIN, 60), (self.W - MARGIN, 60), c=INK, weight=2.0)

    # -- recording helpers ------------------------------------------------- #
    def _next(self):
        self._nid += 1
        return 'n%d' % self._nid

    def _text(self, x, y, t, size, align, bold, color, panel, host=None, role=None, row_y=None,
              defer=None):
        if defer is None:
            S.label(x, y, t, size, color, align, bold)
        else:
            defer.append((x, y, t, size, color, align, bold))
        tw = S.measure(t, size, bold) if t else 0.0
        cx = x + {'c': 0.0, 'l': tw / 2, 'r': -tw / 2}[align]
        hh = size * 0.575
        it = dict(kind='text', id=self._next(), text=t, size=size,
                  box=(cx - tw / 2, y - hh, cx + tw / 2, y + hh),
                  panel=panel.index if panel else -1, host=host, role=role, row_y=row_y)
        self.items.append(it)
        return it['id']

    # -- public ----------------------------------------------------------- #
    def panel(self, col, row, title, cond='', note='', logic_h=None, tint=None):
        p = Panel(self, col, row, title, cond, note,
                  self.logic_h if logic_h is None else logic_h, tint)
        self._panellist.append(p)
        return p

    def footer(self, left, right):
        """One page footer line (left = data source, right = disclaimer).  Needs footer_h=FOOT_H."""
        if self.footer_h <= 0:
            raise ValueError('footer(): construct Panels(..., footer_h=FOOT_H) first')
        y = self.H - self.footer_h / 2 + 8
        S.wire((MARGIN, self.H - self.footer_h + 4), (self.W - MARGIN, self.H - self.footer_h + 4), c='#B8C4CE', weight=1.0)
        self._text(MARGIN, y, left, 12.5, 'l', False, DIM, None)
        if self.prov_note:
            right = right + ' · ' + self.prov_note
        self._text(self.W - MARGIN, y, right, 12.5, 'r', False, DIM, None)

    def check_layout(self):
        return check_geometry(self.geometry())

    def geometry(self):
        return dict(page=[self.W, self.H], panels={p.index: p.box for p in self._panellist},
                    items=self.items, waves=self.waves, label_snap=self.label_snap)

    def save(self, root):
        """Render wave zones, self-check, write work/<name>.vsdx/.png + geom json."""
        root = Path(root)
        for p in self._panellist:
            p.logic.flush()
        os.chdir(root)
        (root / 'work').mkdir(exist_ok=True)
        for p in self._panellist:
            p.wave.render()
        geom = self.geometry()
        problems = check_geometry(geom)
        with open(root / 'work' / ('geom_%s.json' % self.name), 'w', encoding='utf-8') as f:
            json.dump(geom, f, ensure_ascii=False, indent=1)
        S.finish(self.name, root / 'work')
        for pr in problems:
            print('  [layout]', pr)
        print('layout check:', 'ok' if not problems else '%d problem(s)' % len(problems))
        return D.seq


# --------------------------------------------------------------------------- #
# panel
# --------------------------------------------------------------------------- #
class Panel:
    def __init__(self, kit, col, row, title, cond, note, logic_h, tint):
        k = self.kit = kit
        self.index = len(k._panellist)
        self.ox = MARGIN + col * (k.col_w + GAP)
        self.oy = HDR_H + row * (k.row_h + GAP)
        self.box = (self.ox, self.oy, self.ox + k.col_w, self.oy + k.row_h)
        self.logic_h = logic_h
        if tint == 'blue':
            S.poly([(self.ox + 8, self.oy + 58), (self.ox + k.col_w - 8, self.oy + 58),
                    (self.ox + k.col_w - 8, self.oy + 62 + logic_h), (self.ox + 8, self.oy + 62 + logic_h),
                    (self.ox + 8, self.oy + 58)], None, 0, TINT_BLUE, 'Tint')
        k._text(self.ox + 14, self.oy + 22, title, 20, 'l', True, INK, self)
        if cond:
            k._text(self.ox + k.col_w - 14, self.oy + 22, cond, 13.5, 'r', False, DIM, self)
        if note:
            k._text(self.ox + 14, self.oy + 46, note, 13, 'l', False, DIM, self)
        self.logic = LogicZone(self, 60, 60 + logic_h)
        self.wave = Wave(self, 84 + logic_h)
        self._foot = []

    def foot(self, lines):
        if len(lines) > MAX_FOOT:
            raise ValueError('foot(): at most %d lines, got %d' % (MAX_FOOT, len(lines)))
        if self._foot:
            raise ValueError('foot() may be called once')
        for i, t in enumerate(lines):
            y = self.oy + self.kit.row_h - 14 - (len(lines) - 1 - i) * FOOT_PITCH
            self.kit._text(self.ox + 14, y, t, FOOT_SIZE, 'l', False, DIM, self)
        self._foot = list(lines)


# --------------------------------------------------------------------------- #
# logic zone: small gate-level symbols in panel-local coordinates
# --------------------------------------------------------------------------- #
class LogicZone:
    def __init__(self, panel, y0, y1):
        self.p, self.k = panel, panel.kit
        self.y0, self.y1 = y0, y1
        self._sym = 0
        # draw layers: wires (bottom) -> symbol bodies / overlays -> texts, so a wire
        # never shows through an opaque body and a body never hides its own label
        self._wires, self._texts, self._body = [], [], []

    def _now(self):
        """True when everything is drawn immediately in call order (Panels.layered off)."""
        return not getattr(self.k, 'layered', False)

    def _over(self, draw):
        """Symbol overlay (triangle, bubble, dot): now, or in the body layer."""
        if self._now():
            draw()
        else:
            self._body.append(draw)

    def flush(self):
        """Draw the deferred layers (called by Panels.save)."""
        for pts, color in self._wires:
            S.wire(*[(self.X(x), self.Y(y)) for x, y in pts], c=color, weight=LW)
        self._wires = []
        for f in self._body:
            f()
        self._body = []
        for x, y, t, size, color, align, bold in self._texts:
            S.label(x, y, t, size, color, align, bold)
        self._texts = []

    def X(self, x):
        return self.p.ox + x

    def Y(self, y):
        return self.p.oy + y

    def _text(self, x, y, t, size, align, bold, color, host=None, role=None):
        if t:
            return self.k._text(self.X(x), self.Y(y), t, size, align, bold, color, self.p, host, role=role,
                               defer=None if self._now() else self._texts)

    def _symbol(self, box, name, pts=None, fill=WHITE, axis=None):
        """Draw a symbol body and record its box; returns the host id."""
        self._sym += 1
        if pts:
            draw = lambda pts=pts, fill=fill, name=name: S.poly(
                [(self.X(x), self.Y(y)) for x, y in pts], INK, LW, fill, name)
            self._over(draw)
        x0, y0, x1, y1 = box
        it = dict(kind='sym', id=self.k._next(), name=name, panel=self.p.index,
                  box=(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)),
                  axis=None if axis is None else self.Y(axis))
        self.k.items.append(it)
        return it['id']

    def _wire(self, pts, color, kind='wire'):
        if self._now():
            S.wire(*[(self.X(x), self.Y(y)) for x, y in pts], c=color, weight=LW)
        else:
            self._wires.append((list(pts), color))
        for a, b in zip(pts, pts[1:]):
            self.k.items.append(dict(kind=kind, panel=self.p.index,
                                     a=(self.X(a[0]), self.Y(a[1])), b=(self.X(b[0]), self.Y(b[1])),
                                     ends=[(self.X(pts[0][0]), self.Y(pts[0][1])), (self.X(pts[-1][0]), self.Y(pts[-1][1]))]))

    # -- text ------------------------------------------------------------- #
    def caption(self, text):
        self._text(14, self.y0 + 9, text, 12.5, 'l', False, DIM)

    def net_label(self, x, y, text, align='l', color=INK, bold=False, size=11.5):
        """Signal name next to a wire (role 'net' -> the label-snap check applies)."""
        self._text(x, y, text, size, align, bold, color, role='net')

    def ena(self, x, y, name, dx=-18):
        """Named enable / control entry: red name above a short red stub.
        With an ICG's (x, y) the stub lands on the latch (default dx = -18)."""
        self._text(x + dx, y - 34, name, 11.5, 'c', False, CTL, role='net')
        self._wire([(x + dx, y - 26), (x + dx, y - 18)], CTL, 'wire')

    def cmp_(self, x, y, text, fill=None):
        """Comparator / condition card ("data_cnt <= mid+1"); green tag with in/out ports."""
        c = self.port(x, y, text, 'tag', fill)
        return c

    # -- wires ------------------------------------------------------------- #
    def w(self, *pts):
        self._wire(pts, INK)

    def ctrl(self, *pts, text=''):
        self._wire(pts, CTL, 'wire')
        if text:
            a, b = max(zip(pts, pts[1:]), key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
            if a[1] == b[1]:
                self._text((a[0] + b[0]) / 2, a[1] - 11, text, 11.5, 'c', False, CTL)
            else:
                self._text(a[0] + 6, (a[1] + b[1]) / 2, text, 11.5, 'l', False, CTL)

    def dot(self, x, y):
        self._over(lambda: S.disc(self.X(x), self.Y(y), 3.5, INK))

    # -- symbols ----------------------------------------------------------- #
    def port(self, x, y, text, kind='in', fill=None):
        """Small start card (in: light blue) / region tag (tag: light green) / output card.
        'in' and 'tag' start at x and leave a port on the right edge; 'out' starts at x
        (port on the left edge) and extends to the right."""
        w = S.measure(text, 12.5, True) + 18
        x0 = x
        box = (x0, y - 12, x0 + w, y + 12)
        col = fill or {'in': CARD_IN, 'tag': CARD_TAG, 'out': CARD_OUT}[kind]
        host = self._symbol(box, 'Port', [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3]), (box[0], box[1])], col)
        self._text(x0 + w / 2, y, text, 12.5, 'c', True, INK, host)
        port = None if kind == 'tag' else (box[0], y) if kind == 'out' else (box[2], y)
        x0, y0, x1, y1 = box
        return {'box': box, 'port': port, 'in': (x0, y), 'out': (x1, y),
                'top': ((x0 + x1) / 2, y0), 'bottom': ((x0 + x1) / 2, y1)}

    def _and_body(self, x, y):
        pts = [(x, y - 20), (x + 24, y - 20)]
        pts += [(x + 24 + 20 * sin(i * pi / 24), y - 20 * cos(i * pi / 24)) for i in range(1, 24)]
        pts += [(x + 24, y + 20), (x, y + 20), (x, y - 20)]
        return pts

    def and2(self, x, y):
        self._symbol((x, y - 20, x + 44, y + 20), 'AND2', self._and_body(x, y), axis=y)
        return {'A': (x, y - 10), 'B': (x, y + 10), 'Y': (x + 44, y)}

    def or2(self, x, y):
        pts = [(x + 10 * ((i / 15.0) - 1) ** 2, y - 20 + 40 * i / 30.0) for i in range(31)]
        pts += [(x + 10 + 34 * cos(pi / 2 - j * pi / 30), y + 20 * sin(pi / 2 - j * pi / 30)) for j in range(31)]
        self._symbol((x, y - 20, x + 44, y + 20), 'OR2', pts, axis=y)
        for yy in (y - 10, y + 10):
            self._over(lambda yy=yy: S.wire((self.X(x), self.Y(yy)), (self.X(x + 2.5), self.Y(yy)), c=INK, weight=LW))
        return {'A': (x, y - 10), 'B': (x, y + 10), 'Y': (x + 44, y)}

    def inv(self, x, y):
        self._symbol((x, y - 11, x + 22, y + 11), 'INV',
                     [(x, y - 11), (x + 22, y), (x, y + 11), (x, y - 11)], axis=y)
        self._over(lambda: S.disc(self.X(x + 26), self.Y(y), 4, WHITE, INK, 1.2))
        return {'A': (x, y), 'Y': (x + 30, y)}

    def buf(self, x, y):
        self._symbol((x, y - 12, x + 26, y + 12), 'BUF',
                     [(x, y - 12), (x + 26, y), (x, y + 12), (x, y - 12)], S.PALE, axis=y)
        return {'A': (x, y), 'Y': (x + 26, y)}

    def icg(self, x, y, name='', ena=''):
        """Integrated clock gate: latch trapezoid on the enable, AND body.  y = output axis."""
        trap = [(x - 30, y - 19), (x - 6, y - 13), (x - 6, y - 7), (x - 30, y + 1), (x - 30, y - 19)]
        self._symbol((x - 30, y - 19, x - 6, y + 1), 'ICG_Latch')
        host = self._symbol((x, y - 20, x + 44, y + 20), 'ICG', self._and_body(x, y), axis=y)
        self._over(lambda: S.poly([(self.X(a), self.Y(b)) for a, b in trap], INK, LW, WHITE, 'Latch'))
        self._text(x + 22, y + 30, 'ICG', 11, 'c', True, TEAL, host)
        if name:
            self._text(x + 50, y - 10, name, 12, 'l', True, INK)
        if ena:
            self._text(x - 36, y - 9, ena, 11.5, 'r', False, CTL)
        return {'EN': (x - 30, y - 9), 'CLK': (x, y + 10), 'Q': (x + 44, y)}

    def dff(self, x, y, name, clk='', rst='', reset_val=''):
        """Small D flip-flop, y = D/Q axis, box 54 x 44, clock left-bottom, reset right-bottom."""
        host = self._symbol((x, y - 22, x + 54, y + 22), 'DFF',
                            [(x, y - 22), (x + 54, y - 22), (x + 54, y + 22), (x, y + 22), (x, y - 22)], S.PALE, axis=y)
        self._text(x + 9, y, 'D', 11, 'c', True, BLUE, host)
        self._text(x + 45, y, 'Q', 11, 'c', True, BLUE, host)
        self._text(x + 27, y - 32, name, 12, 'c', True, INK)
        self._over(lambda: S.poly([(self.X(x + 6), self.Y(y + 22)), (self.X(x + 18), self.Y(y + 22)), (self.X(x + 12), self.Y(y + 15))], INK, 1.2, WHITE, 'Clk'))
        self._over(lambda: S.disc(self.X(x + 42), self.Y(y + 22), 3.5, WHITE, INK, 1.2))
        if clk:
            self._text(x + 20, y + 34, clk, 11, 'r', False, BLUE)
        if rst:
            self._text(x + 36, y + 34, rst, 11, 'l', False, CTL)
        if reset_val:
            self._text(x + 42, y + 47, reset_val, 10.5, 'c', False, CTL)
        return {'D': (x, y), 'Q': (x + 54, y)}

    def mux2(self, x, y, sel='', i0='', i1=''):
        pts = [(x, y - 20), (x + 44, y - 12), (x + 44, y + 12), (x, y + 20), (x, y - 20)]
        host = self._symbol((x, y - 20, x + 44, y + 20), 'MUX2', pts, S.GREEN, axis=y)
        self._text(x + 7, y - 10, '0', 10, 'c', True, TEAL, host)
        self._text(x + 7, y + 10, '1', 10, 'c', True, TEAL, host)
        if i0:
            self._text(x - 8, y - 19, i0, 11, 'r', False, INK)
        if i1:
            self._text(x - 8, y + 21, i1, 11, 'r', False, INK)
        self._wire([(x + 22, y + 20), (x + 22, y + 32)], CTL)
        if sel:
            self._text(x + 22, y + 42, sel, 11, 'c', True, CTL)
        return {'I0': (x, y - 10), 'I1': (x, y + 10), 'Y': (x + 44, y)}


# --------------------------------------------------------------------------- #
# wave zone: cycle-ruled waveform under the circuit
# --------------------------------------------------------------------------- #
class Wave:
    NAME_SIZE, VAL_SIZE, T_SIZE, MARK_SIZE = 13, 11, 12, 12
    # row metrics: peak-to-peak of a step row = 2 * AMP = ROW_PITCH * 2 * AMP_RATIO (0.55),
    # so two neighbouring rows keep >= 45 % of the pitch as clear space.  Change
    # the pitch with set_pitch() so the amplitude follows; line weight never scales.
    ROW_PITCH, AMP_RATIO, BUS_TIP = 24, 0.275, 6
    NAME_W = 150

    AMP = round(ROW_PITCH * AMP_RATIO, 2)
    BUS_HALF = 9.0

    @classmethod
    def set_pitch(cls, pitch):
        """Set the row pitch (px); step amplitude and bus height follow."""
        cls.ROW_PITCH = pitch
        cls.AMP = round(pitch * cls.AMP_RATIO, 2)
        cls.BUS_HALF = max(8.0, round(pitch * 0.38, 2))

    @classmethod
    def clearance(cls):
        """Clear space between two neighbouring step rows (px)."""
        return cls.ROW_PITCH - 2 * cls.AMP

    def __init__(self, panel, top):
        self.p, self.k = panel, panel.kit
        self.top = top
        self.x0 = panel.ox + self.NAME_W + 16
        self.x1 = panel.ox + panel.kit.col_w - 18
        self.n, self.fmt = None, 'T{}'
        self.win = None                  # (t0, t1) of a second time window
        self.rows, self.hl, self.marks = [], [], []

    def _ready(self):
        if self.n is None:
            raise ValueError('call wave.ruler(n) before adding rows')

    def windows(self):
        """Time windows on the axis: [(0, n)] plus the optional second window."""
        return [(0.0, float(self.n))] + ([tuple(float(v) for v in self.win)] if self.win else [])

    def window(self, t0, t1):
        """Second time window after the main one (e.g. T116-T127 after T0..T11), axis broken."""
        self.win = (float(t0), float(t1))

    def _check(self, name, segs):
        wins = self.windows()
        if any(s[1] <= s[0] for s in segs):
            raise ValueError('wave %r: empty segment' % (name,))
        for s in segs:
            if not any(s[0] >= a - 1e-9 and s[1] <= b + 1e-9 for a, b in wins):
                raise ValueError('wave %r: segment %s is not inside a time window %s' % (name, s[:2], wins))
        # segments must tile, in order, from one window edge to the next
        pos = wins[0][0]
        for a, b in wins:
            if pos < a:
                pos = a
            for s in segs:
                if s[1] <= pos + 1e-9 or s[0] >= b - 1e-9:
                    continue
                if abs(s[0] - pos) > 1e-9:
                    raise ValueError('wave %r: gap/overlap at t=%s (%r)' % (name, s[0], segs))
                pos = s[1]
        last = wins[-1][1]
        if abs(pos - last) > 1e-9 and not (len(wins) > 1 and abs(pos - self.n) < 1e-9):
            raise ValueError('wave %r ends at %s, expected %s' % (name, pos, last))

    def ruler(self, n_cycles, labels='T{}'):
        self.n, self.fmt = int(n_cycles), labels

    @staticmethod
    def _tag(prov):
        """Grey tag appended to the row name: 'static' -> ' 静'; other text -> ' <text>'."""
        if not prov or prov == 'trace':
            return ''
        return STATIC_TAG if prov == 'static' else ' ' + str(prov)

    def row(self, name, segs, color=INK, prov=None):
        self._ready()
        segs = [(float(a), float(b), c) for a, b, c in segs]
        for s in segs:
            if s[2] not in (0, 1, 'x'):
                raise ValueError('level must be 0 / 1 / %rx%r' % ("'", "'"))
        self._check(name, segs)
        self.rows.append(('row', name, segs, color, self._tag(prov)))

    def bus(self, name, segs, color=BLUE, prov=None):
        self._ready()
        segs = [(float(a), float(b), str(t)) for a, b, t in segs]
        self._check(name, segs)
        self.rows.append(('bus', name, segs, color, self._tag(prov)))

    def pulse(self, name, cycles, color=INK, prov=None):
        """Clock-style row: high in the first half of each listed cycle (count or list)."""
        self._ready()
        cs = list(range(cycles)) if isinstance(cycles, int) else list(cycles)
        segs = []
        for c in cs:
            segs += [(c, c + 0.5, 1), (c + 0.5, c + 1, 0)]
        self.row(name, segs, color, prov)

    def highlight(self, t0, t1):
        self.hl.append((float(t0), float(t1)))

    def mark(self, t, text):
        self.marks.append((float(t), text))

    def x(self, t):
        """Page x of time t; same px/cycle in both windows, axis break in between."""
        if not self.win or t <= self.n:
            return self.x0 + self.scale * t
        return self.x0 + self.scale * (self.n + BREAK_W / self.scale + (t - self.win[0]))

    def _layout(self):
        """px per cycle so that all windows and the axis break fit into x0..x1."""
        total = self.n + ((self.win[1] - self.win[0]) if self.win else 0)
        self.scale = (self.x1 - self.x0 - (BREAK_W if self.win else 0)) / total

    def render(self):
        self._ready()
        if not self.rows:
            return
        p, k = self.p, self.k
        grid_top = self.top + 30            # local y; render() adds the panel top offset
        grid_bot = grid_top + len(self.rows) * self.ROW_PITCH + 4
        self._layout()
        self.k.waves.append(dict(panel=p.index, n=self.n, windows=[list(w) for w in self.windows()],
                                 segs=[(r[1], r[2]) for r in self.rows],
                                 rows=[[r[1], r[0], p.oy + grid_top + i * self.ROW_PITCH + self.ROW_PITCH / 2,
                                        self.BUS_HALF if r[0] == 'bus' else self.AMP] for i, r in enumerate(self.rows)]))
        # highlight band first (bottom layer), then grid, then traces; band starts under the marks
        for t0, t1 in self.hl:
            xa, xb = self.x(t0), self.x(t1)
            S.poly([(xa, p.oy + self.top + 10), (xb, p.oy + self.top + 10), (xb, p.oy + grid_bot), (xa, p.oy + grid_bot), (xa, p.oy + self.top + 10)], None, 0, HL_FILL, 'Highlight')
            for xx in (xa, xb):
                S.wire((xx, p.oy + self.top + 10), (xx, p.oy + grid_bot), c=HL_EDGE, weight=1.6)
                k.items.append(dict(kind='trace', panel=p.index, a=(xx, p.oy + self.top + 10), b=(xx, p.oy + grid_bot)))
        for a, b in self.windows():
            # label pitch: every 2 cycles while a 3-4 digit label fits between grid lines
            wide = S.measure(self.fmt.format(int(b)), self.T_SIZE, True)
            every = 2 if self.scale >= wide + 12 else (4 if self.scale * 2 >= wide + 10 else 8)
            for j in range(int(a), int(b) + 1):
                xx = self.x(j)
                S.wire((xx, p.oy + self.top + 28), (xx, p.oy + grid_bot), c=GRID1 if j % 2 == 0 else GRID2, weight=1.15)
                if j % every == 0:
                    t = self.fmt.format(j)
                    # the last label hangs to the left of its grid line so it stays inside the panel
                    al = 'r' if xx + S.measure(t, self.T_SIZE, True) > self.x1 - 2 else 'l'
                    k._text(xx if al == 'r' else xx + 5, p.oy + self.top + 19, t, self.T_SIZE, al, True, DIM, p)
        if self.win:
            # axis break: two short slanted lines across the row area, no grid in the gap
            gx = (self.x(self.n) + self.x(self.win[0])) / 2
            for dx in (-3, 4):
                S.poly([(gx + dx - 4, p.oy + self.top + 26), (gx + dx + 4, p.oy + grid_bot)], INK, 1.4, None, 'Break')
        for t, text in self.marks:
            k._text(self.x(t), p.oy + self.top + 2, text, self.MARK_SIZE, 'c', True, S.AMBER_D, p)
        for i, (kind, name, segs, color, tag) in enumerate(self.rows):
            y = p.oy + grid_top + i * self.ROW_PITCH + self.ROW_PITCH / 2
            if tag:
                tw = S.measure(tag, 11, False)
                k._text(self.x0 - 10 - tw - 2, y, tag, 11, 'l', False, STATIC_NAME, p, row_y=y)
                k._text(self.x0 - 12 - tw, y, name, self.NAME_SIZE, 'r', True, color, p, row_y=y)
            else:
                k._text(self.x0 - 10, y, name, self.NAME_SIZE, 'r', True, color, p, row_y=y)
            if kind == 'row':
                self._trace(segs, color, y)
            else:
                self._pieces(segs, color, y)

    def _trace(self, segs, color, y):
        p = self.p
        hi, lo = y - self.AMP, y + self.AMP
        pts, flat, prev = [], [], None
        for a, b, lv in segs:
            xa, xb = self.x(a), self.x(b)
            if lv == 'x':
                if pts:
                    S.poly(pts, color, 1.7, None, 'Wave')
                    pts = []
                flat.append((xa, xb))
                prev = None
                continue
            yy = lo if lv == 0 else hi
            if pts and prev == lv:
                pts[-1] = (xb, yy)
            else:
                pts += [(xa, yy), (xb, yy)]
            prev = lv
            p.kit.items.append(dict(kind='trace', panel=p.index, a=(xa, yy), b=(xb, yy)))
        if pts:
            S.poly(pts, color, 1.7, None, 'Wave')
        for xa, xb in flat:
            S.poly([(xa, y), (xb, y)], color, 1.2, None, 'WaveFlat', dash=3)
            p.kit.items.append(dict(kind='trace', panel=p.index, a=(xa, y), b=(xb, y)))

    def _pieces(self, segs, color, y):
        p, k = self.p, self.p.kit
        h, tip = self.BUS_HALF, self.BUS_TIP
        fill = BUS_FILL_BLUE if color == BLUE else BUS_FILL_GREEN
        for a, b, text in segs:
            xa, xb = self.x(a), self.x(b)
            pts = [(xa, y), (xa + tip, y - h), (xb - tip, y - h), (xb, y), (xb - tip, y + h), (xa + tip, y + h), (xa, y)]
            k.items.append(dict(kind='sym', id=k._next(), name='Bus', panel=p.index,
                                box=(xa + tip, y - h + 2, xb - tip, y + h - 2)))
            host = k.items[-1]['id']
            S.poly(pts, color, 1.3, fill, 'Value')
            fs = self.VAL_SIZE
            while fs > 9 and S.measure(text, fs, True) > xb - xa - 2 * tip - 6:
                fs -= 0.5
            k._text((xa + xb) / 2, y, text, fs, 'c', True, color, p, host)

# ymzhu 2026-12-22 19:22
