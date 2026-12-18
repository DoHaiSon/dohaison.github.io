#!/usr/bin/env python3
"""8-bit pixel-art loop for the Apps page: the site owner (glasses, white T-shirt, black
trousers, white sneakers) runs, a rock blocks the way, three swings of a two-headed pickaxe
break it, an app tile pops out, a small happy pose, and he runs on.

  python3 make_digging_gif.py   # digging-light.gif, digging-dark.gif, digging-sheet.png, digging-closeup.png
  python3 make_digging_gif.py --pop-icon my.png [--pop-icon other.png]   # own art pops out instead

Drawn with Pillow at 240x90 and scaled x2 with nearest neighbour.
Original artwork, GPL-3 like the rest of the site.
"""
import math
import os
from io import BytesIO

from PIL import Image, ImageDraw

# ---- look of the character (change freely) -------------------------------------------
HAIR = ("#1d1a1c", "#463c40", "#5b4b45")  # hair, highlight, faded sides (undercut)

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, SCALE = 240, 90, 2
NF, MS = 80, 80                      # frames per pass, ms per frame (6.4 s); one pass per pop icon
GY = 72                              # first ground row
SPEED = 3                            # world px per running frame
RUN_START, DIG_START = 58, 22        # running 58..79 and 0..21 (44 frames -> 132 px), digging 22..57
SWINGS = (24, 34, 44)                # each swing takes 10 frames; impact at +5
IMPACTS = tuple(s + 5 for s in SWINGS)
BREAK = IMPACTS[-1]
CX = 66                              # hip x


def pal(**kw):
    return {k: (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), 255) for k, v in kw.items()}


COMMON = dict(hair=HAIR[0], hair2=HAIR[1], fade=HAIR[2])
DAY = pal(**COMMON,
          sky1="#6db8ff", sky2="#97cdff", sky3="#c4e4ff", sun="#fff3a0", sun2="#ffd23f", cloud="#ffffff",
          cloud2="#cfe6fb", mtn="#8ea6cf", mtn2="#6f86b4", snow="#eef4ff", hill="#62b54f", hill2="#3f8f3d",
          tree="#2c6a35", grass="#79cc4c", grass2="#3f9a36", dirt="#a56f40", dirt2="#7d522d", dirt3="#583820",
          rock="#8f8f99", rockhi="#c2c2cc", rockdk="#5d5d69", ink="#1a1720",
          skin="#f2c49b", skin2="#d79f70", skin3="#a86d45", frame="#222228", lens="#cfeaff", glint="#ffffff",
          tee="#f8f9fb", tee2="#d6dbe5", tee3="#a9b1c2", pants="#1c1d24", pants2="#363a49", belt="#0e0e12",
          shoe="#ffffff", shoe2="#d5dae3", sole="#8e95a2", lace="#a3acbf", wood="#b07840", wood2="#7c5028",
          steel="#e6ebf2", steel2="#9099a8", steel3="#5a6170", spark="#fff27a", spark2="#ffa31a",
          dust="#e9dcc2", sweat="#7fcfff", app="#0060df", appfg="#ffffff", cfpfold="#9cc2f5", fd="#2563eb",
          far="#b3c6e6", far2="#9cb1d9", snow2="#d3def3", ridge="#7c9fbb", ridge2="#62859f",
          water="#4f9fdc", water2="#86c3f0", flower="#ff5a6e", mush="#e0463c", rim="#62b54f")
NIGHT = pal(**COMMON,
            sky1="#0b1026", sky2="#121a3a", sky3="#1b2652", sun="#f4f1d6", sun2="#c9c5a6", cloud="#ffffff",
            cloud2="#8f9ccc", mtn="#25325e", mtn2="#1a2449", snow="#56659a", hill="#1f4a3a", hill2="#16362b",
            tree="#0f2620", grass="#2f6b3a", grass2="#1f4d2b", dirt="#4f3a2c", dirt2="#3b2b21", dirt3="#271c16",
            rock="#5f6170", rockhi="#8d90a3", rockdk="#3d3f4c", ink="#04050b",
            skin="#e4b487", skin2="#c08a5e", skin3="#8e5c3a", frame="#14141a", lens="#7f9ad0", glint="#ffffff",
            tee="#e9ecf4", tee2="#bcc3d3", tee3="#8e97ad", pants="#22242e", pants2="#40455a", belt="#0a0a0e",
            shoe="#eef1f7", shoe2="#c3c9d6", sole="#7a8190", lace="#8f98ad", wood="#9a6838", wood2="#6a4422",
            steel="#dde3ec", steel2="#848da0", steel3="#4c5262", spark="#ffe066", spark2="#ffa31a",
            dust="#5d5a7a", sweat="#7fcfff", app="#6cb4ff", appfg="#06121f", cfpfold="#1f5fae", fd="#2563eb",
            far="#1f2b55", far2="#18234a", snow2="#3f4c7e", ridge="#1d3052", ridge2="#162641",
            water="#1a2a5a", water2="#2f4580", flower="#b04a6e", mush="#9e3a3a", rim="#5f8fa0")


def h(n):
    n = (n * 374761393 + 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def runs(f):
    if f >= RUN_START:
        return f - RUN_START
    if f < DIG_START:
        return f + NF - RUN_START
    return NF - RUN_START + DIG_START


def scroll(f):
    return runs(f) * SPEED            # 0..132, a whole number of periods of every layer


# ------------------------------------------------------------------ background
# depth, far to near: sky, far snowy peaks (still), clouds (drift), ridge with forest edge (1/3),
# lake glints, hills with trees (1/2), ground with fence/sign/bushes/flowers (1). Every moving
# layer travels a whole number of its periods per loop, so the loop is seamless.
def strip(c, period, painter, decor=None):
    img = Image.new("RGBA", (period + W, H), (0, 0, 0, 0))
    px = img.load()
    for x in range(period + W):
        painter(px, x, x % period, c)
    if decor:
        for x0 in range(-period, period + W, period):
            decor(px, x0, c, period + W)
    return img


def put(px, x, y, col, w):
    if 0 <= x < w and 0 <= y < H:
        px[x, y] = col


def far_top(x):
    return 43 - 7 * math.sin(x / 23 + 0.5) - 5 * math.sin(x / 9.7 + 2) - 2.5 * math.sin(x / 5.1)


def paint_far(px, c):
    for x in range(W):
        top = round(far_top(x))
        shade = far_top(x + 0.5) - far_top(x - 0.5) > 0
        for y in range(top, GY):
            if y < 37 and y < top + 6:
                col = c["snow2"] if shade else c["snow"]
                if y == top + 5 or (y == top + 4 and x % 2):
                    col = c["far2"] if shade else c["far"]
            else:
                col = c["far2"] if shade else c["far"]
            px[x, y] = col


def mtn_top(x):
    teeth = (1, 2, 1, 0)[x % 4]                    # pine-forest edge on the ridge
    return 52 - 6 * math.sin(2 * math.pi * x / 44) - 3 * math.sin(2 * math.pi * x / 22 + 1.3) - teeth


def paint_mtn(px, x, xp, c):
    top = round(mtn_top(xp))
    shade = math.cos(2 * math.pi * xp / 44) < 0
    for y in range(top, GY):
        col = c["ridge2"] if shade or (y > top + 5 and (x + y) % 2) or y > top + 8 else c["ridge"]
        px[x, y] = col


def hill_top(x):
    return 63 - 4 * math.sin(2 * math.pi * x / 66) - 2 * math.sin(2 * math.pi * 3 * x / 66 + 2)


def paint_hill(px, x, xp, c):
    top = round(hill_top(xp))
    for y in range(top, GY):
        px[x, y] = c["hill2"] if (y > top + 4 and (x + y) % 2 == 0) or y > top + 7 else c["hill"]
    px[x, top] = c["rim"]


def pine(px, x, base, hgt, c, w):
    for k in range(hgt):
        half = (k % 4 + 1 + k // 4) // 2 + (1 if k % 4 == 3 else 0)
        y = base - hgt + k
        for dx in range(-half, half + 1):
            put(px, x + dx, y, c["hill2"] if dx > 0 else c["tree"], w)
    put(px, x, base, c["dirt3"], w)


def round_tree(px, x, base, r, c, w):
    put(px, x, base, c["dirt3"], w)
    put(px, x, base - 1, c["dirt3"], w)
    cy = base - 2 - r
    for dy in range(-r, r + 1):
        for dx in range(-r - 1, r + 2):
            if (dx / (r + 1.2)) ** 2 + (dy / (r + 0.2)) ** 2 <= 1:
                col = c["hill"] if dx + dy < -r // 2 else c["tree"] if dx + dy > r // 2 else c["hill2"]
                put(px, x + dx, cy + dy, col, w)


def decor_hill(px, x0, c, w):
    for tx, kind, size in ((5, "p", 9), (14, "r", 3), (22, "p", 6), (33, "r", 4), (45, "p", 11),
                           (52, "p", 7), (60, "r", 2)):
        base = round(hill_top(tx)) + 1
        if kind == "p":
            pine(px, x0 + tx, base, size, c, w)
        else:
            round_tree(px, x0 + tx, base, size, c, w)


def paint_ground(px, x, xp, c):
    for y in range(GY, H):
        dpt = y - GY
        if dpt < 3:
            col = c["grass"] if dpt == 0 else (c["grass2"] if (xp + y) % 3 else c["grass"])
        else:
            col = c["dirt"] if dpt < 8 else (c["dirt2"] if dpt < 13 else c["dirt3"])
            if dpt in (8, 13) and (xp + y) % 2:
                col = c["dirt"] if dpt == 8 else c["dirt2"]
        px[x, y] = col
    for sx, sy in ((6, 78), (19, 83), (30, 77), (38, 86), (71, 80), (90, 85), (104, 78), (121, 84)):
        if sx <= xp <= sx + 3:
            px[x, sy] = c["rockhi"] if xp == sx else c["rock"]
            px[x, sy + 1] = c["rockdk"]


def decor_ground(px, x0, c, w):
    g = GY - 1
    # fence (behind the path), well away from where he digs
    for k, fx in enumerate(range(112, 132, 6)):
        for y in range(g - 6, g + 1):
            put(px, x0 + fx, y, c["wood2"] if y > g - 6 else c["wood"], w)
        put(px, x0 + fx + 1, g - 6, c["wood2"], w)
    for fy in (g - 5, g - 2):
        for xx in range(111, 132):
            put(px, x0 + xx, fy, c["wood"] if xx % 6 else c["wood2"], w)
    # signpost with an arrow pointing the way he runs
    for y in range(g - 9, g + 1):
        put(px, x0 + 22, y, c["wood2"], w)
    for j, row in enumerate(["wwwwwww.", "wAAAAAww", "wwwwwww."]):
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, x0 + 19 + i, g - 10 + j, c["wood"] if ch == "w" else c["dirt3"], w)
    # bushes
    for bx, r in ((5, 3), (40, 2), (128, 2)):
        for dy in range(-r, 1):
            for dx in range(-r - 2, r + 3):
                if (dx / (r + 2.5)) ** 2 + (dy / (r + 0.5)) ** 2 <= 1:
                    put(px, x0 + bx + dx, g + dy, c["hill"] if dy < -r // 2 and dx < 1 else c["grass2"], w)
    # flowers and a mushroom pair
    for i, fx in enumerate((11, 15, 29, 35, 47, 76, 98, 117, 125)):
        put(px, x0 + fx, g, c["grass2"], w)
        put(px, x0 + fx, g - 1, c["flower"] if i % 2 else c["sun2"], w)
    for mx in (45, 48):
        put(px, x0 + mx, g, c["cloud"], w)
        for dx in (-1, 0, 1):
            put(px, x0 + mx + dx, g - 1, c["mush"], w)
        put(px, x0 + mx, g - 1, c["cloud"], w)


def sky(c, night):
    img = Image.new("RGBA", (W, H), c["sky1"])
    px = img.load()
    for y in range(GY):
        for x in range(W):
            t = y + (x + y) % 2 * 0.7
            px[x, y] = c["sky1"] if t < 27 else c["sky2"] if t < 50 else c["sky3"]
    d = ImageDraw.Draw(img)
    if not night:
        d.ellipse((192, 7, 210, 25), fill=c["sun2"])
        d.ellipse((194, 9, 208, 23), fill=c["sun"])
        for a in range(0, 360, 45):
            r = math.radians(a)
            for k in (13, 14, 15):
                px[round(201 + k * math.cos(r)), round(16 + k * math.sin(r))] = c["sun2"]
    else:
        d.ellipse((190, 6, 208, 24), fill=c["sun"])
        for cx, cy, r in ((196, 12, 2), (202, 18, 1), (197, 19, 1), (203, 10, 1)):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c["sun2"])
    paint_far(px, c)
    return img


def cloud_strip(c, period, clouds):
    img = Image.new("RGBA", (period + W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for x0 in range(0, period + W + period, period):
        for cx, cy, s in clouds:
            cx += x0
            for dx, dy, r in ((0, 0, 5), (6, 1, 4), (-6, 2, 3), (3, -3, 4)):
                rr = r * s
                d.ellipse((cx + dx * s - rr, cy + dy * s - rr, cx + dx * s + rr, cy + dy * s + rr), fill=c["cloud"])
            d.rectangle((cx - 8 * s, cy + 3 * s, cx + 9 * s, cy + 4 * s), fill=c["cloud2"])
    return img


STARS = [(int(h(i) * 236) + 2, int(h(i + 99) * 50) + 1, i % 4) for i in range(48)]
BIRD = (["x...x", ".x.x.", "..x.."], [".....", ".xxx.", "x.x.x"])
# ------------------------------------------------------------------ character
HEAD = [  # 12 x 16, facing right. Undercut, top swept back and up.
          # K hair, k highlight, f faded side, S skin, s shade, t deep shade,
          # G glasses frame, L lens, W glint, E eye, m mouth, n nose
    "......kkKK..",
    "...KkkkKKKK.",
    ".KKkkKKKkKKK",
    "KKkKKKkkKKKK",
    "KKKKKKKKKKKK",
    "fKKKKKKKKKKS",
    "fffffSSSSSSS",
    "fffsSSSSSSSS",
    "ffsGGGGGGGGG",
    "fstSSGLWLGLG",
    "fstSSGLELGLn",
    "ffsSSGGGGGGS",
    ".fsSSSSSSSSS",
    ".fssSSSSSmmS",
    "..tsSSSSSSS.",
    "...tssSSss..",
]
SMILE = {(13, 8): "m", (13, 9): "S", (13, 10): "m", (12, 9): "S"}
HEAD_KEYS = dict(K="hair", k="hair2", f="fade", S="skin", s="skin2", t="skin3", G="frame", L="lens", W="glint",
                 E="ink", m="skin3", n="skin2")
SHOE = ["..WlWW..", "WWWWWWWw", "oooooooo"]
SHOE_KEYS = dict(W="shoe", w="shoe2", l="lace", o="sole")
# ---- the item that pops out of the rock (swap rows and colour keys here) ----------------
# the user's own app icons, drawn as pixels from each app's favicon.svg; add more here
CFP_ICON = [".PPPPPPPPPP.", "PPIPPPPPPIPP", "PPPPPPPPPPPP", "IIIIIIIIIIII", "PPPPPPPPPPPP",
            "PPPIIIIIIPPP", "PPPIIIIIPPPP", "PPPIIIIIIPPP", "PPPIPPPPPPPP", "PPPIPPPPPFFF",
            "PPPPPPPPPFF.", ".PPPPPPPPF.."]
FILEDROP_ICON = [".BBBBBBBBBB.", "BBBBBBBWBBBB", "BBBBBBWWBBBB", "BBBBBWWBBBBB", "BBBBWWBBBBBB",
                 "BBBWWWWWWBBB", "BBBBBBWWBBBB", "BBBBBWWBBBBB", "BBBBWWBBBBBB", "BBBBWBBBBBBB",
                 "BBBBBBBBBBBB", ".BBBBBBBBBB."]
POPS = [(CFP_ICON, dict(P="app", F="cfpfold", I="appfg")),       # Calls For Papers Tracker
        (FILEDROP_ICON, dict(B="fd", W="cloud"))]                # File Drop

# run cycle, 8 frames (degrees, + = backwards)
THIGH = (-34, -16, 0, 17, 34, 18, 2, -16)
SHIN = (8, 14, 24, 32, 42, 85, 95, 52)
BOB = (-1, 0, 1, 0, -1, 0, 1, 0)


def pose(f):
    """Everything about the body in frame f."""
    if f >= RUN_START or f < DIG_START:
        k = runs(f) % 8
        return dict(kind="run", k=k, bob=BOB[k], lean=1,
                    legs=((THIGH[k], SHIN[k]), (THIGH[(k + 4) % 8], SHIN[(k + 4) % 8])),
                    pick=-158 + 2 * BOB[k], carry=True, back_arm=(THIGH[k] * 1.4, -70), smile=False,
                    hair=-BOB[k])
    i = f - DIG_START
    p = dict(kind="dig", bob=1, lean=0, legs=((-28, 16), (28, 8)), back_arm=None, smile=False, hair=0, k=0,
             carry=False)
    if i < 2:                                   # skid to a stop
        p.update(legs=((-30 + 6 * i, 10), (24, 24 - 8 * i)), pick=-158, carry=True, lean=1 - i, bob=1,
                 hair=(1, -1)[i])
        return p
    j = f - SWINGS[0]
    if 0 <= j < 30:
        s = j % 10
        p["pick"] = (-110, -140, -160, -162, -70, 26, 30, 22, 12, -40)[s]
        p["lean"] = (0, -1, -1, -1, 1, 2, 2, 2, 1, 0)[s]
        p["bob"] = (1, 1, 2, 2, 1, 2, 3, 2, 2, 1)[s]
        return p
    i = f - (SWINGS[-1] + 10)                   # 54..57: satisfied pose, then lean in to run
    p["pick"] = (-60, -158, -158, -158)[i]
    p["carry"] = i > 0
    p["back_arm"] = (None, (-150, -60), (-165, -40), (-20, -70))[i]
    p["smile"] = i in (1, 2, 3)
    p["bob"] = (1, 0, -1, 1)[i]
    p["lean"] = (0, 0, 0, 2)[i]
    if i == 3:
        p["legs"] = ((-20, 20), (30, 20))
    return p


def leg_pts(hx, hy, a, b):
    ra, rb = math.radians(a), math.radians(a + b)
    kx, ky = hx - 7 * math.sin(ra), hy + 7 * math.cos(ra)
    fx, fy = kx - 7 * math.sin(rb), ky + 7 * math.cos(rb)
    return (hx, hy), (round(kx), round(ky)), (round(fx), min(round(fy), GY - 3))


def thick(px, p0, p1, w, col, col2=None):
    """Thick pixel segment; col2 (if given) paints the centre line (trouser crease)."""
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        for dx in range(-(w // 2), w - w // 2):
            for dy in range(-(w // 2), w - w // 2):
                px[round(x + dx), round(y + dy)] = col
    if col2:
        for i in range(1, n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            px[round(x), round(y)] = col2


def blit(px, rows, x0, y0, keys, c, override=None):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if override and (j, i) in override:
                ch = override[(j, i)]
            if ch != ".":
                px[x0 + i, y0 + j] = c[keys[ch]]


def arm_ik(s, hand, up=6, fore=6, bend=1):
    """Elbow for a two-part arm from shoulder s to hand."""
    dx, dy = hand[0] - s[0], hand[1] - s[1]
    d = max(min(math.hypot(dx, dy), up + fore - 0.5), 1)
    a = (up * up - fore * fore + d * d) / (2 * d)
    hgt = math.sqrt(max(up * up - a * a, 0))
    mx, my = s[0] + a * dx / d, s[1] + a * dy / d
    return round(mx - bend * hgt * dy / d), round(my + bend * hgt * dx / d)


def pick_geom(sx, sy, ang, carry=False):
    """carry: handle rests on the shoulder, hand in front, head behind the back."""
    r = math.radians(ang)
    d, n = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))
    hd, ln = (-5, 17) if carry else (9, 15)
    hand = (sx + hd * d[0], sy + hd * d[1])
    end = (hand[0] + ln * d[0], hand[1] + ln * d[1])
    head = []
    for t in range(-9, 10):                    # two pointed ends, thick in the middle
        back = t * t / 14
        for w in ((-1, 0, 1) if abs(t) <= 1 else (0, 1) if abs(t) <= 5 else (0,)):
            head.append((round(end[0] + t * n[0] - (back - w) * d[0]),
                         round(end[1] + t * n[1] - (back - w) * d[1]), abs(t), w))
    tip = head[-1][:2] if ang > -90 else head[0][:2]
    return hand, end, head, tip, d


def draw_pick(px, c, sx, sy, ang, carry=False):
    hand, end, head, _, d = pick_geom(sx, sy, ang, carry)
    butt = 2 if carry else 5
    start = (hand[0] - butt * d[0], hand[1] - butt * d[1])
    n = 22
    for i in range(n + 1):
        x, y = start[0] + (end[0] - start[0]) * i / n, start[1] + (end[1] - start[1]) * i / n
        px[round(x - d[1] * 0.9), round(y + d[0] * 0.9)] = c["wood2"]
        px[round(x), round(y)] = c["wood2"] if i % 5 == 2 else c["wood"]
    for x, y, t, w in head:
        px[x, y] = (c["steel3"] if t >= 8 or (t <= 1 and w == -1) else
                    c["steel"] if (w == 1 and t <= 3) else c["steel2"])
    return hand


def draw_person(layer, f, c, night):
    p = pose(f)
    px = layer.load()
    hy = 55 + p["bob"]
    lean = p["lean"]
    (fa, fb), (ba, bb) = p["legs"]
    sh = (CX + 1 + lean, hy - 11)                  # shoulder

    def leg(a, b, hx, far):
        hip, knee, ank = leg_pts(hx, hy + 1, a, b)
        col = c["belt"] if far else c["pants"]
        thick(px, hip, knee, 3, col, c["pants2"])
        thick(px, knee, ank, 3, col, c["pants2"])
        blit(px, SHOE, ank[0] - 3, ank[1], SHOE_KEYS, c)

    if p["back_arm"] is not None and p["kind"] == "run":
        ua, fa_ = p["back_arm"]
        s = (sh[0] - 1, sh[1] + 1)
        r1 = math.radians(ua)
        el = (round(s[0] - 6 * math.sin(r1)), round(s[1] + 6 * math.cos(r1)))
        r2 = math.radians(ua + fa_)
        hd = (round(el[0] - 5 * math.sin(r2)), round(el[1] + 5 * math.cos(r2)))
        thick(px, s, el, 3, c["tee2"])
        thick(px, el, hd, 2, c["skin2"])
    leg(ba, bb, CX - 1, True)
    # torso: white tee with shading and a fold, sheared by lean
    for y in range(hy - 12, hy - 1):
        off = round(lean * (hy - 2 - y) / 10)
        for x in range(CX - 4, CX + 5):
            col = c["tee"]
            if x >= CX + 3 or (x == CX - 4 and y > hy - 10):
                col = c["tee2"]
            if (x - CX, y - hy) in ((1, -5), (2, -6), (0, -4)):
                col = c["tee3"]
            if y >= hy - 3 and x >= CX + 2:
                col = c["tee3"]
            px[x + off, y] = col
    for x in range(CX - 4, CX + 5):                # belt
        px[x, hy - 1] = c["belt"]
        px[x, hy] = c["pants"]
    px[CX + 3, hy - 1] = c["steel2"]
    # neck + head
    nx = CX - 1 + lean
    for y in (hy - 14, hy - 13):
        for x in (nx, nx + 1, nx + 2):
            px[x, y] = c["skin2"] if x == nx else c["skin"]
    px[nx + 1, hy - 12] = c["skin2"]                # crew neck opening
    head_x, head_y = CX - 6 + lean, hy - 29
    ov = dict(SMILE) if p["smile"] else {}
    if p["hair"] < 0:                               # top squashes down
        ov.update({(0, i): "." for i in range(12)})
    blit(px, HEAD, head_x, head_y, HEAD_KEYS, c, ov)
    if p["hair"] > 0:                               # top lifts: swept tips flick up
        for i in range(5, 10):
            px[head_x + i, head_y - 1] = c["hair2"] if i < 7 else c["hair"]
    leg(fa, fb, CX + 1, False)
    if p["back_arm"] is not None and p["kind"] != "run":   # happy pose: fist up
        ua, fa_ = p["back_arm"]
        s = (sh[0] - 2, sh[1] + 1)
        r1 = math.radians(ua)
        el = (round(s[0] - 6 * math.sin(r1)), round(s[1] + 6 * math.cos(r1)))
        r2 = math.radians(ua + fa_)
        hd = (round(el[0] - 5 * math.sin(r2)), round(el[1] + 5 * math.cos(r2)))
        thick(px, s, el, 3, c["tee"])
        thick(px, el, hd, 2, c["skin"])
        thick(px, hd, (hd[0] + 1, hd[1]), 2, c["skin2"])
    # pickaxe and arms (both hands on the handle while digging)
    hand = draw_pick(px, c, sh[0], sh[1], p["pick"], p["carry"])
    hand = (round(hand[0]), round(hand[1]))
    bend = 1 if p["carry"] else -1 if p["pick"] < -90 else 1
    if p["kind"] == "dig" and p["back_arm"] is None:
        r = math.radians(p["pick"])
        grip = (round(hand[0] - 3 * math.cos(r)), round(hand[1] - 3 * math.sin(r)))
        s2 = (sh[0] - 1, sh[1] + 1)
        el = arm_ik(s2, grip, bend=bend)
        thick(px, s2, el, 2, c["tee2"])
        thick(px, el, grip, 2, c["skin2"])
    el = arm_ik(sh, hand, bend=bend)
    thick(px, sh, el, 3, c["tee"])
    thick(px, el, hand, 2, c["skin"])
    px[hand[0], hand[1]] = c["skin2"]
    return p


# ------------------------------------------------------------------ rock
def hit_point():
    p = pose(IMPACTS[0])
    hy = 55 + p["bob"]
    return pick_geom(CX + 1 + p["lean"], hy - 11, p["pick"])[3]


HIT = hit_point()
RX, RY = 13.5, 9
_CY = GY - RY + 0.5
ROCK_C = (round(HIT[0] + RX * math.sqrt(max(0.0, 1 - ((HIT[1] - _CY) / RY) ** 2)) - 1), _CY)


def rock_pixels():
    cx, cy = ROCK_C
    pts = {}
    for y in range(GY - 22, GY):
        for x in range(int(cx - 18), int(cx + 19)):
            a = math.atan2(y - cy, x - cx)
            r = 1 + 0.1 * math.sin(3 * a + 0.5) + 0.05 * math.sin(7 * a)
            if ((x - cx) / (RX * r)) ** 2 + ((y - cy) / (RY * r)) ** 2 <= 1:
                nx, ny = (x - cx) / RX, (y - cy) / RY
                light = -0.62 * nx - 0.78 * ny
                k = "rockhi" if light > 0.5 else "rockdk" if light < -0.2 else "rock"
                v = h(x * 31 + y * 7)
                if v < 0.1:
                    k = "rockdk" if k != "rockdk" else "rock"
                elif v > 0.92 and k == "rock":
                    k = "rockhi"
                pts[(x, y)] = k
    return pts


ROCK = rock_pixels()
CRACKS = (
    [(HIT[0] + i, HIT[1] + j) for i, j in ((1, 1), (2, 1), (3, 2), (4, 3), (5, 3), (5, 4))],
    [(HIT[0] + i, HIT[1] + j) for i, j in ((6, 5), (7, 5), (8, 4), (9, 4), (10, 3), (11, 3), (12, 2),
                                            (6, 6), (6, 7), (7, 8), (7, 9), (9, 5), (10, 6))],
)
CHUNK_V = [(-1.8, -3.2), (-0.7, -4.0), (1.0, -4.2), (2.2, -3.0), (2.6, -1.4), (0.4, -1.6)]


def sector(x, y):
    a = math.atan2(y - ROCK_C[1], x - ROCK_C[0])
    return int(((a + math.pi) / (2 * math.pi)) * 6) % 6


# ------------------------------------------------------------------ frame
def outline(layer, c):
    src = layer.load()
    out = layer.copy()
    dst = out.load()
    for y in range(H):
        for x in range(W):
            if src[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H and src[xx, yy][3]:
                        dst[x, y] = c["ink"]
                        break
    return out


def disc(px, cx, cy, r, col, sparse=False):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and 0 <= x < W and 0 <= y < GY and (not sparse or (x + y) % 2):
                px[x, y] = col


def sky_life(img, px, f, c, night, skies, clouds):
    if not night:
        for lay, period, speed in clouds:             # drift on their own, two speeds
            off = int(f * speed) % period
            img.alpha_composite(lay.crop((off, 0, off + W, H)))
        for b, (dx, dy, ph) in enumerate(((0, 0, 0), (-9, 5, 1), (-16, -2, 2))):   # birds cross once
            x = -12 + 4 * (f - 6) + dx
            y = 20 + dy + round(2 * math.sin(f / 5 + b))
            rows = BIRD[(f // 2 + ph) % 2]
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch == "x" and 0 <= x + i < W:
                        px[x + i, y + j] = c["ink"]
    else:
        t = f - 30                                    # one shooting star per loop
        if 0 <= t <= 5:
            hx, hy = 40 + 7 * t, 5 + 3 * t
            for k in range(6):
                x, y = hx - 2 * k, hy - k
                if 0 <= x < W and px[x, y] in skies:
                    px[x, y] = c["cloud"] if k < 2 else c["cloud2"]


def lake(px, f, s, c):
    for y in range(56, 62):
        for x in range(W):
            px[x, y] = c["water2"] if y == 56 or (y == 57 and x % 2) else c["water"]
    for i in range(16):                               # glints drift with the ridge and twinkle
        if (f + i * 5) % 10 < 6:
            x = (int(h(i + 7) * 44) - int(s / 3)) % 44 + 44 * (i % 6)
            y = 57 + i % 4
            for dx in (0, 1, 2)[: 1 + i % 3]:
                if x + dx < W:
                    px[x + dx, y] = c["cloud"] if dx == 0 else c["water2"]


TUFTS = [int(h(i + 300) * 132) for i in range(14)]
FIREFLIES = [(h(i + 500) * W, 58 + h(i + 600) * 12, h(i + 700) * 6.28) for i in range(10)]


def ground_life(px, f, s, c, night):
    sway = (0, 1, 0, -1)
    for i, tx in enumerate(TUFTS):                    # grass tufts sway in the wind
        b = sway[(f // 4 + i) % 4]          # 80 frames = 20 sway steps, seamless
        for k in range(2):
            x = (tx - s) % 132 + 132 * k
            for j, (bx, hgt) in enumerate(((-1, 2), (0, 3), (1, 2))):
                for yy in range(hgt):
                    xx = x + bx + (b if yy == hgt - 1 else 0)
                    if 0 <= xx < W:
                        px[xx, GY - 1 - yy] = c["grass"] if j == 1 or yy else c["grass2"]
    if night:
        for i, (x0, y0, ph) in enumerate(FIREFLIES):  # fireflies wander and blink
            if (f + i * 5) % 16 < 10:
                x = round(x0 + 4 * math.sin(2 * math.pi * f / 40 + ph)) % W
                y = round(y0 + 2 * math.sin(2 * math.pi * f / 20 + ph))
                px[x, y] = c["spark"]


def frame(f, c, night, base, layers, pop=0):
    """Frame f (0..NF-1) of one pass; pass number pop picks the icon that pops out."""
    img = base.copy()
    px = img.load()
    s = scroll(f)
    skies = (c["sky1"], c["sky2"], c["sky3"])
    if night:
        for i, (x, y, kind) in enumerate(STARS):
            if (kind == 0 and (f + i * 7) % 20 >= 16) or px[x, y] not in skies:
                continue
            px[x, y] = c["cloud"] if kind < 2 else c["cloud2"]
            if kind == 1 and (f // 10 + i) % 4 == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    px[x + dx, y + dy] = c["cloud2"]
    sky_life(img, px, f, c, night, skies, layers["clouds"])
    for name in ("ridge", "hill", "ground"):
        lay, period, factor = layers[name]
        off = int(s * factor) % period
        img.alpha_composite(lay.crop((off, 0, off + W, H)))
        if name == "ridge":
            lake(px, f, s, c)
    ground_life(px, f, s, c, night)

    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fpx = fx.load()
    world = -scroll(f) if f >= RUN_START else 0

    # the rock (the next one rolls in while running)
    if f <= BREAK or f >= RUN_START:
        dx = 0
        for i in IMPACTS:
            dx = {i + 1: 1, i + 2: -1, i + 3: 1}.get(f, dx)
        if f >= RUN_START or f < DIG_START:
            dx = SPEED * (NF - RUN_START + DIG_START - runs(f))
        flash = f in IMPACTS
        for (x, y), k in ROCK.items():
            if 0 <= x + dx < W:
                fpx[x + dx, y] = c["rockhi"] if flash and k != "rockdk" else c[k]
        if DIG_START <= f <= BREAK:
            for n, cr in enumerate(CRACKS):
                if f >= IMPACTS[n]:
                    for (x, y) in cr:
                        fpx[x + dx, y] = c["ink"]
    age = f - BREAK if f > BREAK else f + NF - BREAK
    if 1 <= age <= 16:
        for (x, y), k in ROCK.items():
            vx, vy = CHUNK_V[sector(x, y)]
            t = age
            yy = y + vy * t + 0.42 * t * t
            land = GY - 1 - (ROCK_C[1] + RY - y) // 3
            xx = x + vx * t * (0.5 if yy > land else 1) + world
            if age >= 12 and age % 2:
                continue
            yy = min(yy, land)
            if 0 <= xx < W:
                fpx[int(xx), int(yy)] = c[k]
    # one of the user's app icons pops out of the rock per pass, with a sparkle
    for k, (rows, keys) in ((pop, POPS[pop % len(POPS)]),):
        n = 1
        a = age - 2
        if not (0 <= a <= 10) or (a >= 9 and a % 2):
            continue
        rise = min(a, 5) * 3.2 + max(0, a - 5) * 0.6
        tx = int(ROCK_C[0] - len(rows[0]) // 2 + (k - (n - 1) / 2) * 15 * min(a + 1, 4) / 4)
        ty = int(GY - 16 - rise)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    fpx[tx + i, ty + j] = c[keys[ch]]
        if 2 <= a <= 7:                                # sparkle at a corner, twinkling
            sx, sy = tx + (len(rows[0]) + 1 if k % 2 else -2), ty - 1
            arm = 2 if a % 2 else 1
            for d in range(-arm, arm + 1):
                for xx, yy in ((sx + d, sy), (sx, sy + d)):
                    fpx[xx, yy] = c["cloud"] if d == 0 else c["spark"]

    person = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p = draw_person(person, f, c, night)
    fx.alpha_composite(person)
    img.alpha_composite(outline(fx, c))

    # sparks, chips and dust at each hit
    hx, hy = HIT
    for i in IMPACTS:
        t = f - i
        if t == 0:
            disc(px, hx, hy, 1.6, c["cloud"])
            for a in range(-180, 1, 30):
                r = math.radians(a)
                for k in (3, 4):
                    px[round(hx + k * math.cos(r)), round(hy + k * math.sin(r))] = c["spark"]
        if t == 1:
            for a in range(-170, 11, 20):
                r = math.radians(a)
                for k in (4, 5, 6, 7):
                    px[round(hx + k * math.cos(r)), round(hy + k * math.sin(r))] = c["spark"] if k < 6 else c["spark2"]
        if t == 2:
            for a in (-160, -120, -75, -30, 5):
                r = math.radians(a)
                px[round(hx + 8 * math.cos(r)), round(hy + 8 * math.sin(r))] = c["spark2"]
        if 1 <= t <= 6:
            for j, (vx, vy) in enumerate(((-1.6, -2.6), (0.6, -3.2), (2.0, -1.8), (-0.6, -2.0))):
                x, y = hx + vx * t, hy + vy * t + 0.55 * t * t
                if y < GY - 1:
                    px[int(x), int(y)] = c["rockhi"] if j % 2 else c["rock"]
                    px[int(x) + 1, int(y)] = c["rockdk"]
            big = i == BREAK
            for k, bx in enumerate((ROCK_C[0] - 13, ROCK_C[0] + 13) if big else (hx - 3,)):
                cx = bx + (-t if k == 0 else t) * (1.2 if big else 0.8)
                rad = min(t, 3) * (1.5 if big else 0.9) + 0.8
                disc(px, cx, GY - 1 - rad * 0.6 - t * 0.3, rad, c["dust"], sparse=t >= 5)
    # sweat drop on the 2nd and 3rd recoil and in the happy pose
    for start in (SWINGS[1] + 6, SWINGS[2] + 6, SWINGS[2] + 11):
        t = f - start
        if 0 <= t <= 4:
            bx = CX - 7 + p["lean"] - t
            by = 55 + p["bob"] - 26 - 2 * t + int(0.6 * t * t)
            px[bx, by] = c["sweat"]
            px[bx, by + 1] = c["sweat"]
            px[bx - 1, by + 1] = c["cloud"]
    # dust from the feet while running, breath puffs after each hit at night
    if p["kind"] == "run":
        for a2 in range(4):
            g = (f - a2) % NF
            if pose(g)["kind"] == "run" and runs(g) % 4 == 2:
                disc(px, CX - 6 - a2 * (SPEED + 1), GY - 2 - a2 * 0.5, 0.8 + a2 * 0.6, c["dust"], sparse=a2 >= 3)
    elif night:
        for s0 in SWINGS:
            t = f - (s0 + 7)
            if 0 <= t <= 1:
                disc(px, CX + 9 + p["lean"] + t * 2, 55 + p["bob"] - 17 - t, 1 + t, c["cloud2"], sparse=t == 1)
    return img


def build(theme):
    night = theme == "dark"
    c = NIGHT if night else DAY
    base = sky(c, night)
    layers = {"clouds": [(cloud_strip(c, 120, ((30, 13, 1.3),)), 120, 1.5),
                         (cloud_strip(c, 80, ((50, 25, 0.7),)), 80, 1.0)],
              "ridge": (strip(c, 44, paint_mtn), 44, 1 / 3),
              "hill": (strip(c, 66, paint_hill, decor_hill), 66, 0.5),
              "ground": (strip(c, 132, paint_ground, decor_ground), 132, 1.0)}
    cols = sorted(set(c.values()))
    palimg = Image.new("P", (1, 1))
    flat = [v for col in cols for v in col[:3]]
    index = {col[:3]: i for i, col in enumerate(cols)}
    palimg.putpalette(flat + [0, 0, 0] * (256 - len(cols)))
    native, frames = [], []
    for g in range(NF * len(POPS)):              # one full pass per icon, then it loops
        rgb = frame(g % NF, c, night, base, layers, g // NF).convert("RGB")
        q = Image.new("P", (W, H))                 # exact palette lookup (quantize() merges near colours)
        q.putpalette(flat + [0, 0, 0] * (256 - len(cols)))
        q.putdata([index[v] for v in rgb.getdata()])
        native.append(q)
        frames.append(q.resize((W * SCALE, H * SCALE), Image.NEAREST))
    out = os.path.join(HERE, f"digging-{theme}.gif")
    # optimize=True: Pillow turns pixels unchanged since the last frame transparent (disposal 1)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True, disposal=1)
    return out, native, len(cols)


def check(out):
    im = Image.open(out)
    fr, durs = [], []
    for i in range(im.n_frames):
        im.seek(i)
        durs.append(im.info.get("duration"))
        fr.append(im.convert("RGB").tobytes())
    same = [i for i in range(len(fr)) if fr[i] == fr[(i + 1) % len(fr)]]
    return (f"{os.path.basename(out)}: {os.path.getsize(out)} bytes, {im.n_frames} frames, {sum(durs)} ms, "
            f"durations {sorted(set(durs))}, loop={im.info.get('loop')}, size {im.size}, identical neighbours {same}")


def load_pop_icons(paths, size=12):
    """Replace POPS with the user's own images: scaled to fit size x size, transparent
    background kept (alpha < 128 is see-through), at most 8 colours per icon."""
    pops = []
    for n, path in enumerate(paths):
        if os.path.splitext(path)[1].lower() == ".svg":
            try:
                import cairosvg
            except ModuleNotFoundError as exc:
                if exc.name != "cairosvg":
                    raise
                raise SystemExit("SVG icons require CairoSVG. Install it with: pip install CairoSVG") from exc
            source = BytesIO(cairosvg.svg2png(url=path, output_width=size, output_height=size))
        else:
            source = path
        with Image.open(source) as image:
            im = image.convert("RGBA")
        im.thumbnail((size, size), Image.LANCZOS)
        alpha = im.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        q = im.convert("RGB").quantize(8, dither=Image.Dither.NONE).convert("RGB")
        rows, keys, codes = [], {}, {}
        for y in range(im.height):
            row = ""
            for x in range(im.width):
                if not alpha.getpixel((x, y)):
                    row += "."
                    continue
                rgb = q.getpixel((x, y))
                if rgb not in codes:
                    ch = "abcdefgh"[len(codes)]
                    codes[rgb] = ch
                    key = f"pop{n}{ch}"
                    keys[ch] = key
                    for pal_ in (DAY, NIGHT):
                        pal_[key] = (*rgb, 255)
                row += codes[rgb]
            rows.append(row)
        pops.append((rows, keys))
    POPS[:] = pops


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pop-icon", action="append", default=[], metavar="IMAGE",
                    help="image or SVG to pop out of the rock instead of the app icons (repeat for more)")
    args = ap.parse_args()
    if args.pop_icon:
        load_pop_icons(args.pop_icon)
    natives = {}
    for theme in ("light", "dark"):
        out, native, ncol = build(theme)
        natives[theme] = native
        print(check(out), f"colours {ncol}")
    pick = list(range(0, NF * len(POPS), 5))       # contact sheet: every 5th frame, light left, dark right
    cols = 4
    rows = (len(pick) + cols - 1) // cols
    sheet = Image.new("RGB", (2 * cols * W + 10, rows * H), "#808080")
    for t, theme in enumerate(("light", "dark")):
        for n, f in enumerate(pick):
            sheet.paste(natives[theme][f].convert("RGB"), ((n % cols) * W + t * (cols * W + 10), (n // cols) * H))
    sheet.save(os.path.join(HERE, "digging-sheet.png"))
    keys = [0, 1, 2, 3, 4, 5, 6, 7, 22, 25, 27, 28, 29, 30, 55, 56 + NF * (len(POPS) > 1)]   # close-up x4
    box = (CX - 22, 22, CX + 38, GY + 1)
    bw, bh = (box[2] - box[0]) * 4, (box[3] - box[1]) * 4
    close = Image.new("RGB", (8 * bw, 4 * bh), "#808080")
    for t, theme in enumerate(("light", "dark")):
        for n, f in enumerate(keys):
            im = natives[theme][f].convert("RGB").crop(box).resize((bw, bh), Image.NEAREST)
            close.paste(im, ((n % 8) * bw, (t * 2 + n // 8) * bh))
    close.save(os.path.join(HERE, "digging-closeup.png"))


if __name__ == "__main__":
    main()
