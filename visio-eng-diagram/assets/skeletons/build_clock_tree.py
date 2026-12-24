"""Build a clock tree from JSON. Use --office for PNG and native Visio."""
import argparse
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
LIB = HERE if (HERE / "clock_tree.py").is_file() else HERE.parent
sys.path.insert(0, str(LIB))
from clock_tree import load_json, render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, default=HERE / "clock_tree.example.json")
    parser.add_argument("--out", type=Path, default=Path("clock_tree_out"))
    parser.add_argument("--name", default="clock_tree", help="Output stem, not a path")
    parser.add_argument("--office", action="store_true", help="Also build 2x PNG, numbered VSDX and share copy")
    parser.add_argument("--seed", type=Path, help="Bundled visio_seed.vsdx, if stored elsewhere")
    parser.add_argument("--check", action="store_true", help="Validate and lay out the tree without writing files")
    args = parser.parse_args()
    if not re.fullmatch(r"[\w-]+", args.name):
        parser.error("--name accepts letters, numbers, underscores and hyphens")
    try:
        data = load_json(args.input)
        sheet = render(data)
        print(f"{len(data['clocks'])} clocks, {sheet.w} x {sheet.h}")
        if args.check:
            return
        if args.office:
            from clock_tree_office import export
            seed = args.seed or LIB / "visio_seed.vsdx"
            if not args.seed and not seed.is_file():
                seed = LIB.parent / "assets/visio_seed.vsdx"
            export(sheet, args.out, args.name, seed)
        for motion in (False, True):
            dest = (args.out / "anim" if motion else args.out) / (args.name + ".svg")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(sheet.xml(motion), encoding="utf-8", newline="\n")
            print(dest)
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

# ymzhu 2026-12-24 19:12
