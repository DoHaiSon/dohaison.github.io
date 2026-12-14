# One animated drawing per paper. Each shows the paper's own idea, so papers on the same
# topic look different from each other. Animations are SVG/SMIL: small, no script, looping.
import math, random
from lib import *

P = {}


def reg(key, title):
    def deco(f):
        P[key] = (title, f)
        return f
    return deco


def ula(s, x, y0, n, gap, c=GRAY, r=6):
    s.line(x, y0 - 8, x, y0 + (n - 1) * gap + 8, c, 2.5)
    for i in range(n):
        s.circle(x, y0 + i * gap, r, fill=c)


# ======================================================================= tracking
@reg("Son2026InfoFusion", "Multi-view multi-object tracking with a parallel GLMB filter")
def _(s):
    # three cameras with overlapping fields of view watch a walker and a car;
    # below, the GLMB filter runs in parallel workers, one lane per view
    cams = ((58, 62, 40, BLUE), (342, 62, 140, ORANGE), (200, 292, -90, TEAL))
    for x, y, a, c in cams:
        r = math.radians(a)
        p1 = (x + 250 * math.cos(r - 0.42), y + 250 * math.sin(r - 0.42))
        p2 = (x + 250 * math.cos(r + 0.42), y + 250 * math.sin(r + 0.42))
        s.poly([(x, y), p1, p2], fill=c, fop=0.10)
    s.rect(62, 64, 276, 200, stroke=GRAY2, sw=2.5, r=18, dash="7 7")
    for x, y, a, c in cams:
        s.circle(x, y, 27, fill="#8E8E93", fop=0.12)
        s.icon("camera", x, y, 30, c, rotate=-a)
    d1 = "M110,215 C140,120 240,110 290,160 C330,200 250,245 180,235 C140,229 110,245 110,215 Z"
    d2 = "M290,100 C240,90 160,110 140,160 C120,210 220,200 260,170 C300,140 330,110 290,100 Z"
    for d, c, dur, name in ((d1, PURPLE, "7s", "pedestrian"), (d2, GREEN, "9s", "car")):
        s.path(d, stroke=c, sw=2.5, dash="2 9", op=0.6)
        s.add(f'<g>{a_path(d, dur)}<rect x="-21" y="-21" width="42" height="42" rx="7" fill="none" '
              f'stroke="{c}" stroke-width="3"/>')
        s.icon(name, 0, 0, 28 if name == "pedestrian" else 22, c)
        s.add("</g>")
    s.icon("parallel_workers", 92, 348, 56, GRAY)
    s.text(150, 357, "GLMB", size=24, fill=GRAY, anchor="start", weight=800)
    for i, c in enumerate((BLUE, ORANGE, TEAL)):
        y = 330 + i * 16
        s.line(250, y, 356, y, c, 5, dash="14 10", op=0.85).anim(a_flow("1s", 24))


@reg("Vu2026ICCAIS", "Deep learning solver for the linear assignment problem in tracking")
def _(s):
    # cost matrix -> network -> one match per row; tracks (walkers) are matched to
    # detections (boxes) and the matches light up in turn
    random.seed(4)
    perm = [2, 0, 3, 1]
    T = "6s"
    vals = [[random.uniform(0.12, 0.45) for _ in range(4)] for _ in range(4)]
    s.matrix(36, 60, 4, 4, cell=30, vals=vals, c=ORANGE)
    s.arrow(160, 120, 196, 120, GRAY)
    s.nn(250, 120, w=70, h=100, layers=(3, 4, 3), c=PURPLE, r=6)
    s.arrow(302, 120, 330, 120, GRAY)
    s.text(355, 128, "π", size=30, fill=BLUE, weight=800, italic=True)
    ly = [222 + i * 40 for i in range(4)]
    for i in range(4):
        for j in range(4):
            s.line(100, ly[i], 300, ly[j], GRAY2, 1.6, op=0.45)
    for i in range(4):
        t0 = 0.08 + i * 0.16
        kt = f"0;{t0:.2f};{t0 + 0.05:.2f};0.9;1"
        s.rect(36 + perm[i] * 30, 60 + i * 30, 27, 27, fill=BLUE, r=3, op=0).anim(a_op("0;0;1;1;0", T, kt))
        s.line(100, ly[i], 300, ly[perm[i]], BLUE, 4, op=0).anim(a_op("0;0;1;1;0", T, kt))
    for i in range(4):
        s.icon("pedestrian", 80, ly[i], 32, ORANGE)
        s.icon("bbox_2d", 320, ly[i], 30, BLUE, stroke=1.4)


@reg("HaiAnh2025APSIPA", "FlowEKF: an extended Kalman filter with a flow-based observation model")
def _(s):
    # top: a normalising flow bends a simple density into a complex one;
    # bottom: noisy measurements blink along the road and the EKF estimate rides the path,
    # its covariance growing (predict) and shrinking (update)
    T = "4s"
    s.rect(30, 40, 340, 120, fill=PURPLE, fop=0.07, stroke=PURPLE, sw=2.5, r=18)
    s.path("M50,135 C80,135 85,70 110,70 S140,135 170,135", stroke=GRAY, sw=4)
    s.arrow(182, 100, 218, 100, PURPLE)
    g1 = "M230,135 C250,135 255,70 280,70 C305,70 310,135 350,135"
    g2 = "M230,135 C240,135 245,60 262,62 C278,64 276,118 292,108 C305,98 312,80 350,135"
    s.path(g1, stroke=PURPLE, sw=4).anim(a_attr("d", f"{g1};{g2};{g2};{g1};{g1}", T, "0;0.35;0.55;0.9;1"))
    traj = "M50,330 C100,250 150,330 200,270 S300,220 350,200"
    s.path(traj, stroke=GRAY2, sw=4)
    for k, (x, y) in enumerate(((72, 280), (128, 318), (186, 262), (246, 268), (300, 206), (336, 236))):
        b = f"{k * 1.0:.1f}s"
        with s.g(a_op("0;1;1;0;0", "6s", "0;0.05;0.25;0.35;1", begin=b), op=0):
            s.icon("measurement", x, y, 22, ORANGE)
    s.add(f'<g>{a_path(traj, "6s")}'
          f'<ellipse rx="26" ry="16" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="2.5" '
          f'transform="rotate(-25)">{a_attr("rx", "18;34;18", "1.5s")}{a_attr("ry", "12;20;12", "1.5s")}</ellipse>')
    s.icon("car", 0, 0, 16, BLUE)
    s.add("</g>")
    s.text(200, 384, "EKF + flow", size=20, fill=GRAY, weight=700)


@reg("Loan2025ISCIT", "Robust sparse subspace tracking from corrupted observations")
def _(s):
    # a subspace (plane of points) that turns over time; outliers flash up and are rejected;
    # the sparse weights below change as it tracks
    with s.g(a_rot("-7 200 220;7 200 220;-7 200 220", "6s")):
        s.poly([(60, 250), (230, 300), (340, 200), (170, 150)], fill=BLUE, fop=0.14, stroke=BLUE, sw=3)
        random.seed(2)
        for _ in range(12):
            u, v = random.random(), random.random()
            s.circle(60 + u * 170 + v * 110, 250 + u * 50 - v * 100, 5, fill=BLUE)
    for k, (x, y) in enumerate(((110, 100), (310, 110), (270, 330), (80, 320))):
        b = f"{k * 1.1:.1f}s"
        with s.g(a_op("0;1;1;0;0", "4.4s", "0;0.08;0.3;0.4;1", begin=b), op=0):
            s.circle(x, y, 10, fill=RED)
            s.line(x - 5, y - 5, x + 5, y + 5, "#ffffff", 2.6)
            s.line(x + 5, y - 5, x - 5, y + 5, "#ffffff", 2.6)
    for i in range(8):
        h0, h1 = (34 if i in (1, 5) else 4), (34 if i in (2, 6) else 4)
        s.rect(118 + i * 22, 382 - h0, 14, h0, fill=PURPLE, r=3).anim(
            a_attr("height", f"{h0};{h1};{h0}", "6s"), a_attr("y", f"{382 - h0};{382 - h1};{382 - h0}", "6s"))
    s.text(60, 44, "t", size=24, fill=GRAY, italic=True, weight=700)
    s.arc(60, 70, 18, 200, 520, GRAY, 3).anim(a_spin(60, 70, "6s"))


# ======================================================= near-field / MIMO channels
@reg("Khang2026ATC", "Near-field channel estimation via deep unfolding (Hybrid LISTA) with a polar-domain codebook for extremely large arrays")
def _(s):
    # top: an extremely large array on the left; the polar-domain codebook samples angle rays
    # and distance rings (denser close to the array). A user sits on one grid point (the sparse
    # support) and its spherical wavefronts reach the array.
    # bottom: Hybrid LISTA, ISTA unrolled into layers (linear step + soft threshold),
    # turning a few pilot measurements y into a sparse code x and the channel h.
    ox, oy = 46, 122
    ula(s, ox, 34, 15, 12.6, GRAY, 4.2)
    rings = (300, 175, 112, 76)
    angs = [math.radians(a) for a in (-54, -38, -23, -8, 8, 23, 38, 54)]
    cid = s.clip_rect("nfgrid", 50, 20, 330, 202)
    with s.g(clip=cid):
        for r in rings:
            s.arc(ox, oy, r, -62, 62, GRAY2, 1.8, dash="3 5")
        for a in angs:
            s.line(ox, oy, ox + 340 * math.cos(a), oy + 340 * math.sin(a), GRAY2, 1.5, op=0.7)
        for r in rings:
            for a in angs:
                s.circle(ox + r * math.cos(a), oy + r * math.sin(a), 3.6, fill=INDIGO, op=0.55)
        ux, uy = ox + 175 * math.cos(angs[5]), oy + 175 * math.sin(angs[5])
        for k in range(3):
            s.circle(ux, uy, 10, stroke=BLUE, sw=3).anim(
                a_attr("r", "8;190", "3s", begin=f"{k}s"), a_op("0.9;0", "3s", begin=f"{k}s"))
    s.circle(ux, uy, 16, fill=ORANGE, fop=0.25).anim(a_attr("r", "12;19;12", "1.5s"))
    s.circle(ux, uy, 6, fill=ORANGE)
    s.text(352, 40, "θ, r", size=16, fill=INDIGO, weight=800, italic=True)
    # Hybrid LISTA
    s.text(200, 252, "Hybrid LISTA", size=16, fill=PURPLE, weight=800)
    for k in range(4):
        s.rect(34, 278 + k * 15, 14, 12, fill=TEAL, r=3)
    s.text(41, 352, "y", size=16, fill=TEAL, weight=800, italic=True)
    xs = (78, 154, 230)
    for k, x in enumerate(xs):
        s.rect(x, 270, 58, 70, fill=PURPLE, fop=0.14, stroke=PURPLE, sw=3, r=11)
        s.rect(x, 270, 58, 70, fill=PURPLE, r=11, op=0).anim(
            a_op("0;0;0.35;0;0", "3s", f"0;{0.08 + k * 0.22:.2f};{0.16 + k * 0.22:.2f};{0.3 + k * 0.22:.2f};1"))
        s.text(x + 29, 292, "W", size=15, fill=PURPLE, weight=800)
        s.path(f"M{x + 10},{330} L{x + 22},{318} H{x + 36} L{x + 48},{306}", stroke=PURPLE, sw=3)
        s.arrow((xs[k - 1] + 60) if k else 52, 305, x - 3, 305, GRAY, sw=2.5, head=8)
    s.arrow(290, 305, 304, 305, GRAY, sw=2.5, head=8)
    hs = (4, 4, 30, 4, 4, 18, 4)
    for k, h in enumerate(hs):
        h0 = 16
        s.rect(308 + k * 9, 336 - h0, 6, h0, fill=ORANGE, r=2).anim(
            a_attr("height", f"{h0};{h};{h};{h0}", "3s", "0;0.75;0.92;1"),
            a_attr("y", f"{336 - h0};{336 - h};{336 - h};{336 - h0}", "3s", "0;0.75;0.92;1"))
    s.text(336, 356, "x̂ → ĥ", size=15, fill=ORANGE, weight=800, italic=True)
    s.add(f'<circle r="6" fill="{PURPLE}" opacity="0">{a_path("M52,305 H304", "3s")}'
          f'{a_op("0;1;1;0", "3s", "0;0.05;0.85;1")}</circle>')
    s.text(200, 384, "polar codebook + unfolded ISTA", size=14, fill=GRAY, weight=700)


@reg("Khang2026JCSCE", "Ray-tracing channel models for near-field communication")
def _(s):
    # Tx and Rx arrays with a building: the line-of-sight ray and two bounced rays,
    # with energy running along each path
    s.rect(150, 40, 100, 70, fill=GRAY, fop=0.3, stroke=GRAY, sw=3, r=6)
    for i in range(3):
        s.rect(164 + i * 26, 56, 16, 16, fill=GRAY, fop=0.5, r=2)
    s.line(30, 350, 370, 350, GRAY, 4)
    ula(s, 50, 150, 6, 24, BLUE)
    ula(s, 350, 150, 6, 24, ORANGE)
    rays = (("M56,210 L344,210", GREEN, "0s"),
            ("M56,160 L200,110 L344,160", TEAL, "0.6s"),
            ("M56,260 L200,350 L344,260", INDIGO, "1.2s"))
    for d, c, b in rays:
        s.path(d, stroke=c, sw=3, dash="6 7", op=0.75)
        s.dot_along(d, "2.4s", 7, c, begin=b)
    s.circle(200, 110, 5, fill=TEAL)
    s.circle(200, 350, 5, fill=INDIGO)
    s.text(50, 120, "Tx", size=20, fill=BLUE, weight=800)
    s.text(350, 120, "Rx", size=20, fill=ORANGE, weight=800)


@reg("Lam2025CITA", "RACNN: residual attention CNN for near-field channel estimation")
def _(s):
    # a noisy channel image, an attention window that scans it, and the clean estimate;
    # the residual path skips round the network
    random.seed(7)
    noisy = [[min(1, max(0.06, math.exp(-((i - 3) ** 2 + (j - 2) ** 2) / 4) + random.uniform(-.25, .3)))
              for j in range(6)] for i in range(6)]
    clean = [[math.exp(-((i - 3) ** 2 + (j - 2) ** 2) / 4) + 0.06 for j in range(6)] for i in range(6)]
    s.matrix(24, 120, 6, 6, cell=19, vals=noisy, c=BLUE)
    for i, j in ((0, 4), (2, 5), (5, 0), (4, 4)):
        s.rect(24 + j * 19, 120 + i * 19, 16, 16, fill=BLUE, r=3).anim(a_op("0.1;0.8;0.1", f"{1 + i * 0.3:.1f}s"))
    s.rect(24, 120, 40, 40, stroke=ORANGE, sw=3.5, r=6).anim(
        a_move("0 0;34 0;68 0;68 34;68 68;34 68;0 68;0 34;0 0", "5s"))
    for i in range(3):
        x = 158 + i * 28
        s.rect(x, 140 - i * 6, 22, 90 + i * 12, fill=TEAL, fop=0.3 + i * 0.2, r=5)
    s.arrow(140, 175, 154, 175, GRAY, head=9)
    s.arrow(244, 175, 258, 175, GRAY, head=9)
    s.matrix(262, 120, 6, 6, cell=19, vals=clean, c=BLUE)
    s.path("M70,250 C70,330 310,330 310,250", stroke=GRAY, sw=3, dash="6 6").anim(a_flow("1s", 24))
    s.arrow(310, 256, 310, 248, GRAY, head=10)
    s.text(190, 350, "residual + attention", size=18, fill=GRAY, weight=600)
    s.text(70, 98, "noisy", size=17, fill=GRAY, weight=600)
    s.text(318, 98, "clean", size=17, fill=GRAY, weight=600)


@reg("Son2024HAUI", "ISDNN: a deep neural network for massive MIMO channel estimation")
def _(s):
    # a planar massive-MIMO array; pilots travel up from users; one network block is applied
    # again and again (the loop turns) to refine the channel estimate
    for r in range(6):
        for c in range(6):
            s.circle(46 + c * 18, 52 + r * 18, 5, fill=GRAY)
    s.rect(32, 38, 120, 120, stroke=GRAY, sw=2.5, r=12)
    users = ((330, 60), (350, 150), (300, 230))
    for k, (x, y) in enumerate(users):
        d = f"M{x - 12},{y} L156,{100 + (y - 150) * 0.2:.0f}"
        s.line(x - 12, y, 156, 100 + (y - 150) * 0.2, BLUE, 2, dash="3 8", op=0.6)
        s.dot_along(d, "2s", 6, GREEN, begin=f"{k * 0.6:.1f}s")
        s.person(x, y + 10, 0.9, BLUE)
    s.rect(110, 270, 110, 70, fill=PURPLE, fop=0.2, stroke=PURPLE, sw=3, r=16)
    s.text(165, 314, "DNN", size=22, fill=PURPLE, weight=800)
    with s.g(a_spin(165, 305, "3s")):
        s.arc(165, 305, 84, 200, 330, ORANGE, 3.5)
        s._head(165 + 84 * math.cos(math.radians(330)), 305 + 84 * math.sin(math.radians(330)),
                math.radians(330 + 90), ORANGE, 12, 1)
    s.text(320, 320, "Ĥ", size=40, fill=PURPLE, weight=800).anim(a_op("0.35;1;0.35", "3s"))


@reg("Son2023APSIPA", "Semi-blind mutually referenced equalizers for MIMO")
def _(s):
    # received symbols start scattered and rotated; the equalizers pull them into the
    # four clean QPSK points, helped by only a few pilots
    T = "5s"
    cx, cy = 210, 175
    s.line(cx - 140, cy, cx + 140, cy, GRAY2, 2.5)
    s.line(cx, cy - 140, cx, cy + 140, GRAY2, 2.5)
    for qx, qy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        s.circle(cx + 70 * qx, cy + 70 * qy, 16, stroke=GREEN, sw=2.5, dash="4 5")
    random.seed(11)
    for k in range(20):
        qx, qy = ((1, 1), (-1, 1), (1, -1), (-1, -1))[k % 4]
        tx, ty = cx + 70 * qx + random.uniform(-8, 8), cy + 70 * qy + random.uniform(-8, 8)
        a = math.radians(35)
        bx = cx + (tx - cx) * math.cos(a) - (ty - cy) * math.sin(a) + random.uniform(-30, 30)
        by = cy + (tx - cx) * math.sin(a) + (ty - cy) * math.cos(a) + random.uniform(-30, 30)
        s.circle(bx, by, 5.5, fill=BLUE).anim(
            a_attr("cx", f"{bx:.0f};{bx:.0f};{tx:.0f};{tx:.0f};{bx:.0f}", T, "0;0.15;0.55;0.9;1"),
            a_attr("cy", f"{by:.0f};{by:.0f};{ty:.0f};{ty:.0f};{by:.0f}", T, "0;0.15;0.55;0.9;1"))
    for k in range(6):
        s.rect(60 + k * 46, 350, 36, 22, fill=GREEN if k == 0 else GRAY2, r=5)
    s.text(78, 340, "pilot", size=15, fill=GREEN, weight=700)


@reg("Son2023SSP", "How array geometry affects semi-blind structured channel estimation")
def _(s):
    # a linear array next to a turning cylindrical array; the bound curves compare them
    ula(s, 70, 64, 8, 26, BLUE)
    s.text(70, 300, "ULA", size=22, fill=BLUE, weight=800)
    for layer in range(3):
        cy = 90 + layer * 64
        e = f"M172,{cy} A78,20 0 1 1 328,{cy} A78,20 0 1 1 172,{cy}"
        s.path(e, stroke=ORANGE, sw=2.5, op=0.45)
        for k in range(6):
            s.add(f'<circle r="6" fill="{ORANGE}">{a_path(e, "6s", begin=f"-{k}s")}</circle>')
    s.line(172, 90, 172, 218, ORANGE, 2, op=0.45)
    s.line(328, 90, 328, 218, ORANGE, 2, op=0.45)
    s.text(250, 300, "UCyA", size=22, fill=ORANGE, weight=800)
    s.chart(60, 372, 300, 50)
    s.path("M64,330 C140,345 220,360 356,364", stroke=BLUE, sw=3.5)
    s.path("M64,342 C140,358 220,366 356,369", stroke=ORANGE, sw=3.5)


@reg("Son2023Thesis", "System identification with new knowledge for massive MIMO")
def _(s):
    # identify the unknown system H from what goes in and what comes out,
    # with prior knowledge (the bulb) feeding the estimator
    cid = s.clip_rect("w", 30, 150, 120, 80)
    cid2 = s.clip_rect("w2", 250, 150, 120, 80)
    sine = "M-120,190 " + " ".join(f"q15,{-30 if i % 2 == 0 else 30} 30,0" for i in range(16))
    with s.g(clip=cid):
        s.path(sine, stroke=BLUE, sw=4).anim(a_move("30 0;90 0", "1.2s"))
    with s.g(clip=cid2):
        mixed = "M130,196 " + " ".join(f"q15,{(-18 if i % 2 == 0 else 34)} 30,0" for i in range(10))
        s.path(mixed, stroke=ORANGE, sw=4).anim(a_move("60 0;120 0", "1.2s"))
    s.rect(155, 145, 90, 90, fill=PURPLE, fop=0.18, stroke=PURPLE, sw=3.5, r=16)
    s.text(200, 206, "H", size=46, fill=PURPLE, weight=800, italic=True)
    s.circle(200, 64, 26, fill=YELLOW).anim(a_op("0.45;1;0.45", "2s"))
    s.rect(188, 90, 24, 14, fill=GRAY, r=3)
    s.arrow(200, 108, 200, 138, ORANGE, sw=3.5)
    for r in range(2):
        for c in range(8):
            s.circle(88 + c * 32, 300 + r * 30, 7, fill=GRAY)
    s.text(200, 380, "massive MIMO", size=19, fill=GRAY, weight=700)


# ============================================================================ SDR
@reg("Son2023REV", "Channel estimation between robots with SDR")
def _(s):
    # one robot drives back and forth; the measured channel |H(f)| changes with it
    s.robot(80, 270, 1.5, GRAY, BLUE)
    with s.g(a_move("0 0;-50 0;0 0", "5s")):
        s.robot(320, 270, 1.5, GRAY, ORANGE)
        s.waves(280, 196, ORANGE, 3, 14, 14, 145, 215)
    s.waves(118, 196, BLUE, 3, 14, 14, -35, 35)
    s.chart(110, 150, 180, 90)
    h1 = "M114,80 C150,82 170,90 190,140 C200,150 214,145 230,110 C250,95 270,90 286,82"
    h2 = "M114,110 C140,140 160,70 185,80 C205,88 215,140 235,138 C255,136 270,70 286,96"
    s.path(h1, stroke=PURPLE, sw=4).anim(a_attr("d", f"{h1};{h2};{h1}", "5s"))
    s.text(80, 74, "|H(f)|", size=18, fill=PURPLE, weight=700)
    s.arrow(110, 360, 290, 360, GRAY, both=True, sw=3)


@reg("Son2021REV", "Synchronising several SDRs for MUSIC direction-of-arrival estimation")
def _(s):
    # three SDR boards share one clock; their clock hands turn together; a plane wave arrives
    with s.g(a_move("0 0;40 40", "2s"), clip=s.clip_rect("pw", 24, 24, 352, 166)):
        for k in range(6):
            s.line(-80 + k * 50, 20, 40 + k * 50, -100 + 240, BLUE, 3, op=0.55)
    for i in range(3):
        x = 80 + i * 120
        s.rect(x - 40, 210, 80, 50, fill=GRAY, fop=0.18, stroke=GRAY, sw=3, r=9)
        s.antenna(x, 210, 1.1, GRAY)
        s.circle(x, 235, 16, fill="#ffffff", fop=0.6, stroke=ORANGE, sw=3)
        s.line(x, 235, x, 223, ORANGE, 3.5).anim(a_spin(x, 235, "2s"))
        s.line(x, 260, x, 300, ORANGE, 3)
    s.line(50, 300, 350, 300, ORANGE, 3.5)
    with s.g(clip=s.clip_rect("sq", 90, 320, 220, 50)):
        sq = "M-60,360 " + " ".join("h18 v-26 h18 v26" for _ in range(12))
        s.path(sq, stroke=ORANGE, sw=3.5).anim(a_move("90 0;126 0", "1s"))
    s.text(200, 392, "shared clock", size=17, fill=ORANGE, weight=700)


@reg("Son2020Thesis", "MUSIC direction-of-arrival estimation on SDR hardware")
def _(s):
    # a polar MUSIC spectrum over the array: the scan line sweeps and the peak marks the angle
    cx, cy = 200, 320
    for r in (60, 115, 170):
        s.arc(cx, cy, r, 180, 360, GRAY2, 2.2, op=0.7)
    for a in (210, 240, 270, 300, 330):
        s.line(cx, cy, cx + 170 * math.cos(math.radians(a)), cy + 170 * math.sin(math.radians(a)), GRAY2, 1.5, op=0.5)
    pk = math.radians(240)
    lobe = (f"M{cx},{cy} C{cx - 50},{cy - 30} {cx + 170 * math.cos(pk) - 26},{cy + 170 * math.sin(pk)} "
            f"{cx + 160 * math.cos(pk):.0f},{cy + 160 * math.sin(pk):.0f} "
            f"C{cx + 170 * math.cos(pk) + 34},{cy + 170 * math.sin(pk) + 8} {cx - 8},{cy - 50} {cx},{cy} Z")
    s.path(lobe, stroke=PURPLE, sw=3, fill=PURPLE, fop=0.22)
    s.line(cx, cy, cx + 168, cy, GREEN, 3.5).anim(a_rot(f"180 {cx} {cy};360 {cx} {cy};180 {cx} {cy}", "5s"))
    s.add(f'<polygon points="0,-12 4,-3 13,-3 6,3 9,12 0,6 -9,12 -6,3 -13,-3 -4,-3" fill="{ORANGE}" '
          f'transform="translate({cx + 160 * math.cos(pk) - 4:.0f} {cy + 160 * math.sin(pk) - 20:.0f})"/>')
    s.arc(cx, cy, 48, 240, 360, ORANGE, 3)
    s.text(cx + 40, cy - 22, "θ", size=24, fill=ORANGE, weight=800, italic=True)
    for i in range(5):
        s.antenna(120 + i * 40, 372, 0.8, GRAY)
    s.text(200, 60, "MUSIC", size=24, fill=GRAY, weight=800)


@reg("Son2025TTCT2C", "Two-way relay network coding over OFDM on SDR (BladeRF + GNU Radio)")
def _(s):
    ax, rx, bx, y = 70, 200, 330, 190
    for x, c, lab in ((ax, BLUE, "A"), (rx, PURPLE, "R"), (bx, ORANGE, "B")):
        s.rect(x - 36, y, 72, 52, fill=c, fop=0.16, stroke=c, sw=3, r=12)
        s.antenna(x, y, 1.2, c)
        s.text(x, y + 36, lab, size=24, fill=c, weight=800)
    # animated packets: phase 1 A,B -> R ; phase 2 R -> A,B  (6 s loop)
    T = "6s"

    def pkt(color, label, x0, x1, t0, t1):
        w = 34 if len(label) == 1 else 58
        s.add(f'<g opacity="0"><rect x="{-w / 2}" y="-13" width="{w}" height="26" rx="7" fill="{color}"/>'
              f'<text x="0" y="6" font-family="{FONT}" font-size="16" font-weight="800" fill="#fff" text-anchor="middle">{label}</text>'
              f'<animateTransform attributeName="transform" type="translate" dur="{T}" repeatCount="indefinite" '
              f'keyTimes="0;{t0};{t1};1" values="{x0} 140;{x0} 140;{x1} 140;{x1} 140"/>'
              f'<animate attributeName="opacity" dur="{T}" repeatCount="indefinite" '
              f'keyTimes="0;{t0};{t0 + 0.02:.2f};{t1};{t1 + 0.04:.2f};1" values="0;0;1;1;0;0"/></g>')

    pkt(BLUE, "a", ax, rx - 30, 0.05, 0.38)
    pkt(ORANGE, "b", bx, rx + 30, 0.05, 0.38)
    pkt(PURPLE, "a⊕b", rx, ax, 0.5, 0.86)
    pkt(PURPLE, "a⊕b", rx, bx, 0.5, 0.86)
    # spectrum: two OFDM bands at -250/+250 kHz, then one broadcast band
    s.chart(60, 350, 280, 0)
    s.add(f'<g><rect x="100" y="300" width="70" height="50" rx="4" fill="{BLUE}" fill-opacity="0.6"/>'
          f'<rect x="230" y="300" width="70" height="50" rx="4" fill="{ORANGE}" fill-opacity="0.6"/>'
          f'<animate attributeName="opacity" dur="{T}" repeatCount="indefinite" keyTimes="0;0.44;0.48;0.95;1" values="1;1;0;0;1"/></g>')
    s.add(f'<g opacity="0"><rect x="165" y="300" width="70" height="50" rx="4" fill="{PURPLE}" fill-opacity="0.6"/>'
          f'<animate attributeName="opacity" dur="{T}" repeatCount="indefinite" keyTimes="0;0.46;0.5;0.92;0.96;1" values="0;0;1;1;0;0"/></g>')
    s.text(200, 380, "OFDM", size=18, fill=GRAY, weight=700)
    s.text(200, 72, "SDR", size=26, fill=GRAY, weight=800)


@reg("Son2019REV", "Indoor localisation of a mobile robot from WiFi signal strength")
def _(s):
    # floor plan with WiFi access points pulsing; the robot drives the corridor
    s.rect(40, 40, 320, 320, stroke=GRAY, sw=4, r=6)
    for x1, y1, x2, y2 in ((40, 150, 150, 150), (250, 150, 360, 150), (40, 260, 150, 260), (250, 260, 360, 260),
                           (150, 40, 150, 120), (250, 300, 250, 360)):
        s.line(x1, y1, x2, y2, GRAY, 4)
    for k, (x, y, c) in enumerate(((300, 95, GREEN), (95, 310, BLUE), (95, 95, ORANGE))):
        s.circle(x, y, 10, stroke=c, sw=3).anim(a_attr("r", "8;60", "2.4s", begin=f"{k * 0.8:.1f}s"),
                                                a_op("0.9;0", "2.4s", begin=f"{k * 0.8:.1f}s"))
        s.circle(x, y, 6, fill=c)
    route = "M200,345 L200,205 L320,205 L200,205 L90,205 L200,205 Z"
    s.path("M200,345 L200,205 M90,205 L320,205", stroke=PURPLE, sw=3.5, dash="3 9", op=0.7)
    s.add(f'<g>{a_path(route, "8s")}<rect x="-16" y="-11" width="32" height="22" rx="6" fill="{PURPLE}"/>'
          f'<circle cx="-9" cy="13" r="5" fill="{GRAY}"/><circle cx="9" cy="13" r="5" fill="{GRAY}"/></g>')


# ====================================================================== blockchain
def node(s, x, y, c=BLUE, r=18):
    s.cube(x, y, r, c)


@reg("Khoa2026TCCN", "Privacy-preserving personalised federated learning for attack detection in blockchains")
def _(s):
    # each blockchain client keeps its own model head (its colour) and shares only the common base,
    # sent encrypted to the aggregator and back
    s.rect(140, 40, 120, 70, fill=GRAY, fop=0.15, stroke=GRAY, sw=3, r=14)
    for i in range(3):
        s.rect(156, 54 + i * 16, 88, 10, fill=GRAY, fop=0.6, r=4)
    cols = (BLUE, GREEN, PINK)
    for i, c in enumerate(cols):
        x = 70 + i * 130
        for j in range(3):
            s.rect(x - 34, 250 + j * 16, 68, 10, fill=GRAY, fop=0.6, r=4)
        s.rect(x - 34, 230, 68, 14, fill=c, r=5)
        node(s, x, 340, c, 20)
        up = f"M{x},{222} L{200 + (x - 200) * 0.3:.0f},118"
        dn = f"M{200 + (x - 200) * 0.3:.0f},118 L{x},{222}"
        s.line(x, 222, 200 + (x - 200) * 0.3, 118, GRAY2, 2, dash="4 7")
        for d, b in ((up, f"{i * 0.4:.1f}s"), (dn, f"{2 + i * 0.4:.1f}s")):
            s.add(f'<g opacity="0">{a_path(d, "4s", "0;0.45;1", begin=b, points="0;1;1")}'
                  f'{a_op("0;1;1;0;0", "4s", "0;0.05;0.4;0.46;1", begin=b)}'
                  f'<rect x="-11" y="-4" width="22" height="16" rx="4" fill="{ORANGE}"/>'
                  f'<path d="M-7,-4 v-5 a7,7 0 0 1 14,0 v5" fill="none" stroke="{ORANGE}" stroke-width="3"/></g>')


@reg("Khoa2025SMCA", "Driver drowsiness detection with spatial self-attention and federated learning")
def _(s):
    # a driver's eyes close; attention focuses on the eyes; cars train together through the cloud
    s.circle(140, 170, 80, fill=GRAY, fop=0.16, stroke=GRAY, sw=3)
    for ex in (110, 170):
        op_ = f"M{ex - 15},160 Q{ex},140 {ex + 15},160 Q{ex},176 {ex - 15},160"
        cl = f"M{ex - 15},160 Q{ex},168 {ex + 15},160 Q{ex},170 {ex - 15},160"
        s.path(op_, stroke=GRAY, sw=3.5, fill=GRAY, fop=0.35).anim(
            a_attr("d", f"{op_};{op_};{cl};{cl};{op_}", "4s", "0;0.3;0.4;0.85;1"))
        s.rect(ex - 24, 138, 48, 44, stroke=ORANGE, sw=3, r=8).anim(a_op("0.2;1;0.2", "2s"))
    s.path("M118,214 Q140,224 162,214", stroke=GRAY, sw=3.5)
    for k, (x, sz) in enumerate(((238, 26), (258, 20))):
        s.text(x, 100, "z", size=sz, fill=BLUE, weight=800).anim(
            a_move("0 10;0 -30", "3s", begin=f"{k * 0.8:.1f}s"), a_op("0;1;0", "3s", begin=f"{k * 0.8:.1f}s"))
    s.path("M280,90 a22,22 0 0 1 42,-6 a18,18 0 0 1 24,28 h-62 a16,16 0 0 1 -4,-22 Z", fill=GRAY, fop=0.3,
           stroke=GRAY, sw=3)
    for k, x in enumerate((250, 330)):
        c = BLUE if k == 0 else TEAL
        s.rect(x - 34, 300, 68, 28, fill=c, r=11)
        s.rect(x - 20, 286, 40, 18, fill=c, fop=0.6, r=6)
        s.circle(x - 19, 332, 8, fill=GRAY)
        s.circle(x + 19, 332, 8, fill=GRAY)
        d = f"M{x},{280} L{310},{126}"
        s.line(x, 280, 310, 126, GRAY2, 2.5, dash="4 7")
        s.dot_along(d, "2.4s", 6, ORANGE, begin=f"{k * 1.2:.1f}s")


@reg("Khoa2025TCCN", "Collaborative learning to detect attacks in transactions and smart contracts")
def _(s):
    # transactions stream past a scanner on the chain; a contract is read too; the bad block is caught
    cid = s.clip_rect("cv", 20, 50, 360, 90)
    with s.g(clip=cid):
        with s.g(a_move("0 0;-136 0", "4s")):
            for i in range(8):
                c = RED if i in (2, 6) else BLUE
                s.rect(30 + i * 68, 70, 50, 50, fill=c, fop=0.2, stroke=c, sw=3, r=9)
                s.line(40 + i * 68, 88, 70 + i * 68, 88, c, 3)
                s.line(40 + i * 68, 102, 62 + i * 68, 102, c, 3)
                s.line(82 + i * 68, 95, 96 + i * 68, 95, GRAY, 3)
    s.circle(200, 95, 40, stroke=GREEN, sw=4)
    s.line(229, 124, 254, 152, GREEN, 6)
    s.doc(90, 260, 72, 90, GRAY)
    s.text(90, 250, "{ }", size=22, fill=PURPLE, weight=800)
    s.arrow(132, 260, 186, 260, GRAY, sw=3)
    s.arrow(200, 160, 230, 214, GRAY, sw=3)
    s.nn(255, 262, w=80, h=80, layers=(3, 4, 2), c=GREEN, r=6)
    s.shield(340, 330, 1.0, RED, "bang")
    s.circle(340, 330, 30, stroke=RED, sw=3).anim(a_attr("r", "26;46", "2s"), a_op("0.8;0", "2s"))


@reg("Son2025ISCIT", "Vision-based learning for attack detection in smart contracts and transactions")
def _(s):
    # contract bytecode becomes an image, pixel by pixel; its patches feed a vision transformer
    hexes = ("60 80 60 40", "52 34 80 15", "61 00 0f 57", "5b 60 04 36")
    for i, h in enumerate(hexes):
        s.text(30, 70 + i * 26, h, size=17, fill=GRAY, weight=700, anchor="start")
    s.arrow(150, 100, 190, 100, GRAY, sw=3)
    random.seed(9)
    T = "5s"
    for i in range(6):
        for j in range(6):
            t0 = (i * 6 + j) / 36 * 0.5
            v = random.uniform(0.25, 0.95)
            s.rect(208 + j * 24, 36 + i * 24, 22, 22, fill=BLUE, r=3, op=0).anim(
                a_op(f"0;0;{v:.2f};{v:.2f};0", T, f"0;{t0:.3f};{t0 + 0.04:.3f};0.9;1"))
    for k in range(4):
        s.rect(50 + k * 50, 222, 38, 38, fill=PURPLE, fop=0.3 + 0.15 * k, r=7).anim(
            a_move("0 0;0 18;0 0", "2s", begin=f"{k * 0.25:.2f}s"))
    s.rect(60, 296, 190, 56, fill=PURPLE, fop=0.18, stroke=PURPLE, sw=3, r=14)
    s.text(155, 333, "ViT", size=26, fill=PURPLE, weight=800)
    s.shield(325, 318, 1.25, RED, "bang")
    s.arrow(256, 324, 292, 324, GRAY, sw=3)


@reg("Son2024ISCIT", "Semi-supervised anomaly detection in blockchain-based supply chains")
def _(s):
    # goods travel from factory to shop, each step written to the chain; one shipment is flagged;
    # only a few points carry labels (coloured), most are unlabeled (grey)
    s.chain(56, 70, 4, 48, 26, GREEN)
    s.rect(40, 170, 56, 56, fill=GRAY, fop=0.3, stroke=GRAY, sw=3, r=4)
    s.poly([(40, 170), (58, 150), (58, 170), (76, 150), (76, 170), (96, 150), (96, 170)], fill=GRAY, fop=0.5)
    s.house(340, 206, 1.2, GRAY)
    s.line(96, 236, 320, 236, GRAY2, 4, dash="10 10")
    with s.g(a_move("0 0;180 0;180 0;0 0", "6s", "0;0.45;0.5;1")):
        s.rect(100, 196, 46, 30, fill=BLUE, r=5)
        s.rect(146, 204, 20, 22, fill=BLUE, fop=0.6, r=4)
        s.circle(114, 230, 7, fill=GRAY)
        s.circle(156, 230, 7, fill=GRAY)
        s.rect(108, 200, 30, 22, fill=RED, r=4, op=0).anim(a_op("0;0;1;1;0", "6s", "0;0.3;0.35;0.6;0.65"))
    random.seed(5)
    for k in range(26):
        x, y = 70 + random.random() * 200, 280 + random.random() * 90
        lab = k < 4
        s.circle(x, y, 6, fill=(BLUE if lab else GRAY2))
    s.circle(320, 300, 10, fill=RED).anim(a_attr("r", "8;14;8", "1.4s"))
    s.circle(320, 300, 24, stroke=RED, sw=3, dash="4 5")
    s.text(320, 350, "!", size=36, fill=RED, weight=800)


@reg("Khoa2024SMCA", "Collaborative learning for cyberattack detection in blockchain networks")
def _(s):
    # a peer-to-peer blockchain network: normal traffic flows between nodes,
    # an attack packet tries to get in and is stopped by the shared detector
    pts = [(200 + 130 * math.cos(2 * math.pi * k / 5 - math.pi / 2), 205 + 130 * math.sin(2 * math.pi * k / 5 - math.pi / 2))
           for k in range(5)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2), (1, 3), (2, 4)]
    for a, b in edges:
        s.line(*pts[a], *pts[b], GRAY2, 2.5, op=0.7)
    for k, (a, b) in enumerate(edges[:5]):
        d = f"M{pts[a][0]:.0f},{pts[a][1]:.0f} L{pts[b][0]:.0f},{pts[b][1]:.0f}"
        s.dot_along(d, "2.5s", 6, GREEN, begin=f"{k * 0.5:.1f}s")
    for x, y in pts:
        node(s, x, y, BLUE, 20)
    with s.g(a_move("0 0;70 -40;70 -40", "3s", "0;0.6;1"), op=1):
        s.bug(300, 345, 0.8, RED)
    s.shield(320, 270, 1.0, GREEN, "check")
    s.nn(200, 210, w=70, h=56, layers=(2, 3, 2), c=PURPLE, r=5)


@reg("Khoa2024WCNC", "Real-time cyberattack detection with collaborative learning for blockchains")
def _(s):
    # live network traffic scrolls by; the attack spike is flagged as it passes; the stopwatch runs
    cid = s.clip_rect("tr", 30, 60, 340, 160)
    s.rect(30, 60, 340, 160, fill=GRAY, fop=0.08, stroke=GRAY2, sw=2.5, r=14)
    seg = "l20,-14 l20,10 l20,-6 l20,12 l20,-8 l20,4"
    with s.g(clip=cid):
        with s.g(a_move("0 0;-240 0", "4s")):
            s.path(f"M30,170 {seg} {seg} l20,-90 l20,96 {seg} {seg} l20,-90 l20,96 {seg}", stroke=BLUE, sw=3.5)
    s.line(260, 64, 260, 216, RED, 3, dash="5 6")
    s.circle(260, 80, 9, fill=RED).anim(a_op("0.2;1;0.2", "2s"))
    s.circle(110, 300, 46, stroke=ORANGE, sw=5)
    s.rect(100, 242, 20, 12, fill=ORANGE, r=3)
    s.line(110, 300, 110, 266, ORANGE, 5).anim(a_spin(110, 300, "2s"))
    for i, x in enumerate((220, 290, 360)):
        node(s, x - 10, 300, BLUE, 18)
        s.nn(x - 10, 360, w=40, h=26, layers=(2, 3, 2), c=GREEN, r=3.5)


@reg("Son2024ADVANCE", "RANDAO last-revealer attacks in Ethereum 2.0 and a secret-sharing fix")
def _(s):
    # validators reveal in turn; the last one may withhold ("?"), so shares from the others rebuild it
    T = "6s"
    for i in range(5):
        x = 56 + i * 72
        last = i == 4
        c = RED if last else BLUE
        s.person(x, 110, 1.1, c)
        s.rect(x - 20, 160, 40, 40, fill=c, fop=0.15, stroke=c, sw=3, r=8)
        if last:
            s.text(x, 189, "?", size=26, fill=RED, weight=800).anim(a_op("1;1;0;0;1", T, "0;0.6;0.65;0.95;1"))
            s.path(f"M{x - 9},180 l7,8 l12,-14", stroke=GREEN, sw=4, op=0).anim(a_op("0;0;1;1;0", T, "0;0.62;0.67;0.95;1"))
        else:
            t0 = 0.05 + i * 0.1
            with s.g(a_op("0;0;1;1;0", T, f"0;{t0:.2f};{t0 + 0.04:.2f};0.95;1"), op=0):
                for dx, dy in ((-8, -8), (8, 8), (0, 0), (8, -8)):
                    s.circle(x + dx, 180 + dy, 3.2, fill=BLUE)
        if i < 4:
            s.text(x + 36, 188, "⊕", size=20, fill=GRAY, weight=700)
    for i in range(4):
        x = 56 + i * 72
        d = f"M{x},215 Q{(344 + x) / 2},330 344,215"
        s.path(d, stroke=GREEN, sw=2.5, dash="4 7", op=0.6)
        s.add(f'<rect x="-8" y="-8" width="16" height="16" rx="4" fill="{GREEN}" opacity="0">'
              f'{a_path(d, T, "0;0.4;0.6;1", points="0;0;1;1")}{a_op("0;0;1;1;0;0", T, "0;0.4;0.42;0.58;0.6;1")}</rect>')
    s.text(200, 372, "secret shares", size=19, fill=GREEN, weight=700)


@reg("Son2024ICDV", "Workout-to-Earn: a blockchain fitness app with tokens and NFTs")
def _(s):
    # a runner on the phone earns tokens that pop up; an NFT and the chain hold the rewards
    s.phone(130, 210, 140, 260, GRAY)
    s.circle(140, 132, 13, fill=BLUE)
    s.path("M138,147 L128,196", stroke=BLUE, sw=8)
    a1 = "M131,170 L108,156 M131,170 L158,182"
    a2 = "M131,170 L156,156 M131,170 L106,184"
    l1 = "M128,196 L106,232 M128,196 L152,224"
    l2 = "M128,196 L150,232 M128,196 L104,222"
    s.path(a1, stroke=BLUE, sw=7).anim(a_attr("d", f"{a1};{a2};{a1}", "0.8s"))
    s.path(l1, stroke=BLUE, sw=7).anim(a_attr("d", f"{l1};{l2};{l1}", "0.8s"))
    s.path("M80,280 H180", stroke=ORANGE, sw=4, dash="6 10").anim(a_flow("0.8s", 16, reverse=True))
    for k in range(3):
        with s.g(a_move("0 30;0 -40", "2.4s", begin=f"{k * 0.8:.1f}s"),
                 a_op("0;1;1;0", "2.4s", "0;0.15;0.7;1", begin=f"{k * 0.8:.1f}s"), op=0):
            s.coin(250 + k * 34, 140, 17, YELLOW, "T")
    s.rect(262, 220, 84, 84, fill=PURPLE, fop=0.2, stroke=PURPLE, sw=3, r=14)
    s.text(304, 270, "NFT", size=20, fill=PURPLE, weight=800)
    s.chain(240, 356, 3, 28, 12, GREEN)


@reg("Son2021ATC", "A private Ethereum framework for the smart grid: smart meters, an IoT gateway that encrypts, and a tuned private network")
def _(s):
    # the paper's prototype: three smart meters send readings to an IoT gateway, which encrypts
    # them (AES) and pushes them through a smart contract to a private Ethereum network
    # (three full nodes and a boot node); the mining difficulty is tuned down so blocks come
    # faster (higher throughput, lower latency) and the chain below moves quickly
    for k, y in enumerate((62, 132, 202)):
        s.rect(30, y - 24, 58, 48, fill=TEAL, fop=0.14, stroke=TEAL, sw=3, r=8)
        s.rect(38, y - 16, 42, 16, fill=TEAL, fop=0.35, r=3)
        s.text(59, y - 4, "kWh", size=11, fill=TEAL, weight=800)
        s.text(59, y + 17, f"SM{k + 1}", size=12, fill=TEAL, weight=800)
        d = f"M90,{y} C120,{y} 120,132 146,132"
        s.path(d, stroke=GRAY2, sw=2.5)
        s.add(f'<rect x="-6" y="-6" width="12" height="12" rx="3" fill="{TEAL}" opacity="0">'
              f'{a_path(d, "2.4s", begin=f"{k * 0.8:.1f}s")}{a_op("0;1;1;0", "2.4s", "0;0.1;0.85;1", f"{k * 0.8:.1f}s")}</rect>')
    # IoT gateway with its antenna
    s.rect(146, 96, 62, 72, fill=GRAY, fop=0.12, stroke=GRAY, sw=3, r=10)
    s.line(196, 96, 196, 76, GRAY, 3)
    s.circle(196, 72, 4, fill=GRAY)
    s.text(177, 124, "IoT", size=14, fill=GRAY, weight=800)
    s.lock(177, 140, 0.8, ORANGE)
    s.text(177, 186, "AES-256", size=12, fill=ORANGE, weight=800)
    # encrypted transactions to the private network
    d = "M208,132 C240,132 246,132 270,132"
    s.path(d, stroke=GRAY2, sw=2.5)
    s.add(f'<g opacity="0">{a_path(d, "1.2s")}{a_op("0;1;1;0", "1.2s", "0;0.15;0.8;1")}'
          f'<rect x="-8" y="-7" width="16" height="14" rx="3" fill="{ORANGE}"/></g>')
    nodes = [(318, 58), (356, 156), (280, 196)]
    boot = (322, 132)
    for p in nodes:
        s.line(*boot, *p, INDIGO, 2.5, op=0.5)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        s.line(*nodes[a], *nodes[b], GRAY2, 2, dash="5 6", op=0.8)
    for k, (x, y) in enumerate(nodes):
        s.server(x, y, w=40, h=42, c=INDIGO)
        s.circle(x, y, 26, stroke=INDIGO, sw=2.5, op=0).anim(a_op("0;0.7;0", "2.4s", begin=f"{k * 0.8:.1f}s"))
    s.circle(*boot, 17, fill=INDIGO)
    s.text(boot[0], boot[1] + 6, "Ξ", size=18, fill="#ffffff", weight=800)
    s.text(334, 236, "private Ethereum", size=13, fill=INDIGO, weight=800)
    # difficulty dial: the needle swings down to the tuned setting
    cx, cy = 80, 340
    s.arc(cx, cy, 44, 180, 360, GRAY2, 7)
    s.arc(cx, cy, 44, 180, 230, GREEN, 7)
    s.add(f'<g><line x1="{cx}" y1="{cy}" x2="{cx + 36}" y2="{cy}" stroke="{GRAY}" stroke-width="4" '
          f'stroke-linecap="round">{a_rot(f"-30 {cx} {cy};-155 {cx} {cy};-155 {cx} {cy};-30 {cx} {cy}", "6s", "0;0.3;0.85;1")}'
          f'</line><circle cx="{cx}" cy="{cy}" r="6" fill="{GRAY}"/></g>')
    s.text(cx, cy + 26, "difficulty", size=13, fill=GRAY, weight=800)
    # blocks keep coming: the chain slides left
    cid = s.clip_rect("atcclip", 150, 290, 230, 70)
    with s.g(clip=cid):
        with s.g(a_move("0 0;-62 0", "1.4s")):
            for k in range(5):
                x = 160 + k * 62
                s.rect(x, 300, 44, 44, fill=INDIGO, fop=0.16, stroke=INDIGO, sw=3, r=9)
                s.line(x + 10, 316, x + 34, 316, INDIGO, 3)
                s.line(x + 10, 328, x + 28, 328, INDIGO, 3)
                s.line(x + 44, 322, x + 62, 322, GRAY, 3)
    s.text(265, 378, "faster blocks", size=13, fill=GRAY, weight=800)


# ======================================================================== IIoT risk
@reg("Tuan2023JEC", "Risk assessment for IT and OT systems in industrial IoT")
def _(s):
    # cloud, edge and device layers; gears turn on the plant floor;
    # the risk marker moves across the likelihood/impact matrix
    for i, (c, n) in enumerate(zip((BLUE, TEAL, GREEN), ("Cloud", "Edge", "Devices"))):
        y = 50 + i * 86
        s.rect(30, y, 160, 62, fill=c, fop=0.18, stroke=c, sw=3, r=14)
        s.text(110, y + 40, n, size=22, fill=c, weight=700)
        if i < 2:
            s.arrow(110, y + 64, 110, y + 82, GRAY, sw=3, head=9, both=True)
    cols = [[GREEN, YELLOW, ORANGE], [YELLOW, ORANGE, RED], [ORANGE, RED, RED]]
    for i in range(3):
        for j in range(3):
            s.rect(232 + j * 42, 166 - i * 42, 38, 38, fill=cols[i][j], fop=0.75, r=7)
    s.circle(251, 185, 10, fill="#ffffff", stroke=GRAY, sw=3.5).anim(
        a_move("0 0;42 -42;84 -84;84 -84;0 0", "6s", "0;0.3;0.6;0.85;1"))
    s.text(295, 228, "risk", size=19, fill=GRAY, weight=700)
    with s.g(a_spin(120, 330, "6s")):
        s.gear(120, 330, 22, GRAY)
    with s.g(a_spin(166, 306, "4s", reverse=True)):
        s.gear(166, 306, 14, GRAY)
    s.rect(240, 300, 120, 56, fill=GRAY, fop=0.15, stroke=GRAY, sw=3, r=10)
    s.text(300, 336, "IT / OT", size=20, fill=GRAY, weight=800)
