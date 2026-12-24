"""Portable regression tests for clock_tree.py and the optional Office output."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ASSETS = Path(__file__).resolve().parents[1] / "assets"
sys.path.insert(0, str(ASSETS))
from clock_tree import render, load_json

EXAMPLE = ASSETS / "skeletons/clock_tree.example.json"


def marks(sheet):
    root = ET.fromstring(sheet.xml())
    return {g.get("data-clock"): g[2].text for g in root.iter() if g.get("data-clock")}


class ClockTreeTest(unittest.TestCase):
    def test_demo(self):
        data = load_json(EXAMPLE)
        sheet = render(data)
        self.assertEqual(set(marks(sheet)), set(data["clocks"]))
        self.assertEqual(marks(sheet)["WR_TEST"], "!")
        self.assertIn("缺 hold", sheet.xml())
        self.assertIn("prefers-reduced-motion", sheet.xml(True))
        self.assertNotIn("<style>", sheet.xml())
        self.assertEqual(sheet.xml(), render(data).xml())
        self.assertEqual(sheet.xml(), (ASSETS.parent / "references/clock-tree.svg").read_text("utf-8"))

    def test_automatic(self):
        clocks = {"D&Q": {"master": "R[1]", "direct": 2, "transform": "div(2)"},
                  "R[1]": {"setup": 0, "hold": 0.0}, "M": {"direct": 0},
                  "other": {"master": "D&Q"}, "F": {"master": "R[1]", "direct": 1}}
        self.assertEqual(marks(render({"clocks": clocks})),
                         {"D&Q": "G", "R[1]": "R", "M": "!", "other": "?", "F": "!"})

    def test_no_inference(self):
        sheet = render({"clocks": {"OSC": {}, "OSC_DIV2": {}}})
        self.assertEqual(marks(sheet), {"OSC": "?", "OSC_DIV2": "?"})
        self.assertNotIn("÷2", sheet.xml())

    def test_invalid_clocks(self):
        cases = [{"A": {"master": "X"}}, {"A": {"master": "B"}, "B": {"master": "A"}},
                 {"A": {"kind": "generated"}}, {"A": {"direct": 3}},
                 {"A": {"setup": [0.4, None]}}, {"A": {"direct": 2, "hold": True}},
                 {"A": {"seq": [0, 1, 1]}}, {"A": {"master": "A"}},
                 {"A": {"setup": True, "hold": True, "direct": 1}}]
        for clocks in cases:
            with self.subTest(clocks=clocks), self.assertRaises(ValueError):
                render({"clocks": clocks})

    def test_multi_mode(self):
        data = {"modes": ["A", "B", "C"], "clocks": {"TOP": {"seq": [1, 0, 1]}}}
        self.assertIn("A + C", render(data).xml())

    def test_port_checks(self):
        for row in [["R", {"out": "dangling"}], [{"in": "nowhere"}], ["R", "R"],
                    ["R", {"net": "END"}, "S"], ["R", {"fork": [[]]}]]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                render({"clocks": {"R": {}}, "bands": [{"title": "t", "rows": [row]}]})

    def test_missing_badge(self):
        data = load_json(EXAMPLE)
        data["bands"].pop()
        with self.assertRaisesRegex(ValueError, "unplaced"):
            render(data)

    def test_ff_master_is_ck(self):
        data = load_json(EXAMPLE)
        data["clocks"]["PHY_DIV2"]["master"] = "REF_CLK"
        with self.assertRaisesRegex(ValueError, "not on incoming path"):
            render(data)

    def test_duplicate_json_key(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "dup.json"
            f.write_text('{"clocks":{"A":{},"A":{}}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_json(f)

    def test_office(self):
        try:
            from clock_tree_office import export
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            data = load_json(EXAMPLE)
            sheet = render(data)
            try:
                export(sheet, out, "test", ASSETS / "visio_seed.vsdx")
            except ValueError as exc:
                if "CLOCK_TREE_FONTS" in str(exc):
                    self.skipTest(str(exc))
                raise
            first = (out / "test_v1.vsdx").read_bytes()
            with ZipFile(out / "test_v1.vsdx") as z:
                root = ET.fromstring(z.read("visio/pages/page1.xml"))
                self.assertEqual(len(root.findall('.//{*}Shape[@Type="Group"]')), len(data["clocks"]))
                self.assertFalse(root.findall(".//{*}ForeignData"))
                self.assertNotIn("docProps/thumbnail.emf", z.namelist())
            with Image.open(out / "test.png") as im:
                self.assertEqual(im.size, (2*sheet.w, 2*sheet.h))
            export(sheet, out, "test", ASSETS / "visio_seed.vsdx")
            self.assertFalse((out / "test_v2.vsdx").exists())
            data["title"] = "Revision 2"
            export(render(data), out, "test", ASSETS / "visio_seed.vsdx")
            self.assertEqual((out / "test_v1.vsdx").read_bytes(), first)
            self.assertEqual((out / "test_v2.vsdx").read_bytes(), (out / "share_test.vsdx").read_bytes())


if __name__ == "__main__":
    unittest.main()

# ymzhu 2026-12-24 19:17
