# Small SVG drawing kit for 1:1 publication preview tiles (flat, iOS-like colours
# that read on both light and dark cards).
import math
from contextlib import contextmanager

BLUE, GREEN, ORANGE, RED, PURPLE, TEAL, PINK, YELLOW, INDIGO = (
    "#0A84FF", "#30B158", "#FF9500", "#FF453A", "#AF52DE", "#30B0C7", "#FF2D55", "#FFCC00", "#5E5CE6")
GRAY, GRAY2 = "#8E8E93", "#AEAEB2"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def tint(c, a):
    return f'{c}" fill-opacity="{a}'


# ---- SMIL animations (they play inside an <img>, need no script, and loop for ever) ----------
def _kt(kt):
    return f' keyTimes="{kt}"' if kt else ""


def a_attr(name, values, dur, kt=None, begin="0s", calc=None):
    c = f' calcMode="{calc}"' if calc else ""
    return (f'<animate attributeName="{name}" values="{values}" dur="{dur}" begin="{begin}" '
            f'repeatCount="indefinite"{_kt(kt)}{c}/>')


def a_op(values, dur, kt=None, begin="0s", calc=None):
    return a_attr("opacity", values, dur, kt, begin, calc)


def a_move(values, dur, kt=None, begin="0s", calc=None):
    """values: 'x y;x y;...' translations."""
    c = f' calcMode="{calc}"' if calc else ""
    return (f'<animateTransform attributeName="transform" type="translate" values="{values}" dur="{dur}" '
            f'begin="{begin}" repeatCount="indefinite"{_kt(kt)}{c}/>')


def a_rot(values, dur, kt=None, begin="0s", calc=None):
    """values: 'angle cx cy;...'."""
    c = f' calcMode="{calc}"' if calc else ""
    return (f'<animateTransform attributeName="transform" type="rotate" values="{values}" dur="{dur}" '
            f'begin="{begin}" repeatCount="indefinite"{_kt(kt)}{c}/>')


def a_spin(cx, cy, dur, reverse=False):
    return a_rot(f"0 {cx} {cy};{-360 if reverse else 360} {cx} {cy}", dur)


def a_path(d, dur, kt=None, begin="0s", points=None):
    """Moves the element along path d (draw the element around 0,0)."""
    k = f' keyPoints="{points}" keyTimes="{kt}" calcMode="linear"' if points else ""
    return f'<animateMotion path="{d}" dur="{dur}" begin="{begin}" repeatCount="indefinite"{k}/>'


def a_flow(dur, length=24, reverse=False):
    """Marching dashes along a dashed stroke."""
    return a_attr("stroke-dashoffset", f"{0 if reverse else length};{length if reverse else 0}", dur)


class SVG:
    def __init__(self, title):
        self.title = title
        self.parts = []
        self.defs = []

    def add(self, s):
        self.parts.append(s)
        return self

    def anim(self, *anims):
        """Puts the animations inside the element drawn last."""
        last = self.parts[-1]
        tag = last[1:last.index(" ")]
        if last.endswith(f"</{tag}>"):  # text and other elements with content
            i = last.rindex(f"</{tag}>")
            self.parts[-1] = last[:i] + "".join(anims) + last[i:]
        else:
            assert last.endswith("/>"), "anim() follows a single element"
            self.parts[-1] = last[:-2] + ">" + "".join(anims) + f"</{tag}>"
        return self

    @contextmanager
    def g(self, *anims, transform=None, op=None, clip=None):
        a = "<g"
        if transform:
            a += f' transform="{transform}"'
        if op is not None:
            a += f' opacity="{op}"'
        if clip:
            a += f' clip-path="url(#{clip})"'
        self.add(a + ">" + "".join(anims))
        yield self
        self.add("</g>")

    @contextmanager
    def scale_at(self, cx, cy, values, dur, kt=None, begin="0s"):
        """Scales what is drawn inside about (cx, cy); values like '1;1.15;1'."""
        self.add(f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="scale" '
                 f'values="{values}" dur="{dur}" begin="{begin}" repeatCount="indefinite"{_kt(kt)}/>'
                 f'<g transform="translate({-cx} {-cy})">')
        yield self
        self.add("</g></g></g>")

    def clip_rect(self, cid, x, y, w, h):
        self.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
        return cid

    def dot_along(self, d, dur, r=7, fill=BLUE, begin="0s", fade=True):
        """A dot that runs along path d, fading in and out at the ends."""
        f = a_op("0;1;1;0", dur, "0;0.1;0.85;1", begin) if fade else ""
        return self.add(f'<circle r="{r}" fill="{fill}" opacity="{0 if fade else 1}">{a_path(d, dur, begin=begin)}{f}</circle>')

    def icon(self, name, x, y, size, c=GRAY, stroke=1.0, rotate=0):
        """One of the 112 line-art icons of manimkit/icons.py (see iconkit.py), centred at (x, y)."""
        from iconkit import icon_svg
        return self.add(icon_svg(name, x, y, size, c, stroke, rotate))

    # ---- basic shapes -------------------------------------------------
    def rect(self, x, y, w, h, fill="none", stroke=None, sw=3, r=10, op=1, dash=None, fop=None):
        a = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"'
        if fop is not None:
            a += f' fill-opacity="{fop}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{sw}"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        if op != 1:
            a += f' opacity="{op}"'
        return self.add(a + "/>")

    def circle(self, x, y, r, fill="none", stroke=None, sw=3, op=1, fop=None, dash=None):
        a = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"'
        if fop is not None:
            a += f' fill-opacity="{fop}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{sw}"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        if op != 1:
            a += f' opacity="{op}"'
        return self.add(a + "/>")

    def line(self, x1, y1, x2, y2, stroke=GRAY, sw=3, dash=None, op=1, cap="round"):
        a = (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
             f'stroke-width="{sw}" stroke-linecap="{cap}"')
        if dash:
            a += f' stroke-dasharray="{dash}"'
        if op != 1:
            a += f' opacity="{op}"'
        return self.add(a + "/>")

    def path(self, d, stroke=GRAY, sw=3, fill="none", op=1, dash=None, fop=None, join="round"):
        a = f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="{join}"'
        if fop is not None:
            a += f' fill-opacity="{fop}"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        if op != 1:
            a += f' opacity="{op}"'
        return self.add(a + "/>")

    def poly(self, pts, fill="none", stroke=None, sw=3, op=1, fop=None, close=True):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")
        return self.path(d, stroke=stroke or "none", sw=sw, fill=fill, op=op, fop=fop)

    def text(self, x, y, s, size=20, fill=GRAY, weight=600, anchor="middle", italic=False, op=1):
        st = ' font-style="italic"' if italic else ""
        o = f' opacity="{op}"' if op != 1 else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
                        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{st}{o}>{s}</text>')

    def arrow(self, x1, y1, x2, y2, c=GRAY, sw=3.5, head=11, dash=None, op=1, both=False):
        ang = math.atan2(y2 - y1, x2 - x1)
        ex, ey = x2 - head * 0.6 * math.cos(ang), y2 - head * 0.6 * math.sin(ang)
        sx, sy = x1, y1
        if both:
            sx, sy = x1 + head * 0.6 * math.cos(ang), y1 + head * 0.6 * math.sin(ang)
        self.line(sx, sy, ex, ey, c, sw, dash, op)
        self._head(x2, y2, ang, c, head, op)
        if both:
            self._head(x1, y1, ang + math.pi, c, head, op)
        return self

    def _head(self, x, y, ang, c, h, op):
        p = [(x, y), (x - h * math.cos(ang - 0.45), y - h * math.sin(ang - 0.45)),
             (x - h * math.cos(ang + 0.45), y - h * math.sin(ang + 0.45))]
        self.poly(p, fill=c, op=op)

    def curve_arrow(self, x1, y1, cx, cy, x2, y2, c=GRAY, sw=3.5, head=11, dash=None, op=1):
        self.path(f"M{x1},{y1} Q{cx},{cy} {x2},{y2}", stroke=c, sw=sw, dash=dash, op=op)
        ang = math.atan2(y2 - cy, x2 - cx)
        self._head(x2, y2, ang, c, head, op)
        return self

    # ---- icons ----------------------------------------------------------
    def antenna(self, x, y, s=1.0, c=GRAY):
        # triangle on a mast, (x,y) = foot of mast
        h = 26 * s
        self.line(x, y, x, y - h, c, 3 * s)
        self.poly([(x - 9 * s, y - h - 13 * s), (x + 9 * s, y - h - 13 * s), (x, y - h)], fill="none", stroke=c, sw=3 * s)
        return self

    def waves(self, x, y, c=BLUE, n=3, r0=10, dr=9, a0=-50, a1=50, sw=3, op=1):
        for i in range(n):
            r = r0 + i * dr
            self.arc(x, y, r, a0, a1, c, sw, op=op * (1 - i * 0.22))
        return self

    def arc(self, x, y, r, a0, a1, c=GRAY, sw=3, dash=None, op=1):
        p0 = (x + r * math.cos(math.radians(a0)), y + r * math.sin(math.radians(a0)))
        p1 = (x + r * math.cos(math.radians(a1)), y + r * math.sin(math.radians(a1)))
        large = 1 if (a1 - a0) % 360 > 180 else 0
        return self.path(f"M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 {large} 1 {p1[0]:.1f},{p1[1]:.1f}", stroke=c, sw=sw,
                         dash=dash, op=op)

    def cube(self, x, y, s=30, c=BLUE):
        # isometric block, (x,y) = centre
        h = s * 0.5
        top = [(x, y - s), (x + s, y - h), (x, y), (x - s, y - h)]
        left = [(x - s, y - h), (x, y), (x, y + s), (x - s, y + h)]
        right = [(x + s, y - h), (x, y), (x, y + s), (x + s, y + h)]
        self.poly(top, fill=c, fop=0.95)
        self.poly(left, fill=c, fop=0.62)
        self.poly(right, fill=c, fop=0.38)
        return self

    def chain(self, x0, y, n=3, w=44, gap=18, c=BLUE, colors=None):
        for i in range(n):
            x = x0 + i * (w + gap)
            cc = colors[i] if colors else c
            self.rect(x, y - w / 2, w, w, fill=cc, fop=0.18, stroke=cc, sw=3, r=9)
            self.line(x + 10, y - 6, x + w - 10, y - 6, cc, 3)
            self.line(x + 10, y + 5, x + w - 16, y + 5, cc, 3)
            if i < n - 1:
                self.line(x + w + 2, y, x + w + gap - 2, y, GRAY, 3)
        return self

    def server(self, x, y, w=56, h=64, c=GRAY):
        for i in range(3):
            yy = y - h / 2 + i * h / 3
            self.rect(x - w / 2, yy + 2, w, h / 3 - 4, fill=c, fop=0.16, stroke=c, sw=3, r=6)
            self.circle(x + w / 2 - 11, yy + h / 6, 3.2, fill=GREEN if i == 0 else c)
            self.line(x - w / 2 + 9, yy + h / 6, x - 2, yy + h / 6, c, 3)
        return self

    def nn(self, x, y, w=120, h=110, layers=(3, 4, 4, 2), c=BLUE, r=7, lc=None, op=1, cols=None):
        lc = lc or c
        xs = [x - w / 2 + i * w / (len(layers) - 1) for i in range(len(layers))]
        pts = []
        for xi, n in zip(xs, layers):
            ys = [y - h / 2 + (j + 0.5) * h / n for j in range(n)]
            pts.append([(xi, yy) for yy in ys])
        for a, b in zip(pts, pts[1:]):
            for p in a:
                for q in b:
                    self.line(p[0], p[1], q[0], q[1], lc, 1.4, op=0.35 * op)
        for li, layer in enumerate(pts):
            cc = cols[li] if cols else c
            for p in layer:
                self.circle(p[0], p[1], r, fill=cc, op=op)
        return self

    def lock(self, x, y, s=1.0, c=ORANGE):
        self.path(f"M{x - 9 * s},{y - 4 * s} v{-7 * s} a{9 * s},{9 * s} 0 0 1 {18 * s},0 v{7 * s}", stroke=c, sw=3.2 * s)
        self.rect(x - 13 * s, y - 4 * s, 26 * s, 20 * s, fill=c, r=4 * s)
        self.circle(x, y + 5 * s, 2.6 * s, fill="#ffffff")
        return self

    def shield(self, x, y, s=1.0, c=GREEN, mark="check"):
        d = (f"M{x},{y - 24 * s} L{x + 20 * s},{y - 16 * s} V{y + 1 * s} "
             f"C{x + 20 * s},{y + 14 * s} {x + 9 * s},{y + 22 * s} {x},{y + 26 * s} "
             f"C{x - 9 * s},{y + 22 * s} {x - 20 * s},{y + 14 * s} {x - 20 * s},{y + 1 * s} V{y - 16 * s} Z")
        self.path(d, stroke=c, sw=3 * s, fill=c, fop=0.18)
        if mark == "check":
            self.path(f"M{x - 8 * s},{y + 1 * s} L{x - 2 * s},{y + 8 * s} L{x + 10 * s},{y - 7 * s}", stroke=c, sw=4 * s)
        elif mark == "bang":
            self.line(x, y - 10 * s, x, y + 4 * s, c, 4 * s)
            self.circle(x, y + 12 * s, 2.6 * s, fill=c)
        return self

    def bug(self, x, y, s=1.0, c=RED):
        self.circle(x, y, 11 * s, fill=c)
        self.circle(x, y - 13 * s, 6 * s, fill=c)
        for dy in (-5, 2, 9):
            self.line(x - 11 * s, y + dy * s, x - 19 * s, y + (dy - 4) * s, c, 2.6 * s)
            self.line(x + 11 * s, y + dy * s, x + 19 * s, y + (dy - 4) * s, c, 2.6 * s)
        return self

    def person(self, x, y, s=1.0, c=GRAY):
        self.circle(x, y - 14 * s, 8 * s, fill=c)
        self.path(f"M{x - 14 * s},{y + 14 * s} a{14 * s},{14 * s} 0 0 1 {28 * s},0 Z", fill=c, stroke=c, sw=1)
        return self

    def camera(self, x, y, ang=0, s=1.0, c=GRAY):
        g = f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
        self.add(g)
        self.rect(-18, -11, 26, 22, fill=c, r=5)
        self.poly([(8, -6), (20, -12), (20, 12), (8, 6)], fill=c)
        self.add("</g>")
        return self

    def doc(self, x, y, w=46, h=58, c=GRAY, lines=4):
        f = 13
        self.path(f"M{x - w / 2},{y - h / 2} H{x + w / 2 - f} L{x + w / 2},{y - h / 2 + f} V{y + h / 2} H{x - w / 2} Z",
                  stroke=c, sw=3, fill=c, fop=0.14)
        for i in range(lines):
            yy = y - h / 2 + 20 + i * 9
            self.line(x - w / 2 + 9, yy, x + w / 2 - 9 - (10 if i == lines - 1 else 0), yy, c, 2.6)
        return self

    def chart(self, x, y, w, h, c=GRAY):
        self.line(x, y, x, y - h, c, 2.6)
        self.line(x, y, x + w, y, c, 2.6)
        return self

    def matrix(self, x, y, n, m, cell=18, vals=None, c=BLUE, stroke=GRAY, hl=None):
        for i in range(n):
            for j in range(m):
                v = vals[i][j] if vals else 0.2
                fill = hl if (hl and v >= 1) else c
                self.rect(x + j * cell, y + i * cell, cell - 3, cell - 3, fill=fill, fop=max(0.08, v), r=3)
        return self

    def robot(self, x, y, s=1.0, c=GRAY, ant=BLUE):
        self.rect(x - 26 * s, y - 14 * s, 52 * s, 26 * s, fill=c, fop=0.22, stroke=c, sw=3 * s, r=8 * s)
        self.circle(x - 15 * s, y + 15 * s, 7 * s, fill=c)
        self.circle(x + 15 * s, y + 15 * s, 7 * s, fill=c)
        self.antenna(x + 12 * s, y - 14 * s, 0.75 * s, ant)
        self.rect(x - 18 * s, y - 7 * s, 18 * s, 11 * s, fill=ant, r=3 * s)
        return self

    def house(self, x, y, s=1.0, c=GRAY):
        self.poly([(x - 22 * s, y - 2 * s), (x, y - 22 * s), (x + 22 * s, y - 2 * s)], fill=c)
        self.rect(x - 16 * s, y - 4 * s, 32 * s, 24 * s, fill=c, fop=0.35, r=2)
        self.rect(x - 5 * s, y + 6 * s, 10 * s, 14 * s, fill=c, r=1)
        return self

    def phone(self, x, y, w=70, h=130, c=GRAY):
        self.rect(x - w / 2, y - h / 2, w, h, fill=c, fop=0.12, stroke=c, sw=3.5, r=14)
        self.rect(x - 10, y - h / 2 + 7, 20, 5, fill=c, r=2.5)
        return self

    def coin(self, x, y, r=13, c=YELLOW, label="T"):
        self.circle(x, y, r, fill=c)
        self.circle(x, y, r - 4, fill="none", stroke="#ffffff", sw=2, op=0.7)
        self.text(x, y + r * 0.38, label, size=r * 1.05, fill="#ffffff", weight=800)
        return self

    def gear(self, x, y, r=14, c=GRAY):
        for k in range(8):
            a = k * math.pi / 4
            self.line(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a), x + r * 1.25 * math.cos(a),
                      y + r * 1.25 * math.sin(a), c, 5.5, cap="butt")
        self.circle(x, y, r, fill=c)
        self.circle(x, y, r * 0.4, fill="#ffffff")
        return self

    # ---- output ---------------------------------------------------------
    def render(self, tile=True):
        bg = ('<rect x="6" y="6" width="388" height="388" rx="36" fill="#8E8E93" fill-opacity="0.10"/>'
              if tile else "")
        d = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" '
                f'role="img" aria-label="{self.title}"><title>{self.title}</title>{d}{bg}' + "".join(self.parts) + "</svg>\n")
