"""Bilingual drawing helpers for the NG Unlock new-scheme diagrams.

The Visio page XML is written directly (same mechanism as GITHUB/Excel_Scripts/
src/drawing.py); Pillow draws a 2x preview from the very same coordinates.
Chinese text uses Microsoft YaHei, ASCII-only text keeps Arial.
"""
from math import cos, sin, pi, ceil
from pathlib import Path

from PIL import ImageFont

import drawing as D

# ---------------------------------------------------------------- palette
INK = D.ink            # #182E44
BLUE = D.blue          # #105787
CTL = D.ctl            # #AC402C
TEAL = D.teal          # #006860
DIM = D.dim            # #496176
LINE = D.line
WHITE = D.white
PALE = D.pale
GREEN = D.green
YELLOW = D.yellow      # #FFF1A6
RED = D.red           # #FFE0D9
CYAN = D.cyan
AMBER = '#A5520A'
AMBER_D = '#8A4306'
AMBER_FILL = '#FFEFD2'
AMBER_SOFT = '#FFF8E8'
PURPLE = '#5B3E96'
PURPLE_FILL = '#F1EBFA'
GREY_FILL = '#F0F3F6'
GREY_STROKE = '#8A9BA8'
LANE_BLUE = '#EDF5FC'
LANE_WARM = '#FBF5F0'
LANE_GREEN = '#EEF8F2'

REG_FILE = 'C:/Windows/Fonts/msyh.ttc'
BOLD_FILE = 'C:/Windows/Fonts/msyhbd.ttc'
ARIAL = 'arial.ttf'
ARIAL_B = 'arialbd.ttf'


def has_cjk(text):
    return any(ord(c) > 127 for c in text)


def _font_file(bold, cjk):
    if cjk:
        return BOLD_FILE if bold else REG_FILE
    return ARIAL_B if bold else ARIAL


def _vis_font(cjk):
    return 'Microsoft YaHei' if cjk else 'Arial'


def measure(text, size, bold=False, cjk=None):
    if cjk is None:
        cjk = has_cjk(text)
    f = ImageFont.truetype(_font_file(bold, cjk), size)
    return f.getlength(text)


# ---------------------------------------------------------------- labels
def label(x, y, t, size=18, color=INK, align='c', bold=False):
    """Single-line text; Visio native text shape + Pillow text."""
    cjk = has_cjk(t)
    font = ImageFont.truetype(_font_file(bold, cjk), size)
    tw = font.getlength(t)
    w = tw * 1.10 + 10
    h = size * 1.65
    x = x + {'c': 0, 'l': tw / 2, 'r': -tw / 2}[align]
    if x - tw / 2 < 0 or x + tw / 2 > D.W:
        print('  [warn out of bounds]', t, 'x=', round(x, 1), 'tw=', round(tw, 1), 'W=', D.W)
    s = D.start(x - w / 2, y - h / 2, w, h, 'Label') + D.cell('FillPattern', 0) + D.cell('LinePattern', 0)
    s += ''.join(D.cell(n + 'Margin', 0) for n in ('Left', 'Right', 'Top', 'Bottom'))
    s += ('<Section N="Character"><Row IX="0">' + D.cell('Font', _vis_font(cjk)) + D.cell('Color', color)
          + D.cell('Size', D.fmt(size)) + D.cell('Style', int(bold)) + '</Row></Section>')
    s += '<Section N="Paragraph"><Row IX="0">' + D.cell('HorzAlign', 1) + '</Row></Section>'
    D.shapes.append(s + '<Text><cp IX="0"/><pp IX="0"/>' + D.escape(t) + '</Text></Shape>')
    if D.pen is not None:
        f2 = ImageFont.truetype(_font_file(bold, cjk), int(round(size * 2)))
        # x is already the visual centre (Visio placement); Pillow uses the same centre.
        D.pen.text((x * 2, y * 2), t, font=f2, fill=color, anchor='mm')


# Monkey-patch the shared module so drawing.header / net / arrow use our label.
D.label = label


# ---------------------------------------------------------------- primitive shapes
def poly(points, stroke=INK, weight=1.8, fill=None, name='Wire', arrow=False, dash=None):
    """Polyline / polygon with optional fill, arrowhead and dash pattern."""
    if dash is None:
        D.path(points, stroke, weight, fill, name, arrow)
        return
    xs, ys = zip(*points)
    x, y = min(xs), min(ys)
    w, h = max(0.01, max(xs) - x), max(0.01, max(ys) - y)
    s = D.start(x, y, w, h, name) + D.cell('LinePattern', dash) + D.cell('LineWeight', D.fmt(weight)) + D.cell('LineColor', stroke or WHITE)
    s += D.cell('FillPattern', int(bool(fill))) + D.cell('FillForegnd', fill or WHITE)
    if arrow:
        s += D.cell('EndArrow', 4) + D.cell('EndArrowSize', 1)
    D.shapes.append(s + D.geom(points, x, y, w, h, fill, stroke) + '</Shape>')
    if D.pen is not None:
        pts = [(int(px * 2), int(py * 2)) for px, py in points]
        if fill:
            D.pen.polygon(pts, fill=fill)
        if stroke:
            for a, b in zip(pts, pts[1:]):
                _dashed_seg(a, b, stroke, round(weight * 2), dash)
            if arrow:
                _pil_arrow(pts, stroke)


def _dashed_seg(a, b, fill, width, dash):
    (x0, y0), (x1, y1) = a, b
    total = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if total == 0:
        return
    on = {2: 9, 3: 5, 4: 10}.get(dash, 9) * 2
    off = {2: 5, 3: 4, 4: 5}.get(dash, 5) * 2
    pos = 0.0
    while pos < total:
        end = min(total, pos + on)
        ax = x0 + (x1 - x0) * pos / total
        ay = y0 + (y1 - y0) * pos / total
        bx = x0 + (x1 - x0) * end / total
        by = y0 + (y1 - y0) * end / total
        D.pen.line([(ax, ay), (bx, by)], fill=fill, width=width)
        pos += on + off


def _pil_arrow(pts, stroke):
    x, y = pts[-1]
    u, v = pts[-2]
    dx = 1 if x > u else -1 if x < u else 0
    dy = 1 if y > v else -1 if y < v else 0
    D.pen.polygon([(x, y), (x - dx * 22 - dy * 9, y - dy * 22 + dx * 9), (x - dx * 22 + dy * 9, y - dy * 22 - dx * 9)], fill=stroke)


def box(x, y, w, h, fill=WHITE, stroke=INK, weight=1.8):
    """Opaque rectangle (grouped so Visio keeps it as one editable block)."""
    poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], stroke, weight, fill, 'Body')


def lane(x, y, w, h, fill, stroke=None, weight=1.4):
    poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], stroke, weight if stroke else 0, fill, 'Lane')


def arrow(*pts, c=INK, weight=2.2, dash=None):
    if dash is None:
        assert all((a[0] == b[0]) or (a[1] == b[1]) for a, b in zip(pts, pts[1:])), pts
        poly(list(pts), c, weight, None, 'Arrow', True)
    else:
        poly(list(pts), c, weight, None, 'DashedArrow', True, dash)


def wire(*pts, c=INK, weight=1.8, dash=None):
    poly(list(pts), c, weight, None, 'Wire', False, dash)


def disc(x, y, r, fill, stroke=None, weight=1.4):
    pts = [(x + r * cos(i * pi / 16), y - r * sin(i * pi / 16)) for i in range(33)]
    poly(pts, stroke, weight if stroke else 0, fill, 'Marker')


def cross(x, y, r, color=CTL, weight=3.6):
    poly([(x - r, y - r), (x + r, y + r)], color, weight, None, 'CrossA')
    poly([(x - r, y + r), (x + r, y - r)], color, weight, None, 'CrossB')


# ---------------------------------------------------------------- text blocks
def fit_size(text, maxw, size, bold=False, minsize=11.0):
    s = float(size)
    while s > minsize and measure(text, s, bold) > maxw:
        s -= 0.25
    return s


def card(x, y, w, h, title, lines=(), fill=WHITE, stroke=INK, title_color=INK, body_color=DIM,
         tsize=20, ssize=15.5, weight=1.9, align='c', pad=13, title_bold=True, min_ssize=11.0,
         stroke_dash=None):
    """Flow-chart node: rounded-in-spirit card with a bold title and body lines."""
    with D.group(x, y, w, h, 'Card'):
        if stroke_dash:
            poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], stroke, weight, fill, 'BodyDash', dash=stroke_dash)
        else:
            box(x, y, w, h, fill, stroke, weight)
        ts = fit_size(title, w - 2 * pad, tsize, title_bold)
        th = ts * 1.24
        subs = [(t, fit_size(t, w - 2 * pad, ssize, False, min_ssize)) for t in lines]
        shs = [s * 1.32 for _, s in subs]
        gap = 5.0
        total = th + (gap + sum(shs) if subs else 0)
        start = y + (h - total) / 2
        if align == 'c':
            label(x + w / 2, start + th / 2, title, ts, title_color, 'c', title_bold)
        else:
            label(x + pad, start + th / 2, title, ts, title_color, 'l', title_bold)
        cy = start + th + gap
        for t, s in subs:
            hh = s * 1.32
            if align == 'c':
                label(x + w / 2, cy + hh / 2, t, s, body_color, 'c', False)
            else:
                label(x + pad, cy + hh / 2, t, s, body_color, 'l', False)
            cy += hh


def pill(x, y, w, h, t, fill, color, size=15.5, bold=True, stroke=None):
    poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], stroke or fill, 1.2, fill, 'Pill')
    label(x + w / 2, y + h / 2, t, size, color, 'c', bold)


def title_row(x, y, w, title, right='', color=INK):
    label(x, y, title, 20, color, 'l', True)
    if right:
        label(x + w, y, right, 15.5, DIM, 'r', False)


def footer(w, h, left, right):
    label(36, h - 22, left, 14.5, DIM, 'l', False)
    label(w - 36, h - 22, right, 14.5, DIM, 'r', False)


# ---------------------------------------------------------------- output
def begin(kind, desc, w, h):
    D.begin(kind, desc, w, h)


def finish(kind, out_dir):
    """Save native VSDX and the 2x preview PNG, then copy to the item root."""
    import re
    import shutil
    from zipfile import ZipFile, ZIP_DEFLATED
    out_dir = Path(out_dir)
    work = Path('work')
    work.mkdir(exist_ok=True)
    D.save(kind)
    D.canvas.save(work / ('preview_' + kind + '.png'))
    raw = work / (kind + '_tree_native.vsdx')
    final = out_dir / (kind + '.vsdx')
    with ZipFile(raw) as z:
        names = z.namelist()
        data = {n: z.read(n) for n in names}
    # Add the CJK faces to the document face table and refresh page/app names.
    doc = data['visio/document.xml'].decode('utf-8')
    extra = ('<FaceName NameU="Microsoft YaHei" UnicodeRanges="0 0 0 0" CharSets="0 0" Panose="2 11 5 3 2 2 4 2 2 3" Flags="325"/>'
             '<FaceName NameU="Microsoft YaHei Bold" UnicodeRanges="0 0 0 0" CharSets="0 0" Panose="2 11 5 3 2 2 4 2 2 3" Flags="325"/>')
    doc = doc.replace('</FaceNames>', extra + '</FaceNames>')
    data['visio/document.xml'] = doc.encode('utf-8')
    if 'docProps/app.xml' in data:
        data['docProps/app.xml'] = data['docProps/app.xml'].replace(b'Current RTL', kind.encode())
    with ZipFile(final, 'w', ZIP_DEFLATED) as z:
        for n in names:
            z.writestr(n, data[n])
    png = out_dir / (kind + '.png')
    shutil.copyfile(work / ('preview_' + kind + '.png'), png)
    print('wrote', final.name, f'({len(data["visio/pages/page1.xml"])} bytes page XML,', D.seq, 'shapes) and', png.name)


# ymzhu 2026-12-18 17:30
