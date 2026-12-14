"""Draws the line-art icons of manimkit/icons.py (from the manim-master animation repo) as SVG.

manimkit/icons.py is copied unchanged from manim-master. It is written for Manim; this file
provides a tiny stand-in for the few Manim shapes it uses (lines, circles, arcs, polygons,
ellipses, arrows, Bezier curves, text) that records points instead of rendering, so the same
icons can be dropped into a preview tile:

    from iconkit import icon_svg, ICON_NAMES
    s.add(icon_svg("pedestrian", x=200, y=150, size=80, color=BLUE))

`size` is the icon's height in tile pixels (icons are about 1 unit tall). Fills that Manim
paints with the background colour are left transparent, so icons work on light and dark cards.
To add icons, add them to manimkit/icons.py exactly as for Manim (or copy the newer file).
"""
import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_BG = "__bg__"
PI, TAU, DEGREES = math.pi, 2 * math.pi, math.pi / 180
ORIGIN = np.zeros(3)
UP, DOWN, RIGHT, LEFT = np.array([0, 1, 0.]), np.array([0, -1, 0.]), np.array([1, 0, 0.]), np.array([-1, 0, 0.])
SEG = 40  # points per full circle


def _p3(p):
    a = np.zeros(3)
    a[:len(p)] = p
    return a


def _arc_pts(cx, cy, r, a0, ang, rx=None, ry=None):
    n = max(6, int(abs(ang) / TAU * SEG) + 2)
    rx, ry = rx or r, ry or r
    return [(cx + rx * math.cos(a0 + ang * t / (n - 1)), cy + ry * math.sin(a0 + ang * t / (n - 1))) for t in range(n)]


class ManimColor(str):
    pass


class Mix(str):
    """A colour between the paper colour and the ink: drawn as the ink at opacity `t`."""
    t = 1.0


def interpolate_color(a, b, t):
    m = Mix(str(b))
    m.t = float(t)
    return m


class Mob:
    """One shape: polylines in icon units, plus stroke/fill/text settings."""

    def __init__(self, color=None, stroke_width=2.2, stroke_opacity=1, fill_color=None, fill_opacity=0, **_):
        self.paths = []  # list of (points ndarray (n,2), closed)
        self.color = color
        self.sw = stroke_width
        self.sop = stroke_opacity
        self.fill = fill_color
        self.fop = fill_opacity
        self.dashes = 0
        self.text = None  # (string, em height)
        self.anchor = np.zeros(2)  # text position
        self.children = []

    # ---- tree helpers
    def _all(self):
        yield self
        for c in self.children:
            yield from c._all()

    def _points(self):
        pts = [p for m in self._all() for pl, _ in m.paths for p in pl]
        for m in self._all():
            if m.text:
                w, e = 0.27 * m.text[1] * len(m.text[0]), m.text[1] / 2
                pts += [m.anchor + (-w, -e), m.anchor + (w, e)]
        return np.array(pts) if pts else np.zeros((1, 2))

    def _apply(self, f):
        for m in self._all():
            m.paths = [(np.array([f(p) for p in pl]), c) for pl, c in m.paths]
            if m.text:
                m.anchor = f(m.anchor)
        return self

    # ---- Manim-like API
    def add_tip(self, tip_length=0.2, **_):
        pl = self.paths[-1][0]
        d = pl[-1] - pl[-2]
        self.children.append(_tip(pl[-1], math.atan2(d[1], d[0]), tip_length, color=self.color))
        return self

    def add(self, *ms):
        self.children.extend(ms)
        return self

    def copy(self):
        import copy
        return copy.deepcopy(self)

    def get_center(self):
        p = self._points()
        return _p3((p.min(0) + p.max(0)) / 2)

    def move_to(self, point, **_):
        d = np.array(point[:2], float) - self.get_center()[:2]
        return self._apply(lambda p: p + d)

    def shift(self, v):
        d = np.array(v[:2], float)
        return self._apply(lambda p: p + d)

    def scale(self, f, about_point=None, **_):
        c = np.array(about_point[:2], float) if about_point is not None else self.get_center()[:2]
        for m in self._all():
            if m.text:
                m.text = (m.text[0], m.text[1] * f)
        return self._apply(lambda p: c + (p - c) * f)

    def stretch(self, f, dim, about_point=None, **_):
        c = np.array(about_point[:2], float) if about_point is not None else self.get_center()[:2]
        k = np.ones(2)
        k[dim] = f
        return self._apply(lambda p: c + (p - c) * k)

    def rotate(self, ang, axis=None, about_point=None, **_):
        c = np.array(about_point[:2], float) if about_point is not None else self.get_center()[:2]
        co, si = math.cos(ang), math.sin(ang)
        return self._apply(lambda p: c + np.array([(p[0] - c[0]) * co - (p[1] - c[1]) * si,
                                                   (p[0] - c[0]) * si + (p[1] - c[1]) * co]))

    def set_fill(self, color=None, opacity=None, **_):
        for m in self._all():
            if color is not None:
                m.fill = color
            if opacity is not None:
                m.fop = opacity
        return self

    def set_stroke(self, color=None, width=None, opacity=None, **_):
        for m in self._all():
            if color is not None:
                m.color = color
            if width is not None:
                m.sw = width
            if opacity is not None:
                m.sop = opacity
        return self

    def set_color(self, color):
        for m in self._all():
            m.color = color
            if m.fill not in (None, _BG):
                m.fill = color
        return self

    def set_points_as_corners(self, pts):
        self.paths = [(np.array([np.asarray(p, float)[:2] for p in pts]), False)]
        return self

    def set_points_smoothly(self, pts):
        P = [np.asarray(p, float)[:2] for p in pts]
        out = []
        for i in range(len(P) - 1):  # Catmull-Rom through the points
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for t in np.linspace(0, 1, 5)[:-1]:
                out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        out.append(P[-1])
        self.paths = [(np.array(out), False)]
        return self


VMobject = Mob


class VGroup(Mob):
    def __init__(self, *ms, **kw):
        super().__init__(**kw)
        self.children = list(ms)


def Line(start=LEFT, end=RIGHT, **kw):
    m = Mob(**kw)
    m.paths = [(np.array([np.asarray(start, float)[:2], np.asarray(end, float)[:2]]), False)]
    return m


def Polygon(*pts, **kw):
    m = Mob(**kw)
    m.paths = [(np.array([np.asarray(p, float)[:2] for p in pts]), True)]
    return m


def Arc(radius=1.0, start_angle=0, angle=TAU / 4, arc_center=ORIGIN, **kw):
    m = Mob(**kw)
    m.paths = [(np.array(_arc_pts(arc_center[0], arc_center[1], radius, start_angle, angle)), False)]
    return m


def Circle(radius=1.0, **kw):
    m = Mob(**kw)
    m.paths = [(np.array(_arc_pts(0, 0, radius, 0, TAU)[:-1]), True)]
    return m


def Ellipse(width=2, height=1, **kw):
    m = Mob(**kw)
    m.paths = [(np.array(_arc_pts(0, 0, 1, 0, TAU, width / 2, height / 2)[:-1]), True)]
    return m


def Dot(point=ORIGIN, radius=0.08, color=None, **kw):
    m = Circle(radius, color=color, **kw)
    m.fill, m.fop = color, 1
    return m.move_to(point)


def Rectangle(width=4.0, height=2.0, **kw):
    return Polygon((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2), **kw)


def Square(side_length=2.0, **kw):
    return Rectangle(side_length, side_length, **kw)


def RoundedRectangle(corner_radius=0.5, width=4.0, height=2.0, **kw):
    r, w, h = corner_radius, width / 2, height / 2
    pts = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, PI / 2), (-w + r, -h + r, PI), (w - r, -h + r, 1.5 * PI)):
        pts += _arc_pts(cx, cy, r, a0, PI / 2)
    m = Mob(**kw)
    m.paths = [(np.array(pts), True)]
    return m


def CubicBezier(a, b, c, d, **kw):
    a, b, c, d = (np.asarray(p, float)[:2] for p in (a, b, c, d))
    t = np.linspace(0, 1, 16)[:, None]
    m = Mob(**kw)
    m.paths = [((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d, False)]
    return m


def _tip(end, ang, length, **kw):
    w = length * 0.8
    pts = [end, end - length * np.array([math.cos(ang), math.sin(ang)]) + w / 2 * np.array([-math.sin(ang), math.cos(ang)]),
           end - length * np.array([math.cos(ang), math.sin(ang)]) - w / 2 * np.array([-math.sin(ang), math.cos(ang)])]
    t = Polygon(*pts, **kw)
    t.fill, t.fop = kw.get("color"), 1
    return t


def Arrow(start=LEFT, end=RIGHT, buff=0.25, max_tip_length_to_length_ratio=0.25, tip_length=0.35, **kw):
    a, b = np.asarray(start, float)[:2], np.asarray(end, float)[:2]
    L = np.linalg.norm(b - a)
    u = (b - a) / L
    a, b = a + u * buff, b - u * buff
    tl = min(tip_length, max_tip_length_to_length_ratio * L)
    ang = math.atan2(u[1], u[0])
    return VGroup(Line(a, b - u * tl * 0.8, **kw), _tip(b, ang, tl, **kw))


def CurvedArrow(start, end, angle=PI / 2, tip_length=0.2, **kw):
    a, b = np.asarray(start, float)[:2], np.asarray(end, float)[:2]
    chord = np.linalg.norm(b - a)
    r = chord / (2 * math.sin(abs(angle) / 2))
    mid = (a + b) / 2
    n = np.array([-(b - a)[1], (b - a)[0]]) / chord
    h = r * math.cos(angle / 2)
    c = mid + n * h * (1 if angle > 0 else -1) * (1 if angle > 0 else 1)
    a0 = math.atan2(a[1] - c[1], a[0] - c[0])
    a1 = math.atan2(b[1] - c[1], b[0] - c[0])
    sweep = (a1 - a0) % TAU if angle > 0 else -((a0 - a1) % TAU)
    arc = Mob(**kw)
    arc.paths = [(np.array(_arc_pts(c[0], c[1], r, a0, sweep)), False)]
    tang = a1 + (PI / 2 if angle > 0 else -PI / 2)
    return VGroup(arc, _tip(b, tang, tip_length, **kw))


def DashedVMobject(m, num_dashes=15, **_):
    for x in m._all():
        x.dashes = num_dashes
    return m


_TEX = {r"\ell": "ℓ", r"\sum": "Σ", r"\prod": "Π", r"\arg\max": "arg max", r"\{": "{", r"\}": "}", r"\cdot": "·"}


def _textmob(s, em, color):
    m = Mob(color=color)
    m.text = (s, em)
    m.fill, m.fop = color, 1
    return m


def MathTex(tex, color=None, font_size=48, **_):
    for k, v in _TEX.items():
        tex = tex.replace(k, v)
    return _textmob(tex.replace("\\", ""), font_size / 48 * 0.62, color)


def Text(s, font_size=48, color=None, **_):
    return _textmob(s, font_size / 48 * 0.5, color)


def T(s, size=28, color=None, *_, **__):
    return Text(s, font_size=size, color=color)


# ---- load manimkit/icons.py against these stand-ins ---------------------------------------------
_names = {k: v for k, v in dict(globals()).items() if not k.startswith("__")}
_manim = types.ModuleType("manim")
_manim.__dict__.update(_names)
_theme = types.ModuleType("manimkit.theme")
_theme.__dict__.update(dict(INK="#14191e", BG=_BG, PANEL=_BG, CODE="#e9eef3", LINE="#9aa6b2", MUTED="#4f5964",
                            CYAN="#4f46e5", GOLD="#0d9488", BAD="#dc2626", GREEN="#d97706", PURPLE="#db2777",
                            T=T, NORMAL="normal", BOLD="bold", SANS="sans-serif"))
_pkg = types.ModuleType("manimkit")
_saved = {k: sys.modules.get(k) for k in ("manim", "manimkit", "manimkit.theme")}
sys.modules.update({"manim": _manim, "manimkit": _pkg, "manimkit.theme": _theme})
try:
    _ns = {"__name__": "manimkit.icons"}
    with open(os.path.join(HERE, "manimkit", "icons.py"), encoding="utf-8") as f:
        exec(compile(f.read(), "manimkit/icons.py", "exec"), _ns)
finally:
    for k, v in _saved.items():
        if v is None:
            sys.modules.pop(k, None)
        else:
            sys.modules[k] = v
ICONS = _ns["ICONS"]
ICON_NAMES = sorted(ICONS)

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def icon_svg(name, x, y, size, color, stroke=1.0, rotate=0, extra=""):
    """SVG for icon `name`, centred at (x, y), `size` px tall, every ink drawn in `color`.
    `stroke` scales the line width; `extra` is put inside the group (e.g. an animation)."""
    m = ICONS[name](color)
    if rotate:
        m.rotate(rotate * DEGREES)
    p = m._points()
    h = max(p[:, 1].max() - p[:, 1].min(), (p[:, 0].max() - p[:, 0].min()) * 0.8, 0.6)
    k = size / h
    c = (p.min(0) + p.max(0)) / 2

    def P(q):
        return x + (q[0] - c[0]) * k, y - (q[1] - c[1]) * k

    out = []
    for s in m._all():
        if s.text:
            tx, ty = P(s.anchor)
            fs = s.text[1] * k
            out.append(f'<text x="{tx:.1f}" y="{ty + fs * 0.35:.1f}" font-family="{FONT}" font-size="{fs:.1f}" '
                       f'font-style="italic" fill="{color}" text-anchor="middle">{s.text[0]}</text>')
            continue
        for pl, closed in s.paths:
            d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in (P(q) for q in pl)) + (" Z" if closed else "")
            fill = "none"
            if s.fill not in (None, _BG) and s.fop:
                fo = min(1, s.fop) * (0.8 * s.fill.t if isinstance(s.fill, Mix) else 1)
                fill = f'{color}" fill-opacity="{fo:.2f}'
            sw = max(1.6, s.sw * 0.024 * k * stroke)
            if s.fill not in (None, _BG) and s.fop >= 1 and s.dashes == 0 and len(pl) > 8 and s.sw <= 2.2:
                sw = 0  # dots
            a = f'<path d="{d}" fill="{fill}"'
            if sw:
                a += f' stroke="{color}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"'
                sop = s.sop * (0.4 if s.color == _theme.LINE else 1)
                if sop != 1:
                    a += f' stroke-opacity="{sop:.2f}"'
                if s.dashes:
                    L = sum(np.linalg.norm(np.diff(np.array([P(q) for q in pl]), axis=0), axis=1))
                    dl = L / (2 * s.dashes)
                    a += f' stroke-dasharray="{dl:.1f} {dl:.1f}"'
            out.append(a + "/>")
    return f'<g class="icon-{name}">{extra}{"".join(out)}</g>'
