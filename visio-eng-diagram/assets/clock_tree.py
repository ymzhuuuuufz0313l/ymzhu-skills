"""Draw logical clock trees with labeled nets and explicit constraint status.

This library is independent of any particular project. The optional Office
renderer consumes the same SVG primitives as the browser. All coordinates
are computed from the circuit description. See references/clock-tree.md.
"""
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
import json
from math import ceil, cos, pi, sin
import re
from typing import Callable, Optional
import unicodedata
from xml.sax.saxutils import escape, quoteattr
import xml.etree.ElementTree as ET

INK, MUTED, LINE, BG = "#15334B", "#47637A", "#B7CBD6", "#F1F6F9"
TEAL, BLUE, AMBER, RED = "#02665F", "#1C549B", "#914607", "#AF392B"
WHITE, MINT, SKY, SAND = "#FFFFFF", "#E5F5F0", "#EAF2FF", "#FFF2D9"
MONO = "Consolas, 'Liberation Mono', monospace"
SANS = "'Microsoft YaHei', 'PingFang SC', Arial, sans-serif"
SIGN = "<!-- ymzhu 2026-12-24 19:15 -->"
CSS = """@keyframes trace{0%,100%{stroke-opacity:1}45%{stroke-opacity:.35}}
@keyframes mark{0%,100%{fill-opacity:1}45%{fill-opacity:.55}}
.trace{animation:trace 2.7s ease-in-out 2}
.mark{animation:mark 2.7s ease-in-out 2}
@media (prefers-reduced-motion:reduce){.trace,.mark{animation:none}}"""


def attrs(**kw):
    return " ".join(k.replace("_", "-") + "=" + quoteattr(str(v)) for k, v in kw.items() if v is not None)


class Sheet:
    def __init__(self, w, h, title, desc):
        self.w, self.h = w, h
        self.title, self.desc = title, desc
        self.items = []
        self.rect(0, 0, w, h, WHITE)

    def xml(self, anim=False):
        label = f'<title id="title">{escape(self.title)}</title>\n<desc id="desc">{escape(self.desc)}</desc>'
        style = "<style>" + CSS + "</style>\n" if anim else ""
        header = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                  f'viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc">\n')
        return header + label + "\n" + style + "\n".join(self.items) + "\n</svg>\n" + SIGN + "\n"

    @contextmanager
    def group(self, name, **kw):
        self.items.append(f'<g {attrs(id=name, **kw)}>')
        yield
        self.items.append("</g>")

    def rect(self, x, y, w, h, fill, c=None, sw=1.5, mark=False):
        self.items.append("<rect " + attrs(x=x, y=y, width=w, height=h, fill=fill,
                          stroke=c, stroke_width=sw if c else None) + (' class="mark"' if mark else '') + "/>")

    def text(self, x, y, s, size=20, c=INK, align="l", bold=False, mono=False):
        a = attrs(x=x, y=y, fill=c, font_family=MONO if mono else SANS, font_size=size,
                  font_weight=700 if bold else 400, dominant_baseline="central",
                  text_anchor={"l": "start", "c": "middle", "r": "end"}[align])
        self.items.append(f"<text {a}>{escape(str(s))}</text>")

    def line(self, *points, color=INK, width=2.4, fill="none", trace=False):
        pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        a = attrs(points=pts, fill=fill, stroke=color, stroke_width=width, stroke_linejoin="round")
        self.items.append("<polyline " + a + (' class="trace"' if trace else '') + "/>")

    def dot(self, x, y, r=4.6, c=INK, hollow=False):
        self.items.append("<circle " + attrs(cx=x, cy=y, r=r, fill=WHITE if hollow else c,
                                           stroke=c, stroke_width=2) + "/>")

    def arrow(self, x, y, to, c=INK, width=2.5, trace=False):
        sign = 1 if to > x else -1
        self.line((x, y), (to-sign*10, y), color=c, width=width, trace=trace)
        self.line((to, y), (to-sign*13, y-6), (to-sign*13, y+6), (to, y), fill=c, color=c, width=1)

    def strip(self, y, num, title, right):
        self.rect(28, y, self.w-56, 49, BG)
        self.rect(28, y, 55, 49, TEAL)
        self.text(55, y+24, num, 24, WHITE, "c", True, True)
        self.text(101, y+24, title, 23, INK, bold=True)
        if right:
            self.text(self.w-46, y+24, right, 18, MUTED, "r")

    def box(self, x, y, w, h, s, fill=BG, c=INK, size=20):
        self.rect(x, y-h/2, w, h, fill, c, 1.8)
        self.text(x+w/2, y, s, size, c, "c", True, True)

    def mux(self, x, y, w=63, delta=24):
        h = delta+18
        self.line((x, y-h), (x+w, y-h+15), (x+w, y+h-15), (x, y+h), (x, y-h), fill=MINT)
        for i in (0, 1):
            self.text(x+14, y+(2*i-1)*delta, str(i), 17, TEAL, "c", True, True)
        self.text(x+w/2+3, y, "MUX", 16, TEAL, "c", True, True)

    def ff(self, x, y, fall=True):
        self.rect(x, y-55, 94, 110, SKY, INK, 2)
        self.text(x+16, y-27, "D", 20, BLUE, "c", True, True)
        self.text(x+77, y, "Q", 20, BLUE, "c", True, True)
        self.text(x+35, y, "FF", 19, INK, "c", True, True)
        self.line((x, y+18), (x+13, y+28), (x, y+38))
        if fall:
            self.dot(x-6, y+28, 6, hollow=True)

    def port(self, x, y, name, width, c=BLUE):
        self.line((x, y-16), (x+width-11, y-16), (x+width, y), (x+width-11, y+16),
                  (x, y+16), (x, y-16), color=c, fill=WHITE, width=1.8)
        self.text(x+width/2-4, y, name, 18, c, "c", True, True)


# Widths are conservative so the layout stays the same without installed fonts.
def span(text, size=20, mono=False):
    def units(c):
        if unicodedata.east_asian_width(c) in ("W", "F") or ord(c) > 127:
            return 1.04
        if mono:
            return .62
        if c in "W@M%":
            return 1.06
        if c in "il., '":
            return .36
        return .79 if c.isupper() else .67
    return ceil(size * sum(map(units, text)))


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def label(value, where="text"):
    require(isinstance(value, str) and value.strip() and not re.search(r"[\x00-\x1f]", value),
            f"{where}: expected a nonempty, single-line string")
    return value


def check_keys(obj, allowed, context):
    extra = obj.keys() - set(allowed.split())
    require(not extra, f"{context}: unexpected properties {sorted(extra)}")


def status(name, obj):
    """0/1/2 direct checks, or None when unspecified. Zero-valued budgets count."""
    direct = obj.get("direct")
    require(direct is None or type(direct) is int and direct in (0, 1, 2), f"{name}: bad direct count")
    if "setup" in obj or "hold" in obj:
        checks = []
        for key in ("setup", "hold"):
            v = obj.get(key)
            values = v if isinstance(v, list) else [v]
            require(values and all(x is None or type(x) in (int, float, bool) for x in values),
                    f"{name}: {key} must be numeric, boolean, null or a list of these")
            flags = {x is not None and x is not False for x in values}
            require(len(flags) == 1, f"{name}: {key} changes coverage by mode. Draw separate sheets.")
            checks.append(flags.pop())
        require(direct in (None, sum(checks)), f"{name}: direct disagrees with setup/hold")
        direct = sum(checks)
    return direct


def automatic_bands(clocks):
    """Show only declared master relations. Do not infer hardware from a name."""
    children = defaultdict(list)
    for n, obj in clocks.items():
        children[obj.get("master") or ""].append(n)

    def branch(n):
        path = []
        transform = clocks[n].get("transform")
        if transform:
            t = re.sub(r"^div\((.+)\)$", r"÷\1", transform)
            t = re.sub(r"^edges\((.+)\)$", r"edges {\1}", t)
            path.append({"div": t})
        path.append(n)
        sub = [branch(c) for c in children[n]]
        if len(sub) == 1:
            path.extend(sub[0])
        elif sub:
            path.append({"fork": sub})
        return path

    roots = children[""]
    rows = [branch(n) for n in roots if children[n]]
    loose = [n for n in roots if not children[n]]
    result = []
    if rows:
        result.append({"title": "主时钟与派生支路", "note": "按 master 关系绘制，未推断 RTL 门电路", "rows": rows})
    if loose:
        result.append({"title": "独立主时钟", "roots": loose})
    return result


@dataclass
class Block:
    w: int
    h: int
    paint: Callable
    end: bool = False
    family: str = ""
    resize: Optional[Callable] = None


GAP = 40


def chain(blocks):
    width = sum(b.w for b in blocks) + GAP*(len(blocks)-1)
    height = max(b.h for b in blocks)

    def draw(s, x, y):
        for i, b in enumerate(blocks):
            if i:
                s.line((x-GAP, y), (x, y), trace=True)
            b.paint(s, x, y)
            x += b.w + GAP
    return Block(width, height, draw, blocks[-1].end)


def fan(tracks):
    # Line up like symbols and badges in consecutive branches without fixed coordinates.
    for column in zip(*tracks):
        if not column[0].family or len({b.family for b in column}) > 1:
            break
        width = max(b.w for b in column)
        for b in column:
            b.resize(width)
            b.w = width
    branches = [chain(track) for track in tracks]
    w, h = max(b.w for b in branches) + GAP, sum(b.h for b in branches)

    def draw(s, x, y):
        top = y-h/2
        centers = []
        for b in branches:
            centers.append(top+b.h/2)
            top += b.h
        s.line((x, centers[0]), (x, centers[-1]), trace=True)
        for iy, b in zip(centers, branches):
            s.line((x, iy), (x+GAP, iy), trace=True)
            if centers[0] < iy < centers[-1] and iy != y:
                s.dot(x, iy)
            b.paint(s, x+GAP, iy)
        s.dot(x, y)
    return Block(w, h, draw, True)


def combine(inputs, op, spec):
    """Route two input chains to a fixed-size MUX or a D/CK flip-flop."""
    ff = op == "ff"
    note = spec.get("label" if ff else "sel", "")
    require(not ff or "edge" in spec, "ff.edge is required")
    fall = spec.get("edge") == "fall"
    require(spec.get("edge", "fall") in ("rise", "fall"), "ff.edge must be rise or fall")
    if note:
        label(note)
    symbol = 94 if ff else 68
    reserve = max(0, ceil((span(note, 17, True)+18-symbol)/2))
    offset = max(b.w for b in inputs) + 66 + reserve
    height = max(180, sum(b.h for b in inputs))

    def draw(s, x, y):
        u = x+offset
        pos = [y-height/2+inputs[0].h/2, y+height/2-inputs[1].h/2]
        # Separate elbow columns keep the D and CK wires distinct.
        for i, (b, cy) in enumerate(zip(inputs, pos)):
            b.paint(s, x, cy)
            pin_y = y+((-27, 28) if ff else (-24, 24))[i]
            mid = u-reserve-(42 if i == 0 else 22)
            px = u-(12 if ff and fall and i else 0)
            s.line((x+b.w, cy), (mid, cy), (mid, pin_y), (px, pin_y), trace=True)
        if ff:
            s.ff(u, y, fall)
            if note:
                s.text(u+47, y-72, note, 17, MUTED, "c", True, True)
        else:
            s.mux(u, y, symbol)
            if note:
                s.line((u+34, y+35), (u+34, y+52), color=RED)
                s.text(u+34, y+67, note, 17, RED, "c", True, True)
        if reserve:
            s.line((u+symbol, y), (u+symbol+reserve, y))
    return Block(offset+symbol+reserve, height, draw)


def gate(op, name, detail):
    """Return one in-line symbol with horizontal input and output terminals."""
    label(name, op)
    if detail:
        label(detail, "detail")
    core = {"buf": 42, "icg": 94, "and": 59, "inv": 54}.get(op, max(90, span(name, 20, True)+26))
    w = max(core, span(detail, 16, True)+10, span(name, 17, True)+8)
    h = 110 if op in ("icg", "and") else 92 if detail or op in ("buf", "inv") else 76

    def draw(s, x, y):
        left = x+(w-core)/2
        right = left+core
        mid = x+w/2
        if left > x:
            s.line((x, y), (left, y))
            s.line((right, y), (x+w, y))
        if op in ("buf", "inv"):
            s.line((left, y-20), (left+42, y), (left, y+20), (left, y-20), fill=SKY)
            if op == "inv":
                s.dot(left+48, y, 6, hollow=True)
            s.text(mid, y-33, name, 16, MUTED, "c", True, True)
        elif op in ("icg", "and"):
            if op == "icg":
                s.box(left, y, core, 46, "ICG", MINT, TEAL)
            else:
                s.line((left, y-24), *((left+35+24*cos(pi*i/32), y+24*sin(pi*i/32))
                       for i in range(-16, 17)), (left, y+24), (left, y-24), fill=MINT)
            s.line((mid, y+23), (mid, y+32), color=RED)
            s.text(mid, y+43, name, 16, RED, "c", True, True)
        elif op == "net":
            s.arrow(x, y, x+21)
            s.text(x+29, y, name, 20, INK, bold=True, mono=True)
        else:
            s.box(left, y, core, 42, name, SKY)
        if detail:
            s.text(mid, y+34, detail, 16, MUTED, "c", mono=True)
    def resize(new):
        nonlocal w, core
        w = core = new
    if op == "div":
        return Block(w, h, draw, family="div", resize=resize)
    return Block(w+16 if op == "net" else w, h, draw, op == "net")

PALETTE = {"R": (TEAL, MINT, "主时钟已覆盖"), "G": (BLUE, SKY, "派生时钟已覆盖"),
           "!": (AMBER, SAND, "直接约束不全"), "?": (MUTED, BG, "覆盖待核对")}


class Tree:
    def __init__(self, data):
        self.data = data
        require(isinstance(data, dict), "expected a JSON object")
        check_keys(data, "title meta description modes clocks bands snapshot units examples stats", "tree")
        self.clocks = clocks = data.get("clocks")
        require(isinstance(clocks, dict) and clocks, "clocks: expected a nonempty object")
        self.direct = {}
        self.drawn, self.ports, self.used = set(), {}, set()
        lengths = set()
        for n, obj in clocks.items():
            label(n, "clock name")
            require(isinstance(obj, dict), f"{n}: expected a clock object")
            check_keys(obj, "kind master direct seq transform setup hold period method note", n)
            master = obj.get("master") or ""
            require(isinstance(master, str) and (not master or master in clocks), f"{n}: unknown master {master}")
            kind = "generated" if master else "root"
            require(obj.get("kind", kind) == kind, f"{n}: incompatible kind and master")
            self.direct[n] = status(n, obj)
            for k in ("note", "transform"):
                if obj.get(k):
                    label(obj[k], n+"."+k)
            if "seq" in obj:
                seq = obj["seq"]
                require(isinstance(seq, list) and seq and all(x in (0, 1) for x in seq), f"{n}: invalid seq")
                lengths.add(len(seq))
                for key in ("setup", "hold", "period"):
                    if isinstance(obj.get(key), list):
                        require(len(obj[key]) == len(seq), f"{n}: {key} length must match seq")
        self.modes = data.get("modes", ["1P", "2P"] if lengths == {2} else [])
        require(isinstance(self.modes, list) and all(label(m, "mode") for m in self.modes)
                and len(set(self.modes)) == len(self.modes), "modes: expected unique names")
        require(not lengths or lengths == {len(self.modes)}, "align seq flags with modes")
        for n in clocks:
            visited, m = set(), n
            while m:
                require(m not in visited, f"{n}: master cycle at {m}")
                visited.add(m)
                m = clocks[m].get("master")
        self.index = {n: i for i, n in enumerate(clocks, 1)}

    def mark(self, n):
        direct = self.direct[n]
        if direct is None:
            return "?"
        if direct < 2:
            return "!"
        return "G" if self.clocks[n].get("master") else "R"

    def badge(self, name, note=None):
        require(name in self.clocks, f"unknown clock {name}")
        require(name not in self.drawn, f"duplicate clock {name}. Use ports for a repeated signal.")
        self.drawn.add(name)
        obj = self.clocks[name]
        char = self.mark(name)
        color, fill, _ = PALETTE[char]
        seq = obj.get("seq", [])
        active = [mode for mode, yes in zip(self.modes, seq) if yes]
        info = note or obj.get("note") or ""
        if info:
            label(info)
        flags = []
        if seq:
            flags.append(" + ".join(active) or "均无")
        if self.direct[name] == 1:
            if "setup" in obj or "hold" in obj:
                value = obj.get("setup")
                if isinstance(value, list):
                    value = value[0]
                flags.append("缺 setup" if value is None or value is False else "缺 hold")
            else:
                flags.append("仅一项")
        if info:
            flags.append(info)
        caption = "  ·  ".join(flags)
        width = max(130, span(name, 21, True)+60, span(caption, 17)+10)
        height = 96 if caption else 74

        def draw(s, x, y):
            with s.group(f"clock-{self.index[name]}", data_clock=name, data_master=obj.get("master") or "",
                         data_direct=self.direct[name], data_seq="".join(str(int(v)) for v in seq),
                         data_transform=obj.get("transform", "")):
                s.rect(x, y-21, width, 42, fill, color)
                s.rect(x, y-21, 35, 42, color, mark=char == "!")
                s.text(x+17, y, char, 23, WHITE, "c", True, True)
                s.text(x+46, y, name, 21, color, bold=True, mono=True)
            if caption:
                s.text(x+width/2, y+34, caption, 17, MUTED, "c", True)
        def resize(new):
            nonlocal width
            width = new
        return Block(width, height, draw, family="clock", resize=resize)

    def port(self, op, name, upstream):
        label(name, op)
        if op == "out":
            require(name not in self.ports, f"port {name} has two drivers")
            self.ports[name] = upstream
        else:
            require(name in self.ports, f"input {name} has no preceding output")
            self.used.add(name)
        w = max(48, span(name, 18, True)+24)
        return Block(w, 64, lambda s, x, y: s.port(x, y, name, w), op == "out"), self.ports[name]

    def path(self, items):
        blocks, signals = self.elements(items)
        return chain(blocks), signals

    def elements(self, items, upstream=None):
        require(isinstance(items, list) and items, "expected a nonempty signal path")
        blocks = []
        for item in items:
            require(not blocks or not blocks[-1].end, f"{item}: path already terminated")
            item = {"clock": item} if isinstance(item, str) else item
            require(isinstance(item, dict), f"expected a clock name or operation, got {item!r}")
            ops = item.keys() & set("clock in out ff mux fork div buf inv icg and net".split())
            require(len(ops) == 1, f"expected one operation, got {item!r}")
            op, = ops
            value = item[op]
            extra = {"clock": "note", "div": "detail", "ff": "label edge", "mux": "sel"}.get(op, "")
            check_keys(item, op+" "+extra, op)
            if op == "clock":
                label(value, "clock name")
                b = self.badge(value, item.get("note"))
                master = self.clocks[value].get("master")
                if master:
                    require(upstream and master in upstream, f"{value}: master {master} not on incoming path")
                else:
                    require(upstream is None, f"{value}: root must begin a path")
                upstream = {value}
            elif op in ("mux", "ff"):
                require(upstream is None and isinstance(value, list) and len(value) == 2,
                        f"{op} must begin a path with two inputs")
                left, a = self.path(value[0])
                right, bset = self.path(value[1])
                require(not left.end and not right.end, f"{op}: input is already terminated")
                upstream = bset if op == "ff" else a | bset
                b = combine([left, right], op, item)
            elif op in ("in", "out"):
                require((op == "in") == (upstream is None), f"misplaced port {value}")
                b, upstream = self.port(op, value, upstream)
            else:
                require(upstream, f"{op}: missing source")
                if op == "fork":
                    require(isinstance(value, list) and len(value) >= 2, "fork needs at least two branches")
                    b = fan([self.elements(path, upstream)[0] for path in value])
                else:
                    b = gate(op, value, item.get("detail", ""))
            blocks.append(b)
        return blocks, upstream

    def band(self, spec):
        require(isinstance(spec, dict), "expected a band object")
        check_keys(spec, "title note rows roots columns", "band")
        label(spec.get("title"), "band.title")
        if spec.get("note"):
            label(spec["note"])
        require(("roots" in spec) != ("rows" in spec), "each band needs rows or roots")
        if "roots" in spec:
            roots = spec["roots"]
            require(isinstance(roots, list) and roots, "roots: expected clock names")
            items = [self.path([label(name, "root")])[0] for name in roots]
            cols = spec.get("columns", 4)
        else:
            rows = spec["rows"]
            require(isinstance(rows, list) and rows, "rows: expected signal paths")
            items = [self.path(row)[0] for row in rows]
            cols = spec.get("columns", 1)
        require(type(cols) is int and cols > 0, "columns must be a positive integer")
        lines = [items[i:i+cols] for i in range(0, len(items), cols)]
        min_w = max(sum(b.w for b in line)+64*(len(line)-1) for line in lines)
        min_h = sum(max(b.h for b in line) for line in lines)
        return spec, lines, min_w, min_h

    def render(self):
        data = self.data
        bands = data["bands"] if "bands" in data else automatic_bands(self.clocks)
        require(isinstance(bands, list) and bands, "bands must be a nonempty list")
        plan = [self.band(spec) for spec in bands]
        require(self.drawn == set(self.clocks), f"unplaced clocks: {sorted(set(self.clocks) - self.drawn)}")
        require(self.used == set(self.ports), f"unused ports: {sorted(set(self.ports)-self.used)}")
        title = label(data.get("title", "逻辑时钟树"), "title")
        meta = data.get("meta", data.get("snapshot", ""))
        if meta:
            label(meta)
        tip = "钟名下方标注有时序引脚的模式" if any("seq" in c for c in self.clocks.values()) else ""
        counts = Counter(self.mark(n) for n in self.clocks)
        legend = [(k, f"{counts[k]} 个{v[2]}") for k, v in PALETTE.items() if counts[k]]
        sizes = [span(t, 20)+104 for _, t in legend]
        width = max(1180, sum(sizes)+span(tip, 18)+76, span(title, 34)+span(meta, 21)+162)
        for spec, _, min_w, _ in plan:
            width = max(width, min_w+94, span(spec["title"], 23)+span(spec.get("note", ""), 18)+216)
        width = 4*ceil(width/4)
        height = 136 + sum(83+h for _, _, _, h in plan) + 10
        desc = data.get("description") or "，".join(t for _, t in legend)
        s = Sheet(width, height, title, label(desc))
        s.text(35, 43, title, 34, INK, bold=True)
        if meta:
            s.text(width-38, 42, meta, 21, MUTED, "r", True)
        x = 36
        for (k, caption), advance in zip(legend, sizes):
            color = PALETTE[k][0]
            s.rect(x, 82, 32, 30, color)
            s.text(x+16, 97, k, 20, WHITE, "c", True, True)
            s.text(x+45, 97, caption, 20, color, bold=True)
            x += advance
        if tip:
            s.text(width-38, 97, tip, 18, MUTED, "r")
        y = 136
        for i, (spec, lines, _, _) in enumerate(plan, 1):
            with s.group("band-"+str(i)):
                s.strip(y, f"{i:02}", spec["title"], spec.get("note", ""))
                y += 65
                for line in lines:
                    line_h = max(b.h for b in line)
                    space = (width-94-sum(b.w for b in line))/max(1, len(line)-1)
                    x = 47
                    for j, b in enumerate(line):
                        if j and "roots" not in spec:
                            u = x-space/2
                            s.line((u, y+10), (u, y+line_h-10), color=LINE, width=1.5)
                        b.paint(s, x, y+line_h/2)
                        x += b.w+space
                    y += line_h
                y += 18
        ET.fromstring(s.xml())
        return s


def render(data):
    """Validate a dictionary and return a sheet with xml(False) and xml(True)."""
    return Tree(data).render()


def load_json(path):
    def unique(pairs):
        result = {}
        for k, value in pairs:
            require(k not in result, f"duplicate key {k}")
            result[k] = value
        return result
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)

# ymzhu 2026-12-24 19:15
