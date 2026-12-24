"""Map clock_tree.Sheet primitives to native editable Visio shapes and 2x PNG.

The parser is deliberately limited to geometry produced by clock_tree.py.
The seed is distributed with this module. No Visio automation is required.
"""
import os
from functools import lru_cache
from io import BytesIO
from math import cos, pi, sin
from pathlib import Path
import re
from shutil import copyfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from PIL import Image, ImageDraw, ImageFont

SCALE = 2
WHITE = "#FFFFFF"


def num(px):
    return f"{px / 96:.8f}"


def cell(key, val, formula=None):
    extra = f' F="{formula}"' if formula else ""
    return f'<Cell N="{key}" V="{val}"{extra}/>'


def tag(node):
    return node.tag.split("}")[-1]


@lru_cache(maxsize=None)
def get_font(mono, bold, size):
    families = (("consolab.ttf", "LiberationMono-Bold.ttf", "DejaVuSansMono-Bold.ttf") if bold else
                ("consola.ttf", "LiberationMono-Regular.ttf", "DejaVuSansMono.ttf")) if mono else (
                ("msyhbd.ttc", "NotoSansCJK-Bold.ttc", "NotoSansCJKsc-Bold.otf") if bold else
                ("msyh.ttc", "NotoSansCJK-Regular.ttc", "NotoSansCJKsc-Regular.otf"))
    folder = Path(os.environ.get("CLOCK_TREE_FONTS", "."))
    for font in families:
        try:
            candidate = folder/font
            return ImageFont.truetype(str(candidate) if candidate.is_file() else font, round(size*SCALE))
        except OSError:
            pass
    raise ValueError("Set CLOCK_TREE_FONTS to a folder containing " + " or ".join(families))


class Drawing:
    def __init__(self, src):
        root = ET.fromstring(src)
        self.w, self.h = (int(root.get(k)) for k in ("width", "height"))
        if self.w*self.h*SCALE*SCALE > 100_000_000:
            raise ValueError("PNG exceeds 100 megapixels. Split bands or generate SVG only.")
        self.img = Image.new("RGB", (self.w*SCALE, self.h*SCALE), "white")
        self.pen = ImageDraw.Draw(self.img)
        self.shapes = []
        self.origin = 0, self.h
        self.count = 0
        self.labels = []
        self.walk(root)

    def start(self, x, y, w, h, name, group=False):
        self.count += 1
        kind = "Group" if group else "Shape"
        label = escape(name, {'"': "&quot;"}) + "." + str(self.count)
        return (f'<Shape ID="{self.count}" NameU="{label}" Name="{label}" Type="{kind}" '
                'LineStyle="3" FillStyle="3" TextStyle="3">' +
                cell("PinX", num(x+w/2-self.origin[0])) + cell("PinY", num(self.origin[1]-y-h/2)) +
                cell("Width", num(w)) + cell("Height", num(h)) +
                cell("LocPinX", num(w/2), "Width*0.5") + cell("LocPinY", num(h/2), "Height*0.5") +
                cell("Angle", 0) + cell("FlipX", 0) + cell("FlipY", 0) + cell("ResizeMode", 0))

    def draw_path(self, pts, fill, stroke, weight, label):
        xs, ys = zip(*pts)
        x, y = min(xs), min(ys)
        w, h = max(.01, max(xs)-x), max(.01, max(ys)-y)
        if min(x, y) < 0 or max(xs) > self.w or max(ys) > self.h:
            raise ValueError(f"Shape outside page at {x}, {y}")
        p = [(round(x*SCALE), round(y*SCALE)) for x, y in pts]
        if fill:
            self.pen.polygon(p, fill=fill)
        if stroke:
            self.pen.line(p, fill=stroke, width=round(weight*SCALE), joint="curve")
        a = self.start(x, y, w, h, label)
        a += cell("LinePattern", int(bool(stroke))) + cell("LineWeight", num(weight)) + cell("LineColor", stroke or WHITE)
        a += cell("FillPattern", int(bool(fill))) + cell("FillForegnd", fill or WHITE)
        a += '<Section N="Geometry" IX="0">' + cell("NoFill", int(not fill)) + cell("NoLine", int(not stroke)) + cell("NoShow", 0)
        for i, (u, v) in enumerate(pts):
            cmd = "LineTo" if i else "MoveTo"
            a += (f'<Row T="{cmd}" IX="{i+1}">' + cell("X", num(u-x), f"Width*{(u-x)/w:.8f}") +
                  cell("Y", num(y+h-v), f"Height*{(y+h-v)/h:.8f}") + "</Row>")
        self.shapes.append(a + "</Section></Shape>")

    def draw_text(self, el):
        x, y, size = [float(el.get(k)) for k in ("x", "y", "font-size")]
        mono = "Consolas" in el.get("font-family")
        bold = el.get("font-weight") == "700"
        color, text = el.get("fill"), el.text
        kind = el.get("text-anchor")
        font = get_font(mono and all(ord(ch) < 256 for ch in text), bold, size)
        tw = font.getlength(text)/SCALE
        left = x - {"start": 0, "middle": .5, "end": 1}[kind]*tw
        if left < 0 or left + tw > self.w:
            raise ValueError(f"Text outside page: {text}")
        self.labels.append((left, y-size*.46, left+tw, y+size*.46, text))
        self.pen.text((round(x*SCALE), round(y*SCALE)), text, font=font, fill=color,
                      anchor={"start": "lm", "middle": "mm", "end": "rm"}[kind])
        # Reserve room for the Visio text engine without changing the text anchor.
        w, h = tw*1.08+5, size*1.65
        x0 = x - {"start": 0, "middle": .5, "end": 1}[kind]*w
        face = "Consolas" if mono else "Microsoft YaHei"
        a = self.start(x0, y-h/2, w, h, "Label") + cell("FillPattern", 0) + cell("LinePattern", 0)
        a += "".join(cell(n+"Margin", 0) for n in ("Left", "Right", "Top", "Bottom"))
        a += cell("VerticalAlign", 1)
        a += ('<Section N="Character"><Row IX="0">' + cell("Font", face) + cell("AsianFont", "Microsoft YaHei") +
              cell("Color", color) + cell("Size", num(size)) + cell("Style", int(bold)) + "</Row></Section>")
        a += ('<Section N="Paragraph"><Row IX="0">' +
              cell("HorzAlign", {"start": 0, "middle": 1, "end": 2}[kind]) + "</Row></Section>")
        self.shapes.append(a + '<Text><cp IX="0"/><pp IX="0"/>' + escape(text) + "</Text></Shape>")

    def walk(self, parent):
        for el in parent:
            kind = tag(el)
            if kind in ("title", "desc", "style"):
                continue
            if kind == "g":
                key = el.get("data-clock")
                if not key:
                    self.walk(el)
                    continue
                rect = el[0]
                x, y, w, h = [float(rect.get(k)) for k in ("x", "y", "width", "height")]
                a = self.start(x, y, w, h, key, True) + cell("LinePattern", 0) + cell("FillPattern", 0)
                self.shapes.append(a + "<Shapes>")
                old, self.origin = self.origin, (x, y+h)
                self.walk(el)
                self.origin = old
                self.shapes.append("</Shapes></Shape>")
                continue
            if kind == "text":
                self.draw_text(el)
                continue
            if kind == "rect":
                x, y, w, h = [float(el.get(k)) for k in ("x", "y", "width", "height")]
                pts = [(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]
            elif kind == "circle":
                x, y, r = [float(el.get(k)) for k in ("cx", "cy", "r")]
                pts = [(x+r*cos(i*pi/16), y+r*sin(i*pi/16)) for i in range(33)]
            elif kind == "polyline":
                pts = [tuple(map(float, p.split(","))) for p in el.get("points").split()]
            else:
                raise ValueError(kind)
            fill = el.get("fill")
            self.draw_path(pts, None if fill == "none" else fill, el.get("stroke"),
                           float(el.get("stroke-width", "0")), kind.title())

    def check(self):
        for i, (x1, y1, x2, y2, a) in enumerate(self.labels):
            for u1, v1, u2, v2, b in self.labels[:i]:
                dx, dy = min(x2, u2)-max(x1, u1), min(y2, v2)-max(y1, v1)
                if dx > 1 and dy > 1:
                    raise ValueError(f"Label collision: {a} / {b} ({dx}, {dy})")

    def visio(self, seed):
        name = "Clock Tree"
        xml = ('<?xml version="1.0" encoding="utf-8"?><PageContents '
               'xmlns="http://schemas.microsoft.com/office/visio/2012/main" xml:space="preserve"><Shapes>' +
               "".join(self.shapes) + "</Shapes></PageContents>")
        result = BytesIO()
        with ZipFile(seed) as source, ZipFile(result, "w") as dest:
            for path in source.namelist():
                data = source.read(path)
                if path == "visio/pages/page1.xml":
                    data = xml.encode()
                elif path == "visio/pages/pages.xml":
                    a = data.decode().replace("Current RTL", name)
                    for axis, length in [("Width", self.w), ("Height", self.h)]:
                        a = re.sub("N='Page"+axis+"' V='[^']*'", f"N='Page{axis}' V='{num(length)}'", a)
                    for axis, length in [("X", self.w), ("Y", self.h)]:
                        a = re.sub("ViewCenter"+axis+"='[^']*'", f"ViewCenter{axis}='{num(length/2)}'", a)
                    data = a.encode()
                elif path == "visio/document.xml":
                    faces = "".join(f'<FaceName NameU="{face}" UnicodeRanges="0 0 0 0" CharSets="0 0" '
                                    'Panose="2 11 6 4 2 2 2 2 2 4" Flags="325"/>' for face in ("Microsoft YaHei", "Consolas"))
                    data = data.replace(b"</FaceNames>", faces.encode() + b"</FaceNames>")
                elif path == "docProps/thumbnail.emf":
                    # Visio 2016 rejects a PNG thumbnail in this template. Do not reuse stale art.
                    continue
                elif path == "_rels/.rels":
                    data = re.sub(rb'<Relationship [^>]*thumbnail[^>]*/>', b'', data)
                elif path == "[Content_Types].xml":
                    data = re.sub(rb'<Default Extension="emf" [^>]*/>', b'', data)
                elif path == "docProps/app.xml":
                    data = data.replace(b"Current RTL", name.encode())
                elif path == "docProps/core.xml":
                    data = data.replace(b"<dc:title></dc:title>", f"<dc:title>{name}</dc:title>".encode())
                    data = re.sub(rb"<dcterms:(created|modified)[^>]*>[^<]*</dcterms:\1>", b"", data)
                if path.endswith((".xml", ".rels")):
                    ET.fromstring(data)
                dest.writestr(ZipInfo(path, date_time=(2026, 12, 24, 18, 48, 0)), data, compress_type=ZIP_DEFLATED)
        return result.getvalue()



def export(sheet, out, stem, seed):
    """Validate before writing and never overwrite a numbered drawing."""
    drawing = Drawing(sheet.xml())
    drawing.check()
    data = drawing.visio(seed)
    out.mkdir(parents=True, exist_ok=True)
    versions = [int(m[1]) for f in out.iterdir()
                if (m := re.fullmatch(re.escape(stem) + r"_v([1-9][0-9]*)\.vsdx", f.name))]
    version = max(versions, default=0)
    current = out / f"{stem}_v{version}.vsdx"
    if not version or current.read_bytes() != data:
        current = out / f"{stem}_v{version+1}.vsdx"
        with current.open("xb") as stream:
            stream.write(data)
    copyfile(current, out / f"share_{stem}.vsdx")
    drawing.img.save(out / f"{stem}.png")
    print(current.name, drawing.count, "native shapes,", len(drawing.labels), "text objects")

# ymzhu 2026-12-24 19:12
