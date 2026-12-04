"""Expected volumes and section areas derived by hand, without a CAD kernel.

Each function computes its result from the dimensions in the task text using closed
formulas, or one-dimensional Gauss-Legendre quadrature where two curved surfaces meet.
The numbers in the case files must agree with these, and the reference solids must agree
with both, so an error in a specification and an error in a model cannot hide each other.
"""

from math import atan2, cos, pi, radians, sin, sqrt, tan

import numpy as np


def integrate(f, a, b, n=400):
    """Quadrature that stays accurate for integrands with square-root ends."""
    t, w = np.polynomial.legendre.leggauss(n)
    # x = centre - half * cos(theta) removes the singular slope at both ends.
    theta = (t + 1) * pi / 2
    half, centre = (b - a) / 2, (a + b) / 2
    return float(sum(wi * f(centre - half * cos(ti)) * half * sin(ti) for ti, wi in zip(theta, w)) * pi / 2)


def disc(d):
    return pi * d * d / 4


def cone(d1, d2, h):
    return pi * h / 12 * (d1 * d1 + d1 * d2 + d2 * d2)


def spacer_bushing():
    return (disc(20) - disc(10.5)) * 15


def four_hole_plate():
    return (80 * 50 - 4 * disc(5.5)) * 6


def stepped_shaft():
    return cone(10, 12, 1) + disc(12) * 19 + disc(18) * 30 + disc(10) * 24 + cone(10, 8, 1)


def angle_bracket():
    return (50 * 5 + 55 * 5) * 40 - 2 * disc(6.6) * 5 - disc(9) * 5


def inch_washer():
    return (disc(1.0) - disc(0.406)) * 0.063 * 25.4**3


def hex_standoff():
    return (sqrt(3) / 2 * 10**2 - disc(4.3)) * 25


def taper_wedge():
    height_at_hole = 12 - 8 * 20 / 60
    return 60 * 30 * (12 + 4) / 2 - disc(6) * height_at_hole


def slotted_strap():
    return 4 * (80 * 20 + disc(20) - 2 * disc(6.5) - (32 * 8 + disc(8)))


def pipe_flange():
    return (disc(120) - 8 * disc(11)) * 14 + disc(78) * 2 - disc(40) * 16


def clamp_collar():
    ring = (disc(44) - disc(20)) * 14
    slit = integrate(lambda y: sqrt(484 - y * y) - sqrt(100 - y * y), -1, 1) * 14

    def chord(d, x):
        return 2 * sqrt(max(0.0, d * d / 4 - (x - 15) ** 2))

    def outer(x):
        return sqrt(484 - x * x)

    tapped = integrate(lambda x: chord(4.2, x) * (outer(x) - 1), 15 - 2.1, 15 + 2.1)
    clearance = integrate(lambda x: chord(5.5, x) * (7 - 1), 15 - 2.75, 15 + 2.75)
    counterbore = integrate(lambda x: chord(9.5, x) * (outer(x) - 7), 15 - 4.75, 15 + 4.75)
    return ring - slit - tapped - clearance - counterbore


def keyed_shaft():
    shaft = disc(25) * 100
    keyway = integrate(lambda y: (sqrt(12.5**2 - y * y) - 8.5) * (28 + 2 * sqrt(16 - y * y)), -4, 4)
    groove = (disc(25) - disc(23.9)) * 1.3
    return shaft - keyway - groove


def v_block_profile():
    vee = 30 * 15 / 2
    relief = integrate(lambda y: 20 - (15 - abs(y)), -1.5, 0) * 2
    return 50 * 40 - vee - relief - 2 * 6 * 8


def v_block():
    return v_block_profile() * 60


def countersunk_plate():
    outline = 100 * 40 - (4 - pi) * 36
    return outline * 8 - 3 * (disc(5.5) * 5.25 + cone(5.5, 11, 2.75))


def clevis():
    side = 38 * 24 + disc(24) / 2
    slot = (20 * 24 + disc(24) / 2) * 12
    return side * 30 - slot - 2 * disc(10) * 9 + disc(16) * 30 - disc(8.5) * 20


def finned_heat_sink():
    return 70 * 60 * 5 + 12 * 1.5 * 20 * 60 - 2 * disc(2.5) * 4


def pillow_block():
    upright = (50 * 28 + disc(50) / 2) * 30
    return 100 * 30 * 12 + upright - disc(32) * 9 - disc(26) * 21 - 2 * disc(9) * 12


def ported_manifold():
    gallery = disc(12) * 70
    top = integrate(lambda y: 2 * sqrt(16 - y * y) * (38 - (20 + sqrt(36 - y * y))), -4, 4) + disc(14) * 2
    side = integrate(lambda z: 2 * sqrt(25 - z * z) * (25 - sqrt(36 - z * z)), -5, 5)
    return 80 * 50 * 40 - gallery - 3 * top - side - 4 * disc(6.5) * 40


GENEVA_CENTRE = 30 / cos(pi / 6)


def geneva_profile():
    slot = disc(5) / 2 + integrate(lambda y: sqrt(900 - y * y) - 14, -2.5, 2.5)
    r, big, c = 14.0, 30.0, GENEVA_CENTRE
    x = (c * c + big * big - r * r) / (2 * c)  # plane of the common chord
    h = sqrt(big * big - x * x)
    lens = big**2 * atan2(h, x) - x * h + r**2 * atan2(h, c - x) - (c - x) * h
    return disc(60) - 6 * slot - 6 * lens - disc(10)


def geneva_half_size():
    r, big, c = 14.0, 30.0, GENEVA_CENTRE
    x = (c * c + big * big - r * r) / (2 * c)
    return sqrt(900 - 2.5**2), x


def geneva_wheel():
    return geneva_profile() * 6 + (disc(20) - disc(10)) * 6


def vee_groove_bottom():
    return 13 - 2 * 11 * tan(radians(19))


def vee_pulley():
    groove = integrate(lambda r: 2 * pi * r * (13 - 2 * (40 - r) * tan(radians(19))), 29, 40)
    rim = (disc(80) - disc(52)) * 20 - groove
    web = (disc(52) - disc(30) - 4 * disc(8)) * 6
    keyway = integrate(lambda y: 9.3 - sqrt(49 - y * y), -2.5, 2.5) * 28
    return rim + web + (disc(30) - disc(14)) * 28 - keyway


def pipe_elbow():
    wall = disc(34) - disc(28)
    flange = (disc(70) - disc(28) - 4 * disc(9)) * 8
    return wall * (2 * 12 + pi / 2 * 50) + 2 * flange


def crankshaft_throw():
    web = (20 * 32 + disc(32)) * 10
    return 2 * disc(20) * 25 + 2 * web + disc(16) * 18 - disc(6) * 38


def connecting_rod():
    ends = (disc(44) - disc(30) + disc(24) - disc(14)) * 20
    shank = integrate(lambda y: 90 - sqrt(144 - y * y) - sqrt(484 - y * y), -8, 8) * 12
    return ends + shank - 2 * 44 * 8 * 3


def square_hopper():
    def frustum(a, b, h):
        return h / 3 * (a * a + a * b + b * b)

    outer = 40**2 * 20 + frustum(40, 120, 80) + 120**2 * 10
    inner = 36**2 * 20 + frustum(36, 116, 80) + 116**2 * 10
    return outer - inner + (150**2 - 120**2 - 4 * disc(7)) * 4


def journal_pin():
    return disc(16) * 38 + 2 * cone(14, 16, 1)


def journal_bushing():
    oil = integrate(lambda y: 2 * sqrt(2.25 - y * y) * (sqrt(144 - y * y) - sqrt(8.05**2 - y * y)), -1.5, 1.5)
    return (disc(24) - disc(16.1)) * 20 + (disc(32) - disc(24)) * 3 - oil


VOLUMES = {
    "easy-spacer-bushing": spacer_bushing,
    "easy-four-hole-plate": four_hole_plate,
    "easy-stepped-shaft": stepped_shaft,
    "easy-angle-bracket": angle_bracket,
    "easy-inch-washer": inch_washer,
    "easy-hex-standoff": hex_standoff,
    "easy-taper-wedge": taper_wedge,
    "easy-slotted-strap": slotted_strap,
    "intermediate-pipe-flange": pipe_flange,
    "intermediate-clamp-collar": clamp_collar,
    "intermediate-keyed-shaft": keyed_shaft,
    "intermediate-v-block": v_block,
    "intermediate-countersunk-plate": countersunk_plate,
    "intermediate-clevis": clevis,
    "intermediate-finned-heat-sink": finned_heat_sink,
    "intermediate-pillow-block": pillow_block,
    "advanced-ported-manifold": ported_manifold,
    "advanced-geneva-wheel": geneva_wheel,
    "advanced-vee-pulley": vee_pulley,
    "advanced-pipe-elbow": pipe_elbow,
    "advanced-crankshaft-throw": crankshaft_throw,
    "advanced-connecting-rod": connecting_rod,
    "advanced-square-hopper": square_hopper,
    "advanced-journal-assembly": (journal_pin, journal_bushing),
}

SECTIONS = {
    ("intermediate-v-block", "profile-section"): v_block_profile,
    ("advanced-geneva-wheel", "wheel-section"): geneva_profile,
    ("advanced-pipe-elbow", "bend-section"): lambda: disc(34) - disc(28),
    ("advanced-square-hopper", "wall-section"): lambda: 80**2 - 76**2,
}
