"""Compose the Multi-object tracking project cards.

Each card frame (frames/*.png) has white panels. This script clears the figure
area of chosen panels and places a picture from parts/ inside it, trimmed of
its white margin, scaled to fit and blended onto the panel colour.

Run from the repo root:  python3 bin/project_cards/compose_mot_cards.py
Output: assets/img/MOT/mot_card_<name>.webp (used by _projects/Multi_object_tracking.md)
"""
import os
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MOT = os.path.join(HERE, "mot")
OUT = os.path.join(ROOT, "assets", "img", "MOT")
INSET = 12  # space kept between a panel's edge and its picture
PAD = 10    # white margin left around a trimmed picture

# card -> [(panel rectangle x0, y0, x1, y1 in the 1024x1024 frame, picture in parts/)]
CARDS = {
    "lrfs": [((158, 298, 501, 560), "lrfs_detections.webp"),
             ((524, 298, 867, 560), "lrfs_glmb_recursion.webp"),
             ((158, 620, 501, 840), "lrfs_labeled_tracks.webp")],
    "lap": [((158, 298, 501, 640), "lap_cost_matrices.webp"),
            ((524, 298, 867, 640), "lap_ms_glmb.webp")],
    "next": [((158, 298, 867, 600), "next_sensors_filter.webp")],
}


def trim(im):
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0)
    box = diff.getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - PAD), max(0, y0 - PAD), min(im.width, x1 + PAD), min(im.height, y1 + PAD)))


def place(card, rect, part):
    x0, y0, x1, y1 = rect
    panel = card.getpixel((x0 + 14, y0 + 14))
    ix0, iy0, ix1, iy1 = x0 + INSET, y0 + INSET, x1 - INSET, y1 - INSET
    card.paste(panel, (ix0, iy0, ix1, iy1))
    pic = trim(Image.open(os.path.join(MOT, "parts", part)).convert("RGB"))
    w, h = ix1 - ix0, iy1 - iy0
    k = min(w / pic.width, h / pic.height)
    pic = pic.resize((max(1, round(pic.width * k)), max(1, round(pic.height * k))), Image.LANCZOS)
    px, py = ix0 + (w - pic.width) // 2, iy0 + (h - pic.height) // 2
    under = card.crop((px, py, px + pic.width, py + pic.height))
    card.paste(ImageChops.multiply(pic, under), (px, py))


def main():
    for name, slots in CARDS.items():
        card = Image.open(os.path.join(MOT, "frames", f"mot_card_{name}.png")).convert("RGB")
        for rect, part in slots:
            place(card, rect, part)
        dest = os.path.join(OUT, f"mot_card_{name}.webp")
        card.save(dest, quality=88, method=6)
        print(dest, os.path.getsize(dest))


if __name__ == "__main__":
    main()
