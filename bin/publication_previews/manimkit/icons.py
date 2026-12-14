"""110 line-art icons for tracking / sensor-fusion explainers (Manim CE).

Every icon is a function  f(c=INK) -> VGroup, roughly 1 unit tall, centred at ORIGIN,
drawn with strokes only (fill = BG where needed) so it sits on the dark theme.
Use:  from icons import ICONS;  car = ICONS["car"](CYAN).scale(0.6)
"""
from manim import *
import numpy as np
from manimkit.theme import *

W = 2.2  # default stroke width


def _l(a, b, c, w=W):
    """Line from point a to point b (2-D tuples)."""
    return Line(np.array([*a, 0]), np.array([*b, 0]), color=c, stroke_width=w)
def _c(r, c, at=(0, 0), w=W, fill=None):
    """Circle of radius r at `at`, optionally filled."""
    return Circle(r, color=c, stroke_width=w).set_fill(fill or BG, 1 if fill else 0).move_to([*at, 0])
def _r(wd, ht, c, at=(0, 0), rad=0.06, w=W, fill=None):
    """Rounded rectangle of size wd x ht at `at`, optionally filled."""
    return RoundedRectangle(corner_radius=rad, width=wd, height=ht, color=c, stroke_width=w).set_fill(fill or BG, 1 if fill else 0).move_to([*at, 0])
def _p(pts, c, w=W, close=True, fill=None):
    """Polygon (close=True) or open polyline through pts, optionally filled."""
    m = Polygon(*[np.array([*p, 0]) for p in pts], color=c, stroke_width=w) if close else VMobject(color=c, stroke_width=w).set_points_as_corners([np.array([*p, 0]) for p in pts])
    return m.set_fill(fill or BG, 1 if fill else 0)
def _a(r, a0, ang, c, at=(0, 0), w=W):
    """Arc of radius r from angle a0 spanning ang, centred at `at`."""
    return Arc(radius=r, start_angle=a0, angle=ang, color=c, stroke_width=w).shift([*at, 0]) if False else Arc(radius=r, start_angle=a0, angle=ang, color=c, stroke_width=w, arc_center=np.array([*at, 0]))
def _d(at, c, r=0.05):
    """Dot at `at` with radius r."""
    return Dot([*at, 0], radius=r, color=c)
def _dash(m, n=14):
    """Dashed version of mobject m with n dashes."""
    return DashedVMobject(m, num_dashes=n)


ICONS = {}
def icon(cat):
    """Decorator factory: register an icon function in ICONS under its name and tag it with its category."""
    def deco(f):
        """Register f in ICONS and store the category on it."""
        ICONS[f.__name__] = f; f.cat = cat; return f
    return deco


# ============================================================ sensors (20)
@icon("sensor")
def camera(c=INK):
    """Line-art icon "camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.7, 0.46, c, (-0.08, 0)), _p([(0.27, 0.1), (0.5, 0.2), (0.5, -0.2), (0.27, -0.1)], c), _d((-0.25, 0.1), c))
@icon("sensor")
def ptz_camera(c=INK):
    """Line-art icon "ptz camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((0, 0.5), (0, 0.25), c), _r(0.8, 0.12, c, (0, 0.52)), _c(0.26, c, (0, 0)), _c(0.1, c, (0.06, -0.04)))
@icon("sensor")
def dome_camera(c=INK):
    """Line-art icon "dome camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.5, 0.2), (0.5, 0.2), c), _a(0.4, PI, PI, c, (0, 0.2)), _c(0.1, c, (0.1, -0.05)))
@icon("sensor")
def stereo_camera(c=INK):
    """Line-art icon "stereo camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(1.0, 0.4, c), _c(0.12, c, (-0.28, 0)), _c(0.12, c, (0.28, 0)))
@icon("sensor")
def thermal_camera(c=INK):
    """Line-art icon "thermal camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    g = camera(c)
    return VGroup(g, *[_a(0.1 + 0.08 * k, -PI / 3, 2 * PI / 3, c, (0.55, 0), 1.5) for k in range(2)])
@icon("sensor")
def event_camera(c=INK):
    """Line-art icon "event camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.7, 0.46, c, (-0.08, 0)), _p([(0.27, 0.1), (0.5, 0.2), (0.5, -0.2), (0.27, -0.1)], c),
                  _p([(-0.3, -0.12), (-0.14, 0.14), (-0.1, -0.04), (0.06, 0.14)], c, 1.8, close=False))
@icon("sensor")
def radar(c=INK):
    """Line-art icon "radar" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_a(0.42, -PI / 4 + PI / 2, PI, c, (0, 0.05)), _l((0, 0.05), (0.2, 0.25), c), _l((0, -0.1), (0, -0.45), c), _l((-0.25, -0.45), (0.25, -0.45), c))
@icon("sensor")
def phased_array(c=INK):
    """Line-art icon "phased array" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup(_r(0.8, 0.8, c))
    for i in range(3):
        for j in range(3):
            g.add(_d((-0.24 + 0.24 * i, -0.24 + 0.24 * j), c, 0.05))
    return g
@icon("sensor")
def lidar(c=INK):
    """Line-art icon "lidar" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.5, 0.26, c, (0, -0.2)), _a(0.2, 0, PI, c, (0, -0.07)),
                  *[_l((0, 0.05), (0.5 * np.cos(a), 0.05 + 0.5 * np.sin(a)), c, 1.2) for a in np.linspace(0.2, PI - 0.2, 6)])
@icon("sensor")
def sonar(c=INK):
    """Line-art icon "sonar" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.12, c, (-0.35, 0)), *[_a(0.25 + 0.17 * k, -PI / 4, PI / 2, c, (-0.35, 0)) for k in range(3)])
@icon("sensor")
def gps(c=INK):
    """Line-art icon "gps" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.36, 0.36, c), _p([(-0.18, 0.08), (-0.5, 0.2), (-0.5, -0.2), (-0.18, -0.08)], c), _p([(0.18, 0.08), (0.5, 0.2), (0.5, -0.2), (0.18, -0.08)], c), _l((0, 0.18), (0, 0.4), c))
@icon("sensor")
def imu(c=INK):
    """Line-art icon "imu" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.7, 0.7, c), _l((0, 0), (0.28, 0), c), _l((0, 0), (0, 0.28), c), _l((0, 0), (-0.2, -0.2), c), _d((0, 0), c))
@icon("sensor")
def antenna(c=INK):
    """Line-art icon "antenna" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((0, 0.35), (-0.25, -0.45), c), _l((0, 0.35), (0.25, -0.45), c), _l((-0.13, -0.05), (0.13, -0.05), c), _d((0, 0.4), c, 0.07),
                  _a(0.2, PI / 4, PI / 2, c, (0, 0.4), 1.5), _a(0.2, -PI / 4 + PI, PI / 2, c, (0, 0.4), 1.5).rotate(0))
@icon("sensor")
def microphone_array(c=INK):
    """Line-art icon "microphone array" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.45, c), *[_c(0.07, c, (0.3 * np.cos(a), 0.3 * np.sin(a))) for a in np.linspace(0, 2 * PI, 7)[:-1]], _c(0.07, c))
@icon("sensor")
def rfid_reader(c=INK):
    """Line-art icon "rfid reader" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.4, 0.6, c, (-0.2, 0)), *[_a(0.12 + 0.12 * k, -PI / 3, 2 * PI / 3, c, (0.02, 0)) for k in range(3)])
@icon("sensor")
def satellite(c=INK):
    """Line-art icon "satellite" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.26, 0.26, c).rotate(PI / 4), _r(0.35, 0.18, c, (-0.42, 0.0)).rotate(PI / 4, about_point=ORIGIN),
                  _r(0.35, 0.18, c, (0.42, 0.0)).rotate(PI / 4, about_point=ORIGIN), _a(0.15, -PI / 2, PI, c, (0.12, -0.12)).rotate(-PI / 4))
@icon("sensor")
def infrared_beam(c=INK):
    """Line-art icon "infrared beam" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.2, 0.5, c, (-0.45, 0)), _r(0.2, 0.5, c, (0.45, 0)), _dash(_l((-0.35, 0), (0.35, 0), c), 8))
@icon("sensor")
def ultrasonic(c=INK):
    """Line-art icon "ultrasonic" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.8, 0.34, c), _c(0.12, c, (-0.2, 0)), _c(0.12, c, (0.2, 0)))
@icon("sensor")
def depth_camera(c=INK):
    """Line-art icon "depth camera" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(1.0, 0.32, c), _c(0.08, c, (-0.3, 0)), _c(0.08, c, (0.3, 0)), _r(0.14, 0.14, c, (0, 0), 0.02))
@icon("sensor")
def smart_phone(c=INK):
    """Line-art icon "smart phone" of the sensor category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.48, 0.9, c, rad=0.08), _l((-0.08, -0.36), (0.08, -0.36), c), _d((0, 0.36), c, 0.03))


# ============================================================ objects / targets (25)
@icon("object")
def pedestrian(c=INK):
    """Line-art icon "pedestrian" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.1, c, (0, 0.38)), _l((0, 0.26), (0, -0.08), c), _l((0, 0.18), (-0.18, 0.02), c), _l((0, 0.18), (0.18, 0.02), c),
                  _l((0, -0.08), (-0.14, -0.45), c), _l((0, -0.08), (0.14, -0.45), c))
@icon("object")
def walking(c=INK):
    """Line-art icon "walking" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.1, c, (0.04, 0.38)), _l((0.02, 0.26), (-0.02, -0.08), c), _l((0.01, 0.18), (0.2, 0.0), c), _l((0.01, 0.18), (-0.16, 0.06), c),
                  _l((-0.02, -0.08), (0.18, -0.45), c), _l((-0.02, -0.08), (-0.22, -0.4), c))
@icon("object")
def running(c=INK):
    """Line-art icon "running" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.1, c, (0.12, 0.36)), _l((0.08, 0.24), (-0.05, -0.05), c), _l((0.06, 0.16), (0.28, 0.12), c), _l((0.06, 0.16), (-0.18, 0.2), c),
                  _l((-0.05, -0.05), (0.2, -0.25), c), _l((0.2, -0.25), (0.15, -0.45), c), _l((-0.05, -0.05), (-0.32, -0.3), c))
@icon("object")
def person_fallen(c=INK):
    """Line-art icon "person fallen" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.1, c, (-0.38, -0.3)), _l((-0.26, -0.32), (0.1, -0.32), c), _l((0.1, -0.32), (0.45, -0.22), c), _l((0.1, -0.32), (0.45, -0.42), c),
                  _l((-0.15, -0.32), (-0.05, -0.1), c), _l((-0.5, -0.45), (0.5, -0.45), c, 1.2))
@icon("object")
def person_jumping(c=INK):
    """Line-art icon "person jumping" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.1, c, (0, 0.4)), _l((0, 0.28), (0, -0.02), c), _l((0, 0.2), (-0.22, 0.38), c), _l((0, 0.2), (0.22, 0.38), c),
                  _l((0, -0.02), (-0.18, -0.25), c), _l((0, -0.02), (0.18, -0.25), c), _l((-0.3, -0.45), (0.3, -0.45), c, 1.2))
@icon("object")
def crowd(c=INK):
    """Line-art icon "crowd" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup()
    for x, s in [(-0.3, 0.8), (0.3, 0.8), (0, 1.0)]:
        g.add(pedestrian(c).scale(s).move_to([x, -0.05 * (1 - s), 0]))
    return g
@icon("object")
def cyclist(c=INK):
    """Line-art icon "cyclist" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.2, c, (-0.28, -0.25)), _c(0.2, c, (0.3, -0.25)), _l((-0.28, -0.25), (0, -0.05), c), _l((0, -0.05), (0.3, -0.25), c),
                  _l((0, -0.05), (0.02, 0.2), c), _c(0.08, c, (0.08, 0.36)), _l((0.02, 0.2), (0.22, 0.05), c))
@icon("object")
def car(c=INK):
    """Line-art icon "car" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.5, -0.1), (-0.5, 0.08), (-0.25, 0.1), (-0.12, 0.3), (0.2, 0.3), (0.32, 0.1), (0.5, 0.06), (0.5, -0.1)], c),
                  _c(0.1, c, (-0.28, -0.12), fill=BG), _c(0.1, c, (0.28, -0.12), fill=BG))
@icon("object")
def car_top(c=INK):
    """Line-art icon "car top" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.42, 0.9, c, rad=0.12), _r(0.3, 0.2, c, (0, 0.18), 0.04), _r(0.3, 0.14, c, (0, -0.24), 0.04))
@icon("object")
def truck(c=INK):
    """Line-art icon "truck" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.62, 0.42, c, (-0.16, 0.1), 0.03), _p([(0.15, -0.11), (0.15, 0.2), (0.35, 0.2), (0.5, 0.02), (0.5, -0.11)], c),
                  _c(0.09, c, (-0.3, -0.14), fill=BG), _c(0.09, c, (0.3, -0.14), fill=BG))
@icon("object")
def bus(c=INK):
    """Line-art icon "bus" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(1.0, 0.5, c, (0, 0.05), 0.08), *[_r(0.16, 0.14, c, (-0.33 + 0.22 * k, 0.12), 0.02, 1.5) for k in range(4)],
                  _c(0.08, c, (-0.28, -0.2), fill=BG), _c(0.08, c, (0.28, -0.2), fill=BG))
@icon("object")
def motorbike(c=INK):
    """Line-art icon "motorbike" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.17, c, (-0.33, -0.2)), _c(0.17, c, (0.33, -0.2)), _p([(-0.33, -0.2), (-0.08, 0.02), (0.18, 0.02), (0.33, -0.2)], c, close=False),
                  _l((0.18, 0.02), (0.24, 0.2), c), _l((-0.15, 0.06), (0.05, 0.06), c, 3))
@icon("object")
def train(c=INK):
    """Line-art icon "train" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.62, 0.8, c, (0, 0.08), 0.14), _r(0.44, 0.22, c, (0, 0.22), 0.04), _d((-0.16, -0.12), c), _d((0.16, -0.12), c),
                  _l((-0.2, -0.32), (-0.34, -0.48), c), _l((0.2, -0.32), (0.34, -0.48), c))
@icon("object")
def forklift(c=INK):
    """Line-art icon "forklift" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.5, 0.36, c, (-0.1, -0.08), 0.03), _p([(-0.3, 0.1), (-0.25, 0.4), (0.05, 0.4), (0.1, 0.1)], c, close=False),
                  _l((0.3, -0.26), (0.3, 0.45), c), _l((0.3, -0.26), (0.52, -0.26), c), _c(0.08, c, (-0.25, -0.28), fill=BG), _c(0.08, c, (0.05, -0.28), fill=BG))
@icon("object")
def robot(c=INK):
    """Line-art icon "robot" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.5, 0.36, c, (0, 0.18)), _d((-0.12, 0.2), c), _d((0.12, 0.2), c), _l((0, 0.36), (0, 0.48), c), _r(0.6, 0.34, c, (0, -0.2)),
                  _c(0.07, c, (-0.2, -0.42), fill=BG), _c(0.07, c, (0.2, -0.42), fill=BG))
@icon("object")
def quadcopter(c=INK):
    """Line-art icon "quadcopter" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup(_r(0.22, 0.22, c, rad=0.04))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.add(_l((0.08 * sx, 0.08 * sy), (0.3 * sx, 0.3 * sy), c), Ellipse(0.32, 0.1, color=c, stroke_width=1.8).move_to([0.32 * sx, 0.34 * sy, 0]))
    return g
@icon("object")
def fixed_wing(c=INK):
    """Line-art icon "fixed wing" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(0.5, 0), (-0.35, 0.06), (-0.5, 0.2), (-0.45, 0), (-0.5, -0.2), (-0.35, -0.06)], c),
                  _p([(0.1, 0.03), (-0.1, 0.45), (-0.2, 0.45), (-0.1, 0.03)], c), _p([(0.1, -0.03), (-0.1, -0.45), (-0.2, -0.45), (-0.1, -0.03)], c))
@icon("object")
def helicopter(c=INK):
    """Line-art icon "helicopter" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Ellipse(0.5, 0.3, color=c, stroke_width=W).move_to([0.05, 0, 0]), _l((-0.2, 0.02), (-0.55, 0.08), c), _l((-0.55, 0.0), (-0.55, 0.18), c),
                  _l((-0.35, 0.28), (0.45, 0.28), c), _l((0.05, 0.15), (0.05, 0.28), c), _l((-0.15, -0.28), (0.3, -0.28), c))
@icon("object")
def ship(c=INK):
    """Line-art icon "ship" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.5, -0.05), (0.5, -0.05), (0.35, -0.3), (-0.4, -0.3)], c), _r(0.4, 0.2, c, (-0.05, 0.08), 0.02), _l((0, 0.18), (0, 0.4), c),
                  _p([(-0.55, -0.42), (-0.35, -0.38), (-0.15, -0.42), (0.05, -0.38), (0.25, -0.42), (0.5, -0.38)], c, 1.4, close=False))
@icon("object")
def sailboat(c=INK):
    """Line-art icon "sailboat" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.45, -0.2), (0.45, -0.2), (0.3, -0.38), (-0.3, -0.38)], c), _l((0, -0.2), (0, 0.45), c), _p([(0.03, 0.4), (0.03, -0.12), (0.38, -0.12)], c))
@icon("object")
def submarine(c=INK):
    """Line-art icon "submarine" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Ellipse(1.0, 0.34, color=c, stroke_width=W), _r(0.24, 0.2, c, (0.05, 0.24), 0.03), _l((0.12, 0.34), (0.12, 0.46), c), _d((-0.2, 0), c), _d((0.1, 0), c))
@icon("object")
def bird(c=INK):
    """Line-art icon "bird" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_a(0.26, PI / 6, 2 * PI / 3, c, (-0.2, -0.15)), _a(0.26, PI / 6, 2 * PI / 3, c, (0.2, -0.15)))
@icon("object")
def fish(c=INK):
    """Line-art icon "fish" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Ellipse(0.7, 0.36, color=c, stroke_width=W).move_to([0.05, 0, 0]), _p([(-0.3, 0), (-0.5, 0.18), (-0.5, -0.18)], c), _d((0.24, 0.04), c, 0.03))
@icon("object")
def cell(c=INK):
    """One array cell of the given side showing val (-1 is a dashed cell, an empty string a blank one) on an optional fill."""
    return VGroup(_c(0.42, c), _c(0.15, c, (0.08, 0.04)), _d((-0.2, -0.18), c, 0.03), _d((0.22, -0.2), c, 0.03), _d((-0.18, 0.22), c, 0.03))
@icon("object")
def ball(c=INK):
    """Line-art icon "ball" of the object category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.38, c), _a(0.38, -PI / 3, 2 * PI / 3, c, (-0.38, 0)), _a(0.38, 2 * PI / 3, 2 * PI / 3, c, (0.38, 0)))


# ============================================================ tracking primitives (25)
@icon("tracking")
def bbox_2d(c=INK):
    """Line-art icon "bbox 2d" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup(_r(0.6, 0.9, c, rad=0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.add(_d((0.3 * sx, 0.45 * sy), c, 0.04))
    return g
@icon("tracking")
def bbox_3d(c=INK):
    """Line-art icon "bbox 3d" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    a = [(-0.35, -0.3), (0.2, -0.3), (0.2, 0.2), (-0.35, 0.2)]; b = [(x + 0.18, y + 0.15) for x, y in a]
    return VGroup(_p(a, c), _p(b, c), *[_l(p, q, c) for p, q in zip(a, b)])
@icon("tracking")
def covariance_ellipse(c=INK):
    """Line-art icon "covariance ellipse" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Ellipse(0.9, 0.45, color=c, stroke_width=W).rotate(PI / 6), Ellipse(0.5, 0.25, color=c, stroke_width=1.2).rotate(PI / 6), _d((0, 0), c))
@icon("tracking")
def gate(c=INK):
    """Line-art icon "gate" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_dash(Ellipse(0.9, 0.6, color=c, stroke_width=W), 20), _d((0, 0), c, 0.06), _l((-0.08, 0.2), (0.08, 0.2), c), _l((0, 0.12), (0, 0.28), c),
                  _l((0.16, -0.2), (0.28, -0.08), c), _l((0.28, -0.2), (0.16, -0.08), c))
@icon("tracking")
def measurement(c=INK):
    """Line-art icon "measurement" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.15, 0), (0.15, 0), c, 3), _l((0, -0.15), (0, 0.15), c, 3))
@icon("tracking")
def clutter(c=INK):
    """Line-art icon "clutter" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    rng = np.random.default_rng(1)
    return VGroup(*[VGroup(_l((x - 0.06, y - 0.06), (x + 0.06, y + 0.06), c, 1.8), _l((x - 0.06, y + 0.06), (x + 0.06, y - 0.06), c, 1.8)) for x, y in rng.uniform(-0.4, 0.4, (7, 2))])
@icon("tracking")
def track_trail(c=INK):
    """Line-art icon "track trail" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    pts = [np.array([x, 0.25 * np.sin(3 * x), 0]) for x in np.linspace(-0.45, 0.35, 12)]
    return VGroup(VMobject(color=c, stroke_width=W).set_points_smoothly(pts), *[_d(p[:2], c, 0.03) for p in pts[::3]], _d(pts[-1][:2], c, 0.07))
@icon("tracking")
def velocity_vector(c=INK):
    """Line-art icon "velocity vector" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_d((-0.3, -0.2), c, 0.07), Arrow([-0.3, -0.2, 0], [0.4, 0.3, 0], buff=0, color=c, stroke_width=W, max_tip_length_to_length_ratio=0.25))
@icon("tracking")
def track_label(c=INK):
    """Line-art icon "track label" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.36, c), MathTex(r"\ell", color=c, font_size=40))
@icon("tracking")
def birth(c=INK):
    """Line-art icon "birth" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_dash(_c(0.4, c), 16), _l((-0.15, 0), (0.15, 0), c, 3), _l((0, -0.15), (0, 0.15), c, 3))
@icon("tracking")
def death(c=INK):
    """Line-art icon "death" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_dash(_c(0.4, c), 16), _l((-0.13, -0.13), (0.13, 0.13), c, 3), _l((-0.13, 0.13), (0.13, -0.13), c, 3))
@icon("tracking")
def misdetection(c=INK):
    """Line-art icon "misdetection" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_dash(_r(0.5, 0.8, c, rad=0.0), 18), T("?", 30, c))
@icon("tracking")
def false_alarm(c=INK):
    """Line-art icon "false alarm" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_dash(_r(0.5, 0.8, c, rad=0.0), 18), T("!", 30, c))
@icon("tracking")
def occlusion(c=INK):
    """Line-art icon "occlusion" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.25, c, (-0.12, 0.05)), _r(0.4, 0.8, c, (0.15, 0), 0.04, fill=PANEL))
@icon("tracking")
def id_switch(c=INK):
    """Line-art icon "id switch" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.45, 0.25), (0.45, -0.25), c), _l((-0.45, -0.25), (0.45, 0.25), c), _c(0.12, c, (-0.45, 0.25), fill=BG), _c(0.12, c, (-0.45, -0.25), fill=BG),
                  _c(0.12, c, (0.45, 0.25), fill=BG), _c(0.12, c, (0.45, -0.25), fill=BG))
@icon("tracking")
def track_merge(c=INK):
    """Line-art icon "track merge" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.45, 0.3), (0, 0), c), _l((-0.45, -0.3), (0, 0), c), _l((0, 0), (0.45, 0), c), _d((0, 0), c, 0.07))
@icon("tracking")
def track_split(c=INK):
    """Line-art icon "track split" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return track_merge(c).rotate(PI)
@icon("tracking")
def field_of_view(c=INK):
    """Line-art icon "field of view" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.45, 0), (0.45, 0.35), (0.45, -0.35)], c), _d((-0.45, 0), c, 0.06))
@icon("tracking")
def region_of_interest(c=INK):
    """Line-art icon "region of interest" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_dash(_r(0.9, 0.7, c, rad=0.0), 22), _d((-0.2, 0.1), c), _d((0.15, -0.12), c))
@icon("tracking")
def particle_cloud(c=INK):
    """Line-art icon "particle cloud" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    rng = np.random.default_rng(3)
    return VGroup(*[_d(p, c, 0.025) for p in rng.normal(0, 0.18, (40, 2))])
@icon("tracking")
def gaussian_mixture(c=INK):
    """Line-art icon "gaussian mixture" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    f = lambda x: 0.5 * np.exp(-((x + 0.2) ** 2) / 0.02) + 0.35 * np.exp(-((x - 0.25) ** 2) / 0.015)
    return VGroup(_l((-0.5, -0.3), (0.5, -0.3), c, 1.2), VMobject(color=c, stroke_width=W).set_points_smoothly([np.array([x, -0.3 + f(x) * 1.2, 0]) for x in np.linspace(-0.5, 0.5, 40)]))
@icon("tracking")
def density(c=INK):
    """Filled multi-modal density (e.g. a GLMB / mixture posterior)."""
    f = lambda x: 0.55 * np.exp(-((x + 0.18) ** 2) / 0.025) + 0.38 * np.exp(-((x - 0.26) ** 2) / 0.012) + 0.04
    xs = np.linspace(-0.5, 0.5, 48)
    top = [np.array([x, -0.32 + f(x) * 1.25, 0]) for x in xs]
    area = Polygon(*([np.array([-0.5, -0.32, 0])] + top + [np.array([0.5, -0.32, 0])]), stroke_width=0).set_fill(c, 0.28)
    curve = VMobject(color=c, stroke_width=W).set_points_smoothly(top)
    return VGroup(area, curve, _l((-0.52, -0.32), (0.52, -0.32), c, 1.4))
@icon("tracking")
def density_2d(c=INK):
    """Contour lines of a 2-D two-component density."""
    g = VGroup()
    for (x, y, k) in [(-0.18, 0.08, 3), (0.24, -0.12, 2)]:
        for i in range(k):
            r = 0.1 + 0.11 * i
            g.add(Ellipse(2.2 * r, 1.5 * r, color=c, stroke_width=W - 0.5 * i, stroke_opacity=1 - 0.25 * i).rotate(PI / 7).move_to([x, y, 0]))
        g.add(_d((x, y), c, 0.04))
    return g
@icon("tracking")
def occupancy_grid(c=INK):
    """Line-art icon "occupancy grid" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup()
    on = {(0, 1), (1, 1), (2, 3), (3, 0), (3, 3)}
    for i in range(4):
        for j in range(4):
            g.add(Square(0.22, color=c, stroke_width=1.2).set_fill(c if (i, j) in on else BG, 0.5 if (i, j) in on else 0).move_to([-0.33 + 0.22 * i, -0.33 + 0.22 * j, 0]))
    return g
@icon("tracking")
def heading(c=INK):
    """Line-art icon "heading" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.4, c), Arrow([0, 0, 0], [0.28, 0.28, 0], buff=0, color=c, stroke_width=W), T("N", 16, c).move_to([0, 0.28, 0]))
@icon("tracking")
def ground_plane(c=INK):
    """Line-art icon "ground plane" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.5, -0.3), (0.3, -0.3), (0.5, 0.2), (-0.3, 0.2)], c), _l((-0.1, -0.3), (0.1, 0.2), c, 1), _l((-0.4, -0.05), (0.4, -0.05), c, 1))
@icon("tracking")
def trajectory_set(c=INK):
    """Line-art icon "trajectory set" of the tracking category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[VMobject(color=c, stroke_width=1.8).set_points_smoothly([np.array([x, y0 + 0.15 * np.sin(4 * x + y0 * 5), 0]) for x in np.linspace(-0.45, 0.45, 10)]) for y0 in (-0.3, 0, 0.3)])


# ============================================================ algorithm / math (20)
@icon("algorithm")
def matrix(c=INK):
    """Line-art icon "matrix" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup(); rng = np.random.default_rng(2)
    for i in range(4):
        for j in range(4):
            g.add(Square(0.2, color=LINE, stroke_width=1).set_fill(interpolate_color(ManimColor(CODE), ManimColor(c), rng.random()), 1).move_to([-0.3 + 0.2 * j, 0.3 - 0.2 * i, 0]))
    return g
@icon("algorithm")
def cost_matrix(c=INK):
    """Line-art icon "cost matrix" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    g = matrix(c)
    for k, (i, j) in enumerate([(0, 1), (1, 3), (2, 0), (3, 2)]):
        g.add(Square(0.2, color=INK, stroke_width=2.5).move_to([-0.3 + 0.2 * j, 0.3 - 0.2 * i, 0]))
    return g
@icon("algorithm")
def bipartite(c=INK):
    """Line-art icon "bipartite" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    L = [(-0.35, y) for y in (0.3, 0, -0.3)]; R = [(0.35, y) for y in (0.36, 0.12, -0.12, -0.36)]
    return VGroup(*[_l(L[i], R[j], c, 1.5) for i, j in [(0, 0), (1, 2), (2, 1), (0, 1)]], *[_c(0.07, c, p, fill=BG) for p in L + R])
@icon("algorithm")
def hypothesis_tree(c=INK):
    """Line-art icon "hypothesis tree" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    P = {"r": (0, 0.38), "a": (-0.28, 0.02), "b": (0.28, 0.02), "c": (-0.42, -0.36), "d": (-0.14, -0.36), "e": (0.14, -0.36), "f": (0.42, -0.36)}
    E = [("r", "a"), ("r", "b"), ("a", "c"), ("a", "d"), ("b", "e"), ("b", "f")]
    return VGroup(*[_l(P[a], P[b], c, 1.5) for a, b in E], *[_c(0.06, c, p, fill=BG) for p in P.values()])
@icon("algorithm")
def markov_chain(c=INK):
    """Line-art icon "markov chain" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[_c(0.12, c, (x, 0)) for x in (-0.36, 0, 0.36)], *[Arrow([x + 0.12, 0, 0], [x + 0.24, 0, 0], buff=0, color=c, stroke_width=1.8, max_tip_length_to_length_ratio=0.5) for x in (-0.36, 0)],
                  CurvedArrow([0.36, 0.13, 0], [-0.36, 0.13, 0], angle=PI / 2, color=c, stroke_width=1.5, tip_length=0.08))
@icon("algorithm")
def dice(c=INK):
    """Line-art icon "dice" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.7, 0.7, c, rad=0.1), *[_d(p, c, 0.055) for p in [(-0.18, 0.18), (0, 0), (0.18, -0.18), (0.18, 0.18), (-0.18, -0.18)]])
@icon("algorithm")
def coin_flip(c=INK):
    """Line-art icon "coin flip" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.3, c, (-0.1, -0.05)), T("1", 22, c).move_to([-0.1, -0.05, 0]), CurvedArrow([0.2, 0.15, 0], [0.35, -0.2, 0], angle=-PI / 2, color=c, stroke_width=1.5, tip_length=0.08))
@icon("algorithm")
def histogram(c=INK):
    """Line-art icon "histogram" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.45, -0.4), (0.45, -0.4), c, 1.4), *[Rectangle(width=0.14, height=h, color=c, stroke_width=1.6).set_fill(c, 0.3).move_to([-0.33 + 0.165 * k, -0.4 + h / 2, 0]) for k, h in enumerate([0.2, 0.5, 0.75, 0.45, 0.25, 0.1])])
@icon("algorithm")
def line_chart(c=INK):
    """Line-art icon "line chart" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.45, -0.4), (0.45, -0.4), c, 1.4), _l((-0.45, -0.4), (-0.45, 0.4), c, 1.4),
                  _p([(-0.4, -0.3), (-0.2, -0.05), (0, -0.15), (0.2, 0.15), (0.4, 0.3)], c, close=False))
@icon("algorithm")
def sum_symbol(c=INK):
    """Line-art icon "sum symbol" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(MathTex(r"\sum", color=c, font_size=72))
@icon("algorithm")
def product_symbol(c=INK):
    """Line-art icon "product symbol" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(MathTex(r"\prod", color=c, font_size=72))
@icon("algorithm")
def argmax(c=INK):
    """Line-art icon "argmax" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(MathTex(r"\arg\max", color=c, font_size=40))
@icon("algorithm")
def bayes(c=INK):
    """Line-art icon "bayes" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(MathTex(r"p(x|z)", color=c, font_size=42))
@icon("algorithm")
def rfs_set(c=INK):
    """Line-art icon "rfs set" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(MathTex(r"\{", color=c, font_size=80).move_to([-0.4, 0, 0]), MathTex(r"\}", color=c, font_size=80).move_to([0.4, 0, 0]),
                  *[_d(p, c, 0.05) for p in [(-0.15, 0.12), (0.1, -0.1), (0.18, 0.18)]])
@icon("algorithm")
def bernoulli(c=INK):
    """Line-art icon "bernoulli" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.36, c), MathTex(r"r", color=c, font_size=40))
@icon("algorithm")
def loop_arrow(c=INK):
    """Line-art icon "loop arrow" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Arc(radius=0.34, start_angle=PI / 2, angle=-1.6 * PI, color=c, stroke_width=W).add_tip(tip_length=0.12))
@icon("algorithm")
def funnel(c=INK):
    """Line-art icon "funnel" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.45, 0.35), (0.45, 0.35), (0.08, -0.05), (0.08, -0.4), (-0.08, -0.4), (-0.08, -0.05)], c))
@icon("algorithm")
def sort_rank(c=INK):
    """Line-art icon "sort rank" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[_r(w, 0.14, c, (-0.45 + w / 2, 0.3 - 0.2 * k), 0.03, 1.6) for k, w in enumerate([0.9, 0.7, 0.5, 0.3])])
@icon("algorithm")
def shuffle(c=INK):
    """Line-art icon "shuffle" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(CubicBezier([-0.45, 0.2, 0], [0, 0.2, 0], [0, -0.2, 0], [0.4, -0.2, 0], color=c, stroke_width=W), CubicBezier([-0.45, -0.2, 0], [0, -0.2, 0], [0, 0.2, 0], [0.4, 0.2, 0], color=c, stroke_width=W),
                  _p([(0.4, 0.3), (0.5, 0.2), (0.4, 0.1)], c, close=False), _p([(0.4, -0.1), (0.5, -0.2), (0.4, -0.3)], c, close=False))
@icon("algorithm")
def check_cross(c=INK):
    """Line-art icon "check cross" of the algorithm category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(-0.45, 0), (-0.3, -0.15), (-0.05, 0.2)], c, 3, close=False), _l((0.12, -0.15), (0.42, 0.15), c, 3), _l((0.12, 0.15), (0.42, -0.15), c, 3))


# ============================================================ compute / infrastructure (10)
@icon("compute")
def cpu(c=INK):
    """Line-art icon "cpu" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup(_r(0.5, 0.5, c, rad=0.04), _r(0.22, 0.22, c, rad=0.02))
    for k in np.linspace(-0.15, 0.15, 3):
        g.add(_l((k, 0.25), (k, 0.38), c, 1.5), _l((k, -0.25), (k, -0.38), c, 1.5), _l((0.25, k), (0.38, k), c, 1.5), _l((-0.25, k), (-0.38, k), c, 1.5))
    return g
@icon("compute")
def gpu(c=INK):
    """Line-art icon "gpu" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.9, 0.46, c, rad=0.04), _c(0.14, c, (-0.2, 0)), _c(0.14, c, (0.2, 0)), *[_l((x, -0.23), (x, -0.32), c, 1.5) for x in np.linspace(-0.35, 0.35, 6)])
@icon("compute")
def parallel_workers(c=INK):
    """Line-art icon "parallel workers" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[VGroup(_r(0.2, 0.2, c, (x, 0.28), 0.03), _l((x, 0.18), (x, -0.35), c, 1.6), _d((x, -0.38), c, 0.04)) for x in (-0.3, 0, 0.3)])
@icon("compute")
def sequential_chain(c=INK):
    """Line-art icon "sequential chain" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[_r(0.2, 0.2, c, (x, 0), 0.03) for x in (-0.36, 0, 0.36)], *[_l((x + 0.1, 0), (x + 0.26, 0), c, 1.6) for x in (-0.36, 0)])
@icon("compute")
def server(c=INK):
    """Line-art icon "server" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[VGroup(_r(0.8, 0.22, c, (0, y), 0.03), _d((-0.28, y), c, 0.03), _l((0.05, y), (0.3, y), c, 1.2)) for y in (0.26, 0, -0.26)])
@icon("compute")
def database(c=INK):
    """Line-art icon "database" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Ellipse(0.7, 0.2, color=c, stroke_width=W).move_to([0, 0.3, 0]), _l((-0.35, 0.3), (-0.35, -0.3), c), _l((0.35, 0.3), (0.35, -0.3), c),
                  _a(0.35, PI, PI, c, (0, -0.3)).stretch(0.28, 1, about_point=[0, -0.3, 0]), _a(0.35, PI, PI, c, (0, 0)).stretch(0.28, 1, about_point=[0, 0, 0]))
@icon("compute")
def cloud(c=INK):
    """Line-art icon "cloud" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_a(0.16, PI / 2, PI, c, (-0.28, -0.08)), _a(0.22, PI / 6, 5 * PI / 6, c, (-0.05, 0.02)), _a(0.18, -PI / 3, 5 * PI / 6, c, (0.25, -0.02)), _l((-0.28, -0.24), (0.3, -0.24), c))
@icon("compute")
def network(c=INK):
    """Line-art icon "network" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    P = [(0, 0), (-0.35, 0.28), (0.35, 0.28), (-0.35, -0.28), (0.35, -0.28)]
    return VGroup(*[_l(P[0], p, c, 1.5) for p in P[1:]], _l(P[1], P[2], c, 1), _l(P[3], P[4], c, 1), *[_c(0.08, c, p, fill=BG) for p in P])
@icon("compute")
def clock(c=INK):
    """Line-art icon "clock" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_c(0.4, c), _l((0, 0), (0, 0.25), c), _l((0, 0), (0.18, -0.08), c), _d((0, 0), c, 0.04))
@icon("compute")
def gear(c=INK):
    """Line-art icon "gear" of the compute category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup(_c(0.26, c), _c(0.1, c))
    for a in np.linspace(0, 2 * PI, 9)[:-1]:
        g.add(Square(0.12, color=c, stroke_width=W).set_fill(BG, 1).rotate(a).move_to([0.32 * np.cos(a), 0.32 * np.sin(a), 0]))
    return g


# ============================================================ environment / scene (5 + 5 misc = 10)
@icon("scene")
def building(c=INK):
    """Line-art icon "building" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_r(0.5, 0.9, c, rad=0.02), *[_r(0.1, 0.1, c, (x, y), 0.01, 1.2) for x in (-0.12, 0.12) for y in (0.25, 0.05, -0.15)], _r(0.14, 0.2, c, (0, -0.35), 0.01, 1.2))
@icon("scene")
def tree(c=INK):
    """Line-art icon "tree" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((0, -0.45), (0, -0.05), c), _c(0.3, c, (0, 0.15)))
@icon("scene")
def road(c=INK):
    """Line-art icon "road" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.3, -0.45), (-0.12, 0.45), c), _l((0.3, -0.45), (0.12, 0.45), c), _dash(_l((0, -0.45), (0, 0.45), c, 1.5), 5))
@icon("scene")
def intersection(c=INK):
    """Line-art icon "intersection" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_l((-0.5, 0.15), (-0.15, 0.15), c), _l((0.15, 0.15), (0.5, 0.15), c), _l((-0.5, -0.15), (-0.15, -0.15), c), _l((0.15, -0.15), (0.5, -0.15), c),
                  _l((-0.15, 0.15), (-0.15, 0.5), c), _l((0.15, 0.15), (0.15, 0.5), c), _l((-0.15, -0.15), (-0.15, -0.5), c), _l((0.15, -0.15), (0.15, -0.5), c))
@icon("scene")
def map_pin(c=INK):
    """Line-art icon "map pin" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(0, -0.45), (-0.25, 0.0), (0.25, 0.0)], c).set_stroke(width=0), _a(0.28, -PI / 6 + PI + PI / 3 - PI, 4 * PI / 3, c, (0, 0.12)).rotate(0),
                  _l((-0.24, -0.02), (0, -0.45), c), _l((0.24, -0.02), (0, -0.45), c), _c(0.09, c, (0, 0.12)))
@icon("scene")
def wall(c=INK):
    """Line-art icon "wall" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    g = VGroup()
    for r in range(3):
        for k in range(3):
            g.add(Rectangle(width=0.3, height=0.16, color=c, stroke_width=1.5).move_to([-0.3 + 0.3 * k + (0.15 if r % 2 else 0), -0.18 + 0.18 * r, 0]))
    return g
@icon("scene")
def video_frames(c=INK):
    """Line-art icon "video frames" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(*[_r(0.6, 0.42, c, (-0.12 + 0.12 * k, -0.1 + 0.1 * k), 0.03, fill=PANEL) for k in range(3)])
@icon("scene")
def timeline(c=INK):
    """Line-art icon "timeline" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(Arrow([-0.5, 0, 0], [0.5, 0, 0], buff=0, color=c, stroke_width=W, max_tip_length_to_length_ratio=0.12), *[_l((x, -0.08), (x, 0.08), c, 1.5) for x in (-0.35, -0.12, 0.12)], MathTex("k", color=c, font_size=28).move_to([0.42, -0.2, 0]))
@icon("scene")
def warning(c=INK):
    """Line-art icon "warning" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_p([(0, 0.4), (0.45, -0.35), (-0.45, -0.35)], c), _l((0, 0.12), (0, -0.12), c, 3), _d((0, -0.22), c, 0.04))
@icon("scene")
def eye(c=INK):
    """Line-art icon "eye" of the scene category, returned as a VGroup about 1 unit tall in colour c."""
    return VGroup(_a(0.5, PI / 5, 3 * PI / 5, c, (0, -0.28)), _a(0.5, -PI / 5, -3 * PI / 5, c, (0, 0.28)), _c(0.14, c))


assert len(ICONS) >= 100, len(ICONS)
