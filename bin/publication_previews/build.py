#!/usr/bin/env python3
"""Draw the 1:1 preview tiles shown next to each publication.

Each tile is a small SVG (400x400) named after the paper's BibTeX key and saved to
assets/img/publication_preview/<key>.svg. A paper uses its tile through the
`preview={<key>.svg}` field in _bibliography/papers.bib.

  python3 bin/publication_previews/build.py            # redraw every tile
  python3 bin/publication_previews/build.py Son2024HAUI  # redraw one tile
  python3 bin/publication_previews/build.py --review     # also write a light/dark contact sheet

To add a paper: write a new function in papers.py with @reg("<BibKey>", "<alt text>"),
run this script, and add preview={<BibKey>.svg} to the entry in papers.bib.
Drawing helpers and the colour palette live in lib.py. Colours are mid-tone so the
tiles read on both the light and the dark theme.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import SVG  # noqa: E402
from papers import P  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "img", "publication_preview")


def main(argv):
    review = "--review" in argv
    keys = [a for a in argv if not a.startswith("--")] or list(P)
    unknown = [k for k in keys if k not in P]
    if unknown:
        sys.exit("no drawing for: " + ", ".join(unknown))
    os.makedirs(OUT, exist_ok=True)
    for key in keys:
        title, draw = P[key]
        svg = SVG(title)
        draw(svg)
        with open(os.path.join(OUT, key + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg.render())
    print(f"wrote {len(keys)} tile(s) to {os.path.relpath(OUT, ROOT)}/")
    if review:
        cells = "".join(f'<figure><img src="{k}.svg"><figcaption>{k}</figcaption></figure>' for k in P)
        css = ("body{margin:0;font:12px sans-serif}div{display:grid;grid-template-columns:repeat(7,1fr);gap:10px;"
               "padding:10px}figure{margin:0;padding:8px;border-radius:14px}img{width:150px;height:150px;display:block}")
        path = os.path.join(OUT, "_review.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"<html><style>{css} .d{{background:#0b0d12;color:#ccc}} .d figure{{background:#161922}}"
                    f" .l figure{{background:#fff}}</style><body><div class=l>{cells}</div>"
                    f"<div class=d>{cells}</div></body></html>")
        print("review sheet:", os.path.relpath(path, ROOT), "(delete it before committing)")


if __name__ == "__main__":
    main(sys.argv[1:])
