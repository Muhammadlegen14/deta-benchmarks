"""Example submission: builds all 24 benchmark parts with CadQuery.

Written from the task prompts alone, without sight of any reference model or
grader. It reads no other files; every dimension below comes from a prompt.
All dimensions are in millimetres.

Usage: python build.py OUTPUT_FOLDER
Writes one <task-id>.step file per part into OUTPUT_FOLDER.
"""

import argparse
import math
from pathlib import Path

import cadquery as cq

PARTS = {}


def part(task_id):
    """Register a function that builds the part for one task."""

    def register(build):
        PARTS[task_id] = build
        return build

    return register


def box(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box given by its limits."""
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(start, direction, diameter, length):
    """Cylinder from a start point along a direction."""
    solid = cq.Solid.makeCylinder(diameter / 2, length, cq.Vector(*start), cq.Vector(*direction))
    return cq.Workplane(obj=solid)


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


# ---------------------------------------------------------------- easy


@part("easy-angle-bracket")
def angle_bracket():
    outline = [(0, 0), (50, 0), (50, 5), (5, 5), (5, 60), (0, 60)]
    body = cq.Workplane("XZ").polyline(outline).close().extrude(-40)
    for y in (10, 30):
        body = body.cut(cyl((35, y, 0), Z, 6.6, 5))
    return body.cut(cyl((0, 12, 45), X, 9, 5))


@part("easy-four-hole-plate")
def four_hole_plate():
    return cq.Workplane().box(80, 50, 6).faces(">Z").workplane().rect(64, 34, forConstruction=True).vertices().hole(5.5)


@part("easy-hex-standoff")
def hex_standoff():
    across_corners = 10 / math.cos(math.radians(30))
    return cq.Workplane().polygon(6, across_corners).extrude(25).faces(">Z").workplane().hole(4.3)


@part("easy-inch-washer")
def inch_washer():
    inch = 25.4
    return cq.Workplane().circle(1.000 * inch / 2).circle(0.406 * inch / 2).extrude(0.063 * inch)


@part("easy-slotted-strap")
def slotted_strap():
    return (
        cq.Workplane()
        .slot2D(100, 20)
        .extrude(4)
        .faces(">Z")
        .workplane()
        .slot2D(40, 8)
        .cutThruAll()
        .faces(">Z")
        .workplane(origin=(0, 0, 4))
        .pushPoints([(-40, 0), (40, 0)])
        .hole(6.5)
    )


@part("easy-spacer-bushing")
def spacer_bushing():
    return cq.Workplane().circle(10).circle(5.25).extrude(15)


@part("easy-stepped-shaft")
def stepped_shaft():
    body = (
        cq.Workplane()
        .circle(6)
        .extrude(20)
        .faces(">Z")
        .workplane()
        .circle(9)
        .extrude(30)
        .faces(">Z")
        .workplane()
        .circle(5)
        .extrude(25)
    )
    return body.faces("<Z").edges().chamfer(1).faces(">Z").edges().chamfer(1)


@part("easy-taper-wedge")
def taper_wedge():
    body = cq.Workplane("XZ").polyline([(0, 0), (60, 0), (60, 4), (0, 12)]).close().extrude(-30)
    return body.cut(cyl((20, 15, 0), Z, 6, 12))


# -------------------------------------------------------- intermediate


@part("intermediate-clamp-collar")
def clamp_collar():
    body = cq.Workplane().circle(22).circle(10).extrude(14)
    body = body.cut(box(5, 25, -1, 1, 0, 14))  # slit, +X side only
    body = body.cut(cyl((15, 0, 7), Y, 5.5, 25))  # clearance hole, +Y side
    body = body.cut(cyl((15, 7, 7), Y, 9.5, 18))  # counterbore, seat at Y = 7
    return body.cut(cyl((15, 0, 7), (0, -1, 0), 4.2, 25))  # tapping-size hole, -Y side


@part("intermediate-clevis")
def clevis():
    # Body from X = 0 (back face) to X = 50 (tip); shank from X = -30 to 0.
    body = box(0, 38, -15, 15, -12, 12).union(cyl((38, -15, 0), Y, 24, 30)).clean()
    body = body.union(cyl((-30, 0, 0), X, 16, 30))
    body = body.cut(box(18, 50, -6, 6, -12, 12))  # fork slot
    body = body.cut(cyl((38, -15, 0), Y, 10, 30))  # pin hole
    return body.cut(cyl((-30, 0, 0), X, 8.5, 20))  # blind hole in the shank


@part("intermediate-countersunk-plate")
def countersunk_plate():
    return (
        cq.Workplane()
        .box(100, 40, 8)
        .edges("|Z")
        .fillet(6)
        .faces(">Z")
        .workplane()
        .pushPoints([(-35, 0), (0, 0), (35, 0)])
        .cskHole(5.5, 11, 90)
    )


@part("intermediate-finned-heat-sink")
def finned_heat_sink():
    body = box(0, 70, 0, 60, 0, 5)
    pitch = (70 - 1.5) / 11
    for i in range(12):
        body = body.union(box(i * pitch, i * pitch + 1.5, 0, 60, 5, 25))
    for x in (15, 55):
        body = body.cut(cyl((x, 30, 0), Z, 2.5, 4))
    return body


@part("intermediate-keyed-shaft")
def keyed_shaft():
    body = cyl((0, 0, 0), X, 25, 100)
    keyway = cq.Workplane("XY", origin=(28, 0, 8.5)).slot2D(36, 8).extrude(10)
    groove = cq.Workplane("YZ", origin=(93.7, 0, 0)).circle(15).circle(23.9 / 2).extrude(1.3)
    return body.cut(keyway).cut(groove)


@part("intermediate-pillow-block")
def pillow_block():
    # The front face is at Y = 0.
    body = box(-50, 50, 0, 30, 0, 12).union(box(-25, 25, 0, 30, 0, 40)).union(cyl((0, 0, 40), Y, 50, 30)).clean()
    body = body.cut(cyl((0, 0, 40), Y, 32, 9)).cut(cyl((0, 0, 40), Y, 26, 30))
    for x in (-38, 38):
        body = body.cut(cyl((x, 15, 0), Z, 9, 12))
    return body


@part("intermediate-pipe-flange")
def pipe_flange():
    body = (
        cq.Workplane()
        .circle(60)
        .extrude(14)
        .faces(">Z")
        .workplane()
        .circle(39)
        .extrude(2)
        .faces(">Z")
        .workplane()
        .hole(40)
    )
    return body.cut(cq.Workplane().polarArray(49, 0, 360, 8).circle(5.5).extrude(14))


@part("intermediate-v-block")
def v_block():
    right = [
        (25, 0),
        (25, 10),
        (19, 10),
        (19, 18),
        (25, 18),
        (25, 40),
        (15, 40),
        (1.5, 26.5),
        (1.5, 20),
    ]  # base, side groove, vee, relief slot
    left = [(-y, z) for y, z in reversed(right)]
    return cq.Workplane("YZ").polyline(right + left).close().extrude(60)


# ------------------------------------------------------------ advanced


@part("advanced-connecting-rod")
def connecting_rod():
    body = box(0, 90, -8, 8, -6, 6).union(cyl((0, 0, -10), Z, 44, 20)).union(cyl((90, 0, -10), Z, 24, 20))
    body = body.cut(cyl((0, 0, -10), Z, 30, 20)).cut(cyl((90, 0, -10), Z, 14, 20))
    return body.cut(box(28, 72, -4, 4, 3, 6)).cut(box(28, 72, -4, 4, -6, -3))


@part("advanced-crankshaft-throw")
def crankshaft_throw():
    def web(x):
        return cq.Workplane("YZ", origin=(x, 0, 10)).slot2D(52, 32, 90).extrude(10)

    body = (
        cyl((0, 0, 0), X, 20, 25)
        .union(web(25))
        .union(cyl((35, 0, 20), X, 16, 18))
        .union(web(53))
        .union(cyl((63, 0, 0), X, 20, 25))
    )
    return body.cut(cyl((25, 0, 20), X, 6, 38))


@part("advanced-geneva-wheel")
def geneva_wheel():
    body = cq.Workplane().circle(30).extrude(6)
    slot = box(14, 40, -2.5, 2.5, 0, 6).union(cyl((14, 0, 0), Z, 5, 6))
    arc = cyl((30 / math.cos(math.radians(30)), 0, 0), Z, 28, 6)
    for i in range(6):
        body = body.cut(slot.rotate((0, 0, 0), Z, 60 * i))
        body = body.cut(arc.rotate((0, 0, 0), Z, 60 * i + 30))
    return body.union(cyl((0, 0, 0), Z, 20, 12)).cut(cyl((0, 0, 0), Z, 10, 12))


@part("advanced-journal-assembly")
def journal_assembly():
    bushing = cyl((0, 0, 0), Z, 32, 3).union(cyl((0, 0, 0), Z, 24, 20))
    bushing = bushing.cut(cyl((0, 0, 0), Z, 16.10, 20))
    bushing = bushing.cut(cyl((0, 0, 12), X, 3, 20))  # oil hole, +X wall only
    pin = cyl((0, 0, -10), Z, 16.00, 40).faces("<Z or >Z").edges().chamfer(1)
    return cq.Assembly(name="journal").add(bushing, name="bushing").add(pin, name="pin")


@part("advanced-pipe-elbow")
def pipe_elbow():
    centreline = cq.Workplane("XZ").moveTo(0, 0).lineTo(0, 20).radiusArc((50, 70), 50).lineTo(70, 70)
    body = cq.Workplane().circle(17).circle(14).sweep(centreline)
    for start, direction in (((0, 0, 0), Z), ((62, 0, 70), X)):
        # The flange ring starts inside the pipe wall, so the bore stays clear.
        body = body.union(cyl(start, direction, 70, 8).cut(cyl(start, direction, 31, 8)))
    offset = 26 * math.cos(math.radians(45))
    for a in (-offset, offset):
        for b in (-offset, offset):
            body = body.cut(cyl((a, b, 0), Z, 9, 8)).cut(cyl((62, a, 70 + b), X, 9, 8))
    return body


@part("advanced-ported-manifold")
def ported_manifold():
    body = box(0, 80, 0, 50, 0, 40).cut(cyl((0, 25, 20), X, 12, 70))
    for x in (20, 40, 60):
        body = body.cut(cyl((x, 25, 20), Z, 8, 20)).cut(cyl((x, 25, 38), Z, 14, 2))
    body = body.cut(cyl((30, 0, 20), Y, 10, 25))
    for x in (7, 73):
        for y in (7, 43):
            body = body.cut(cyl((x, y, 0), Z, 6.5, 40))
    return body


@part("advanced-square-hopper")
def square_hopper():
    def column(spout, collar):
        """Spout, taper and collar as one solid, for the outside or the inside."""
        taper = (
            cq.Workplane(origin=(0, 0, 20))
            .rect(spout, spout)
            .workplane(offset=80)
            .rect(collar, collar)
            .loft(ruled=True)
        )
        return (
            cq.Workplane()
            .rect(spout, spout)
            .extrude(20)
            .union(taper)
            .union(cq.Workplane(origin=(0, 0, 100)).rect(collar, collar).extrude(10))
        )

    flange = (
        cq.Workplane(origin=(0, 0, 106))
        .rect(150, 150)
        .extrude(4)
        .faces(">Z")
        .workplane()
        .rect(134, 134, forConstruction=True)
        .vertices()
        .hole(7)
    )
    return column(40, 120).union(flange).cut(column(36, 116))


@part("advanced-vee-pulley")
def vee_pulley():
    floor = 6.5 - 11 * math.tan(math.radians(19))  # half width of the groove floor
    upper = [(40, 6.5), (40, 10), (26, 10), (26, 3), (15, 3), (15, 14), (0, 14)]
    outline = [(r, -z) for r, z in reversed(upper)] + [(29, -floor), (29, floor)] + upper
    body = cq.Workplane("XZ").polyline(outline).close().revolve(360, (0, 0, 0), (0, 1, 0))
    body = body.cut(cyl((0, 0, -14), Z, 14, 28)).cut(box(0, 9.3, -2.5, 2.5, -14, 14))
    return body.cut(cq.Workplane(origin=(0, 0, -3)).polarArray(20.5, 0, 360, 4).circle(4).extrude(6))


def main():
    parser = argparse.ArgumentParser(description="Build the 24 benchmark parts as STEP files.")
    parser.add_argument("output", type=Path, help="folder for the STEP files")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    for task_id, build in PARTS.items():
        model = build()
        path = str(output / f"{task_id}.step")
        if isinstance(model, cq.Assembly):
            model.export(path)
        else:
            solids = model.solids().vals()
            if len(solids) != 1 or not solids[0].isValid():
                raise RuntimeError(f"{task_id}: expected one valid solid")
            cq.exporters.export(cq.Workplane(obj=solids[0]), path)
        print(f"wrote {task_id}.step")


if __name__ == "__main__":
    main()
