"""Parametric reference models and the deliberately wrong variants used to test the grader.

Each function builds one case in its documented frame. The default parameters are correct.
``WRONG`` lists variants that a grader must reject: each is a plausible modelling mistake,
and together the variants of a case make every one of its checks fail at least once.
"""

from __future__ import annotations

from math import cos, pi, radians, sin, sqrt, tan

import cadquery as cq


def cyl(d, start, length, direction=(0, 0, 1)):
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, length, cq.Vector(*start), cq.Vector(*direction)))


def cone(d1, d2, start, length, direction=(0, 0, 1)):
    return cq.Workplane(obj=cq.Solid.makeCone(d1 / 2, d2 / 2, length, cq.Vector(*start), cq.Vector(*direction)))


def box(low, high):
    size = [b - a for a, b in zip(low, high)]
    return cq.Workplane(obj=cq.Solid.makeBox(*size, cq.Vector(*low)))


def soften(part, test, size, chamfer=False):
    """Round (or chamfer) the straight edges that satisfy a test on the edge and its centre."""
    edges = part.newObject([e for e in part.edges("%LINE").vals() if test(e, e.Center())])
    return edges.chamfer(size) if chamfer else edges.fillet(size)


def polygon_prism(points, length, plane="XY", offset=0.0):
    return cq.Workplane(plane).workplane(offset=offset).polyline(points).close().extrude(length)


# --- easy -------------------------------------------------------------------------------


def spacer_bushing(outer=20, bore=10.5, length=15):
    return cyl(outer, (0, 0, 0), length).cut(cyl(bore, (0, 0, 0), length))


def four_hole_plate(thickness=6, hole=5.5, inset=8, holes=4, hole_depth=None):
    part = box((0, 0, 0), (80, 50, thickness))
    spots = [(inset, inset), (80 - inset, inset), (80 - inset, 50 - inset), (inset, 50 - inset)]
    depth = hole_depth or thickness
    for x, y in spots[:holes]:
        part = part.cut(cyl(hole, (x, y, thickness - depth), depth))
    return part


def stepped_shaft(middle=18, middle_length=30, chamfer=1.0, third=10):
    x2, x3 = 20 + middle_length, 45 + middle_length
    profile = [(0, 0), (0, 6 - chamfer), (chamfer, 6), (20, 6), (20, middle / 2), (x2, middle / 2)]
    profile += [(x2, third / 2), (x3 - chamfer, third / 2), (x3, third / 2 - chamfer), (x3, 0)]
    if chamfer == 0:
        profile = [p for i, p in enumerate(profile) if i == 0 or p != profile[i - 1]]
    return cq.Workplane("XY").polyline(profile).close().revolve(360, (0, 0, 0), (1, 0, 0))


def angle_bracket(thickness=5, side_hole_y=12, foot_hole_x=35, foot_hole=6.6, height=60):
    part = box((0, 0, 0), (50, 40, thickness)).union(box((0, 0, 0), (thickness, 40, height)))
    for y in (10, 30):
        part = part.cut(cyl(foot_hole, (foot_hole_x, y, 0), thickness))
    return part.cut(cyl(9, (0, side_hole_y, 45), thickness, (1, 0, 0)))


def inch_washer(outer=1.0, bore=0.406, thickness=0.063, unit=25.4):
    return cyl(outer * unit, (0, 0, 0), thickness * unit).cut(cyl(bore * unit, (0, 0, 0), thickness * unit))


def hex_standoff(flats=10, bore=4.3, length=25, sides=6):
    if sides == 6:
        radius = flats / sqrt(3)
        points = [(radius * cos(k * pi / 3), radius * sin(k * pi / 3)) for k in range(6)]
        part = polygon_prism(points, length)
    else:  # a round bar of the same overall length
        part = cyl(flats, (0, 0, 0), length)
    return part.cut(cyl(bore, (0, 0, 0), length))


def taper_wedge(tall=12, short=4, hole=6, hole_x=20):
    part = polygon_prism([(0, 0), (60, 0), (60, short), (0, tall)], -30, "XZ")
    return part.cut(cyl(hole, (hole_x, 15, -1), tall + 2))


def slotted_strap(slot_width=8, slot_length=40, hole=6.5, hole_x=40, square_ends=False):
    if square_ends:
        part = box((-50, -10, 0), (50, 10, 4))
    else:
        part = box((-40, -10, 0), (40, 10, 4)).union(cyl(20, (-40, 0, 0), 4)).union(cyl(20, (40, 0, 0), 4))
    reach = (slot_length - slot_width) / 2
    slot = box((-reach, -slot_width / 2, 0), (reach, slot_width / 2, 4))
    slot = slot.union(cyl(slot_width, (-reach, 0, 0), 4)).union(cyl(slot_width, (reach, 0, 0), 4))
    part = part.cut(slot)
    for x in (-hole_x, hole_x):
        part = part.cut(cyl(hole, (x, 0, 0), 4))
    return part


# --- intermediate -----------------------------------------------------------------------


def pipe_flange(bolts=8, circle=98, clocking=0.0, face=78, face_height=2, bore=40):
    part = cyl(120, (0, 0, 0), 14)
    if face_height:
        part = part.union(cyl(face, (0, 0, 14), face_height))
    part = part.cut(cyl(bore, (0, 0, 0), 14 + face_height))
    for k in range(bolts):
        angle = radians(clocking) + 2 * pi * k / bolts
        part = part.cut(cyl(11, (circle / 2 * cos(angle), circle / 2 * sin(angle), 0), 14))
    return part


def clamp_collar(slit=2, seat=7, clearance=5.5, tapped=4.2, screw_x=15, bore=20, outer=44):
    part = cyl(outer, (0, 0, 0), 14).cut(cyl(bore, (0, 0, 0), 14))
    if slit:
        part = part.cut(box((0, -slit / 2, 0), (25, slit / 2, 14)))
    part = part.cut(cyl(clearance, (screw_x, 0, 7), 25, (0, 1, 0)))
    part = part.cut(cyl(9.5, (screw_x, seat, 7), 25, (0, 1, 0)))
    return part.cut(cyl(tapped, (screw_x, 0, 7), 25, (0, -1, 0)))


def keyed_shaft(key_depth=4, key_start=10, key_width=8, groove=23.9, groove_gap=5.0, square_key=False):
    part = cyl(25, (0, 0, 0), 100, (1, 0, 0))
    floor, r = 12.5 - key_depth, key_width / 2
    if square_key:
        cutter = box((key_start, -r, floor), (key_start + 36, r, 20))
    else:
        cutter = box((key_start + r, -r, floor), (key_start + 36 - r, r, 20))
        for x in (key_start + r, key_start + 36 - r):
            cutter = cutter.union(cyl(key_width, (x, 0, floor), 20 - floor))
    part = part.cut(cutter)
    x = 100 - groove_gap - 1.3
    ring = cyl(30, (x, 0, 0), 1.3, (1, 0, 0)).cut(cyl(groove, (x, 0, 0), 1.3, (1, 0, 0)))
    return part.cut(ring)


def v_block(half_angle=45.0, relief_depth=20, relief_width=3, side_low=10, side_depth=6):
    top, depth = 40, 15 / tan(radians(half_angle))
    part = box((0, -25, 0), (60, 25, top))
    vee = polygon_prism([(-15, top), (15, top), (0, top - depth)], 60, "YZ")
    part = part.cut(vee)
    if relief_depth:
        part = part.cut(box((0, -relief_width / 2, top - relief_depth), (60, relief_width / 2, top)))
    for sign in (-1, 1):
        a, b = sorted((sign * 25, sign * (25 - side_depth)))
        part = part.cut(box((0, a, side_low), (60, b, side_low + 8)))
    return part


def countersunk_plate(corner=6, head=11.0, angle=90.0, pitch=35, from_below=False, hole=5.5):
    part = box((0, 0, 0), (100, 40, 8))
    if corner:
        part = part.edges("|Z").fillet(corner)
    depth = (head - hole) / 2 / tan(radians(angle / 2))
    for k in (-1, 0, 1):
        x = 50 + k * pitch
        part = part.cut(cyl(hole, (x, 20, 0), 8))
        if from_below and k == 0:
            part = part.cut(cone(head, hole, (x, 20, 0), depth))
        else:
            part = part.cut(cone(hole, head, (x, 20, 8 - depth), depth))
    return part


def clevis(slot=12, slot_depth=32, pin=10, pin_x=38, shank=16, tap_depth=20, rounded=True, one_lug=False):
    part = box((0, -15, 0), (38 if rounded else 50, 15, 24))
    if rounded:
        part = part.union(cyl(24, (38, -15, 12), 30, (0, 1, 0)))
    part = part.cut(box((50 - slot_depth, -slot / 2, 0), (51, slot / 2, 24)))
    part = part.cut(cyl(pin, (pin_x, -15, 12), 15 if one_lug else 30, (0, 1, 0)))
    part = part.union(cyl(shank, (-30, 0, 12), 30, (1, 0, 0)))
    return part.cut(cyl(8.5, (-30, 0, 12), tap_depth, (1, 0, 0)))


def finned_heat_sink(fins=12, fin=1.5, height=20, hole_depth=4, hole_x=15, base=5):
    part = box((0, 0, 0), (70, 60, base))
    pitch = (70 - fin) / (fins - 1)
    for k in range(fins):
        part = part.union(box((k * pitch, 0, 0), (k * pitch + fin, 60, base + height)))
    for x in (hole_x, 70 - hole_x):
        part = part.cut(cyl(2.5, (x, 30, 0), hole_depth))
    return part


def pillow_block(seat=32, seat_depth=9, shoulder=26, axis=40, bolt_x=38, base=12, outer=50):
    r = outer / 2
    part = box((-50, 0, 0), (50, 30, base))
    part = part.union(box((-r, 0, 0), (r, 30, axis))).union(cyl(outer, (0, 0, axis), 30, (0, 1, 0)))
    part = part.cut(cyl(shoulder, (0, 0, axis), 30, (0, 1, 0))).cut(cyl(seat, (0, 0, axis), seat_depth, (0, 1, 0)))
    for x in (-bolt_x, bolt_x):
        part = part.cut(cyl(9, (x, 15, 0), base))
    return part


# --- advanced ---------------------------------------------------------------------------


def ported_manifold(gallery_depth=70, port_floor=20, spot=14, side_depth=25, side_x=30, corner=7, ports=(20, 40, 60)):
    part = box((0, 0, 0), (80, 50, 40)).cut(cyl(12, (0, 25, 20), gallery_depth, (1, 0, 0)))
    for x in ports:
        part = part.cut(cyl(8, (x, 25, port_floor), 40 - port_floor))
        if spot:
            part = part.cut(cyl(spot, (x, 25, 38), 2))
    part = part.cut(cyl(10, (side_x, 0, 20), side_depth, (0, 1, 0)))
    for x in (corner, 80 - corner):
        for y in (corner, 50 - corner):
            part = part.cut(cyl(6.5, (x, y, 0), 40))
    return part


def geneva_wheel(slots=6, slot_width=5, slot_floor=14, lock_radius=14, hub_height=6, bore=10):
    centre = 30 / cos(pi / 6)
    part = cyl(60, (0, 0, 0), 6)
    cutter = box((slot_floor, -slot_width / 2, 0), (40, slot_width / 2, 6)).union(
        cyl(slot_width, (slot_floor, 0, 0), 6)
    )
    for k in range(slots):
        part = part.cut(cutter.rotate((0, 0, 0), (0, 0, 1), 360 * k / slots))
        if lock_radius:
            angle = 2 * pi * (k + 0.5) / slots
            part = part.cut(cyl(2 * lock_radius, (centre * cos(angle), centre * sin(angle), 0), 6))
    if hub_height:
        part = part.union(cyl(20, (0, 0, 0), 6 + hub_height))
    return part.cut(cyl(bore, (0, 0, 0), 6 + hub_height))


def vee_pulley(included=38.0, depth=11, web=6, hub_length=28, key_top=9.3, key_width=5, holes=4, rim_inner=52, bore=14):
    half = 13 / 2 - depth * tan(radians(included / 2))
    r = 40
    rim = [(rim_inner / 2, -10), (r, -10), (r, -6.5), (r - depth, -half), (r - depth, half), (r, 6.5), (r, 10)]
    rim += [(rim_inner / 2, 10)]
    part = cq.Workplane("XZ").polyline(rim).close().revolve(360, (0, 0, 0), (0, 1, 0))
    part = part.union(cyl(rim_inner, (0, 0, -web / 2), web)).union(cyl(30, (0, 0, -hub_length / 2), hub_length))
    part = part.cut(cyl(bore, (0, 0, -20), 40))
    if key_width:
        part = part.cut(box((0, -key_width / 2, -20), (key_top, key_width / 2, 20)))
    for k in range(holes):
        angle = 2 * pi * k / holes
        part = part.cut(cyl(8, (20.5 * cos(angle), 20.5 * sin(angle), -web / 2), web))
    return part


def pipe_elbow(bend=50, inner=28, flange=70, bolt_angle=45.0, bolts=4, mitred=False):
    end = 20 + bend

    def run(d):
        straight = cyl(d, (0, 0, 0), 20).union(cyl(d, (bend, 0, end), 20, (1, 0, 0)))
        if mitred:  # two straight pipes meeting at a sharp corner
            return cyl(d, (0, 0, 0), end).union(cyl(d, (0, 0, end), bend + 20, (1, 0, 0)))
        turn = cq.Workplane("XY", origin=(0, 0, 20)).circle(d / 2).revolve(90, (bend, 0, 0), (bend, 1, 0))
        return straight.union(turn)

    part = run(34).union(cyl(flange, (0, 0, 0), 8)).union(cyl(flange, (bend + 12, 0, end), 8, (1, 0, 0)))
    part = part.cut(run(inner))
    for k in range(bolts):
        angle = radians(bolt_angle) + 2 * pi * k / bolts
        a, b = 26 * cos(angle), 26 * sin(angle)
        part = part.cut(cyl(9, (a, b, 0), 8)).cut(cyl(9, (bend + 12, a, end + b), 8, (1, 0, 0)))
    return part


def crankshaft_throw(throw=20, pin=16, drilling=6, web=10, main=20, square_webs=False, drilling_start=25):
    x1, x2 = 25 + web, 43 + web
    part = cyl(main, (0, 0, 0), 25, (1, 0, 0)).union(cyl(main, (x2 + web, 0, 0), 25, (1, 0, 0)))
    for x in (25, x2):
        if square_webs:
            part = part.union(box((x, -16, -16), (x + web, 16, throw + 16)))
        else:
            part = part.union(box((x, -16, 0), (x + web, 16, throw)))
            part = part.union(cyl(32, (x, 0, 0), web, (1, 0, 0))).union(cyl(32, (x, 0, throw), web, (1, 0, 0)))
    part = part.union(cyl(pin, (x1, 0, throw), 18, (1, 0, 0)))
    if drilling:
        part = part.cut(cyl(drilling, (drilling_start, 0, throw), x2 + web - drilling_start, (1, 0, 0)))
    return part


def connecting_rod(centres=90, big=30, small=14, pocket_depth=3, pockets=2, shank=16, end_thickness=20, big_outer=44):
    h = end_thickness / 2
    part = cyl(big_outer, (0, 0, -h), 2 * h).union(cyl(24, (centres, 0, -h), 2 * h))
    part = part.union(box((0, -shank / 2, -6), (centres, shank / 2, 6)))
    if pockets:
        part = part.cut(box((28, -4, 6 - pocket_depth), (72, 4, 6)))
    if pockets == 2:
        part = part.cut(box((28, -4, -6), (72, 4, -6 + pocket_depth)))
    return part.cut(cyl(big, (0, 0, -h), 2 * h)).cut(cyl(small, (centres, 0, -h), 2 * h))


def square_hopper(wall=2.0, outlet=40, inlet=120, bolt=67, closed=False, flange=150):
    def loft(inset):
        a, b = outlet / 2 - inset, inlet / 2 - inset
        part = box((-a, -a, 0), (a, a, 20)).union(box((-b, -b, 100), (b, b, 110)))
        taper = cq.Workplane("XY", origin=(0, 0, 20)).rect(2 * a, 2 * a).workplane(offset=80).rect(2 * b, 2 * b)
        return part.union(taper.loft(ruled=True))

    part = loft(0).union(box((-flange / 2, -flange / 2, 106), (flange / 2, flange / 2, 110)))
    part = part.cut(loft(wall))
    if closed:
        part = part.union(box((-outlet / 2, -outlet / 2, 0), (outlet / 2, outlet / 2, 2)))
    for x in (-bolt, bolt):
        for y in (-bolt, bolt):
            part = part.cut(cyl(7, (x, y, 106), 4))
    return part


def journal_assembly(bore=16.1, pin=16.0, oil_z=12, fused=False, pin_only=False, chamfer=1.0):
    bushing = cyl(24, (0, 0, 0), 20).union(cyl(32, (0, 0, 0), 3)).cut(cyl(bore, (0, 0, 0), 20))
    if oil_z:
        bushing = bushing.cut(cyl(3, (0, 0, oil_z), 20, (1, 0, 0)))
    shaft = cyl(pin, (0, 0, -10), 40)
    if chamfer:
        shaft = shaft.faces("<Z or >Z").chamfer(chamfer)
    if fused:
        return bushing.union(shaft)
    if pin_only:
        return shaft
    return cq.Workplane(obj=cq.Compound.makeCompound([bushing.val(), shaft.val()]))


MODELS = {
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
    "advanced-journal-assembly": journal_assembly,
}

WRONG: dict[str, dict] = {
    "easy-spacer-bushing": {
        "bore made to the nominal bolt size": {"bore": 10.0},
        "outside diameter 1 mm too large": {"outer": 21},
        "1 mm too long": {"length": 16},
    },
    "easy-four-hole-plate": {
        "one hole missing": {"holes": 3},
        "holes 10 mm from the edges": {"inset": 10},
        "holes drilled 5 mm deep instead of through": {"hole_depth": 5},
        "plate 5 mm thick": {"thickness": 5},
        "corners rounded to 2 mm": lambda p: soften(p, lambda e, c: abs(e.Length() - 6) < 0.1, 2),
    },
    "easy-stepped-shaft": {
        "no end chamfers": {"chamfer": 0},
        "middle step 1 mm too short": {"middle_length": 29},
        "middle diameter 17.9": {"middle": 17.9},
    },
    "easy-angle-bracket": {
        "mirror image": {"side_hole_y": 28},
        "upright 4 mm too short": {"height": 56},
        "foot holes measured from the inside face": {"foot_hole_x": 40},
        "4 mm material": {"thickness": 4},
        "bent corner with a 3 mm radius inside and outside": lambda p: soften(
            soften(p, lambda e, c: abs(c.x - 5) + abs(c.z - 5) < 0.1, 3), lambda e, c: abs(c.x) + abs(c.z) < 0.1, 3
        ),
        "free corners rounded to 1 mm": lambda p: soften(p, lambda e, c: abs(e.Length() - 5) < 0.1, 1),
    },
    "easy-inch-washer": {
        "inches read as millimetres": {"unit": 1.0},
        "thickness rounded to 1.5 mm": {"thickness": 1.5 / 25.4},
        "bore rounded to 10 mm": {"bore": 10 / 25.4},
        "outside diameter rounded to 25 mm": {"outer": 25 / 25.4},
    },
    "easy-hex-standoff": {
        "10 mm measured across corners": {"flats": 10 * sqrt(3) / 2},
        "round instead of hexagonal": {"sides": 0},
        "bore 4.0": {"bore": 4.0},
        "0.2 mm chamfers on the ends": lambda p: p.faces("<Z or >Z").edges("%LINE").chamfer(0.2),
    },
    "easy-taper-wedge": {
        "thin end 5 mm": {"short": 5},
        "hole 20 mm from the thin end": {"hole_x": 40},
        "thick end 11 mm": {"tall": 11},
        "long base edges rounded to 0.7 mm": lambda p: soften(
            p, lambda e, c: c.z < 0.1 and abs(e.Length() - 60) < 0.1, 0.7
        ),
    },
    "easy-slotted-strap": {
        "slot length measured between centres": {"slot_length": 48},
        "square ends": {"square_ends": True},
        "slot 7 mm wide": {"slot_width": 7},
        "end holes 1 mm out of place": {"hole_x": 39},
        "strap scaled by 1%": ("scale", 1.01),
    },
    "intermediate-pipe-flange": {
        "six bolt holes": {"bolts": 6},
        "bolt holes straddle the axis": {"clocking": 22.5},
        "bolt circle 96": {"circle": 96},
        "raised face missing": {"face_height": 0},
        "raised face diameter 76": {"face": 76},
    },
    "intermediate-clamp-collar": {
        "no slit": {"slit": 0},
        "counterbore seat 1 mm too deep": {"seat": 6},
        "clearance hole on both sides": {"tapped": 5.5},
        "screw 0.5 mm too far in": {"screw_x": 14.5},
        "outside diameter 45": {"outer": 45},
    },
    "intermediate-keyed-shaft": {
        "keyway 5 mm deep": {"key_depth": 5},
        "keyway with square ends": {"square_key": True},
        "keyway starts 12 mm from the end": {"key_start": 12},
        "retaining ring groove too shallow": {"groove": 24.5},
        "groove at 3 mm from the end": {"groove_gap": 3.0},
        "shaft scaled by 1%": ("scale", 1.01),
    },
    "intermediate-v-block": {
        "60 degree groove": {"half_angle": 30.0},
        "no relief slot": {"relief_depth": 0},
        "clamping grooves measured from the top": {"side_low": 22},
        "block scaled by 1%": ("scale", 1.01),
        "2 mm hole that nobody asked for": lambda p: p.cut(cyl(2, (10, 0, 0), 30)),
        "long outer edges rounded to 1 mm": lambda p: soften(
            p, lambda e, c: abs(abs(c.y) - 25) < 0.1 and abs(c.z - 20) > 19.9, 1
        ),
    },
    "intermediate-countersunk-plate": {
        "82 degree countersinks": {"angle": 82.0},
        "middle countersink on the wrong face": {"from_below": True},
        "corner radius 5": {"corner": 5},
        "hole pitch 30": {"pitch": 30},
        "plate scaled by 1%": ("scale", 1.01),
    },
    "intermediate-clevis": {
        "slot 30 mm deep": {"slot_depth": 30},
        "slot 10 mm wide": {"slot": 10},
        "pin hole through one lug only": {"one_lug": True},
        "square lug ends": {"rounded": False},
        "shank hole 25 mm deep": {"tap_depth": 25},
        "clevis scaled by 1%": ("scale", 1.01),
        "slot bottom corners rounded to 1.5 mm": lambda p: soften(
            p, lambda e, c: abs(c.x - 18) < 0.1 and abs(c.z) < 0.1, 1.5
        ),
    },
    "intermediate-finned-heat-sink": {
        "eleven fins": {"fins": 11},
        "fins 2 mm thick": {"fin": 2},
        "mounting holes through the base": {"hole_depth": 5},
        "fins 25 mm above the base": {"height": 25},
        "mounting holes 1 mm out of place": {"hole_x": 14},
        "outer corners rounded to 1.3 mm": lambda p: soften(p, lambda e, c: abs(e.Length() - 25) < 0.1, 1.3),
    },
    "intermediate-pillow-block": {
        "bearing seat 8 mm deep": {"seat_depth": 8},
        "no shoulder": {"shoulder": 32},
        "shaft height measured from the top of the base": {"axis": 52},
        "mounting holes 2 mm out of place": {"bolt_x": 40},
        "base 10 mm thick": {"base": 10},
        "housing 48 mm wide": {"outer": 48},
        "2.5 mm fillets between housing and base": lambda p: soften(
            p, lambda e, c: abs(abs(c.x) - 25) < 0.1 and abs(c.z - 12) < 0.1, 2.5
        ),
    },
    "advanced-ported-manifold": {
        "gallery drilled right through": {"gallery_depth": 80},
        "top ports stop short of the gallery": {"port_floor": 27},
        "no spotfaces": {"spot": 0},
        "side port stops short of the gallery": {"side_depth": 18},
        "mirror image": ("mirror",),
        "block scaled by 1%": ("scale", 1.01),
        "1 mm chamfers on the upright edges": lambda p: soften(
            p, lambda e, c: abs(e.Length() - 40) < 0.1 and abs(abs(c.x - 40) - 40) < 0.1, 1, chamfer=True
        ),
    },
    "advanced-geneva-wheel": {
        "slots 1 mm too shallow": {"slot_floor": 15},
        "no locking arcs": {"lock_radius": 0},
        "locking arc radius 13": {"lock_radius": 13},
        "hub missing": {"hub_height": 0},
        "bore 8": {"bore": 8},
    },
    "advanced-vee-pulley": {
        "40 degree groove": {"included": 40.0},
        "groove 10 mm deep": {"depth": 10},
        "no keyway": {"key_width": 0},
        "keyway depth measured from the centre": {"key_top": 8.2},
        "five lightening holes": {"holes": 5},
        "hub flush with the rim": {"hub_length": 20},
        "web 5 mm thick": {"web": 5},
        "keyway corners rounded to 1 mm": lambda p: soften(
            p, lambda e, c: abs(e.Length() - 28) < 0.1 and abs(c.x - 9.3) < 0.1, 1
        ),
    },
    "advanced-pipe-elbow": {
        "mitred corner instead of a bend": {"mitred": True},
        "bend radius measured to the inside": {"bend": 67},
        "bolt holes on the axes": {"bolt_angle": 0.0},
        "wall 2.5 mm": {"inner": 29},
        "flanges 66 mm": {"flange": 66},
    },
    "advanced-crankshaft-throw": {
        "stroke used as the throw": {"throw": 40},
        "square webs": {"square_webs": True},
        "no drilling": {"drilling": 0},
        "drilling stops inside the crankpin": {"drilling_start": 40},
        "webs 8 mm thick": {"web": 8},
        "main journals 22": {"main": 22},
    },
    "advanced-connecting-rod": {
        "centres 92": {"centres": 92},
        "pocket on one side only": {"pockets": 1},
        "pockets 2 mm deep": {"pocket_depth": 2},
        "big end bore 29": {"big": 29},
        "big end outside diameter 46": {"big_outer": 46},
        "reverse pocket measured from the wrong end": lambda p: connecting_rod(pockets=1).cut(
            box((18, -4, -6), (62, 4, -3))
        ),
        "pocket corners rounded to 1.5 mm": lambda p: soften(
            p, lambda e, c: abs(e.Length() - 3) < 0.1 and abs(abs(c.y) - 4) < 0.1, 1.5
        ),
    },
    "advanced-square-hopper": {
        "wall 3 mm": {"wall": 3.0},
        "outlet closed": {"closed": True},
        "outlet 40 mm measured inside": {"outlet": 44},
        "flange holes 1 mm out of place": {"bolt": 66},
        "flange 148 mm": {"flange": 148},
        "flange corners rounded to 5 mm": lambda p: soften(
            p, lambda e, c: abs(abs(c.x) - 75) < 0.1 and abs(e.Length() - 4) < 0.1, 5
        ),
    },
    "advanced-journal-assembly": {
        "no running clearance": {"bore": 16.0},
        "clearance applied to the radius": {"bore": 16.2},
        "bodies fused together": {"bore": 16.0, "fused": True},
        "pin only": {"pin_only": True},
        "oil hole at mid length": {"oil_z": 10},
        "no chamfers on the pin": {"chamfer": 0},
        "assembly scaled by 1%": ("scale", 1.01),
    },
}


def build(case_id: str) -> cq.Workplane:
    return MODELS[case_id]()


def build_wrong(case_id: str, name: str) -> cq.Workplane:
    change = WRONG[case_id][name]
    if isinstance(change, dict):
        return MODELS[case_id](**change)
    part = MODELS[case_id]()
    if callable(change):
        return change(part)
    if change[0] == "scale":
        return cq.Workplane(obj=part.val().scale(change[1]))
    return part.mirror("XZ")


def shape_of(part: cq.Workplane):
    """One shape holding every solid of a model, without a wrapper around a single solid."""
    solids = part.solids().vals()
    return solids[0].wrapped if len(solids) == 1 else cq.Compound.makeCompound(solids).wrapped
