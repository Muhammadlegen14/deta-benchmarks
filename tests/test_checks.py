"""The grader itself: broken geometry, feature recognition and pose handling."""

import cadquery as cq
import numpy as np
import pytest
from OCP.BRep import BRep_Builder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopoDS import TopoDS_Compound

from deta_benchmarks import geometry
from deta_benchmarks.checks import axis_rotations, evaluate, run_check
from deta_benchmarks.geometry import Model, _canonical_axis
from reference_models import models

TOL = {"length_mm": 0.01, "position_mm": 0.01, "relative": 0.001}
SOLID = {"id": "single-solid", "type": "solid", "verifies": ["R1"], "count": 1}


def compound(*shapes):
    builder, result = BRep_Builder(), TopoDS_Compound()
    builder.MakeCompound(result)
    for shape in shapes:
        builder.Add(result, shape.wrapped)
    return result


def solid_message(shape):
    outcome = run_check(Model(shape), SOLID, TOL)
    return outcome.passed, outcome.message


def test_good_box_is_a_valid_solid():
    assert solid_message(cq.Solid.makeBox(1, 2, 3).wrapped)[0]


def test_open_shell_is_rejected():
    faces = cq.Solid.makeBox(1, 2, 3).Faces()[:5]
    assert not solid_message(compound(cq.Shell.makeShell(faces)))[0]


def test_solid_with_a_missing_face_is_rejected():
    shell = cq.Shell.makeShell(cq.Solid.makeBox(1, 2, 3).Faces()[:5])
    builder = BRep_Builder()
    from OCP.TopoDS import TopoDS_Solid

    solid = TopoDS_Solid()
    builder.MakeSolid(solid)
    builder.Add(solid, shell.wrapped)
    assert not solid_message(solid)[0]


def test_loose_construction_geometry_is_rejected():
    box, face = cq.Solid.makeBox(1, 2, 3), cq.Face.makePlane(5, 5)
    edge = cq.Edge.makeLine(cq.Vector(0, 0, 0), cq.Vector(9, 0, 0))
    assert "loose" in solid_message(compound(box, face))[1]
    assert "loose" in solid_message(compound(box, edge))[1]


def test_extra_body_is_rejected():
    assert (
        "found 2"
        in solid_message(compound(cq.Solid.makeBox(1, 1, 1), cq.Solid.makeSphere(1).moved(cq.Location((9, 9, 9)))))[1]
    )


def test_empty_shape_is_an_error_not_a_pass(cases):
    with pytest.raises(ValueError):
        evaluate(Model(compound()), cases["easy-spacer-bushing"])


def test_holes_bosses_and_coverage():
    part = cq.Workplane("XY").box(40, 20, 10).edges("|Z").fillet(3)
    part = part.cut(cq.Workplane("XY").circle(4).extrude(20, both=True))
    rounds = Model(part.val().wrapped).rounds
    full = [r for r in rounds if r.coverage > 0.9]
    corners = [r for r in rounds if r.coverage < 0.5]
    assert [(r.kind, round(r.d_start, 6)) for r in full] == [("hole", 8.0)]
    assert len(corners) == 4
    assert {(r.kind, round(r.d_start, 6), round(r.coverage, 2)) for r in corners} == {("boss", 6.0, 0.25)}


def test_coaxial_holes_with_a_gap_stay_separate():
    part = cq.Workplane("XY").box(10, 10, 30).cut(cq.Workplane("XY").box(20, 20, 10))
    part = part.cut(cq.Workplane("XY").circle(2).extrude(40, both=True))
    spans = sorted((round(r.start[2], 6), round(r.end[2], 6)) for r in Model(part.val().wrapped).rounds)
    assert spans == [(-15, -5), (5, 15)]


def test_skew_hole_is_located():
    direction = cq.Vector(1, 2, 3).normalized()
    drill = cq.Solid.makeCylinder(2, 200, cq.Vector(5, 6, 7) - direction * 100, direction)
    (found,) = Model(cq.Solid.makeBox(40, 40, 40).cut(drill).wrapped).rounds
    start, end = np.array(found.start), np.array(found.end)
    axis = (end - start) / np.linalg.norm(end - start)
    assert abs(axis @ np.array(direction.toTuple())) == pytest.approx(1)
    assert np.linalg.norm(np.cross(np.array([5, 6, 7]) - start, axis)) < 1e-6


def test_material_along_a_line_and_section_area():
    part = cq.Workplane("XY").box(20, 20, 20).faces(">Z").shell(-2)
    model = Model(part.val().wrapped)
    intervals = model.material_along([0, 0, 0], [1, 0, 0])
    assert np.array(intervals) == pytest.approx(np.array([[-10, -8], [8, 10]]))
    assert model.section_area([0, 0, 0], [0, 0, 1]) == pytest.approx(20 * 20 - 16 * 16)


def test_touching_or_overlapping_bodies_have_no_gap():
    a = cq.Solid.makeBox(2, 2, 2)
    spec = {"id": "gap", "type": "gap", "verifies": ["R1"], "distance": 0.005}
    for shift, passes in ((2.0, False), (1.0, False), (2.005, True), (2.1, False)):
        shape = compound(a, a.moved(cq.Location((shift, 0, 0))))
        assert run_check(Model(shape), spec, TOL).passed is passes, shift


def test_boundaries_are_compared_in_both_directions():
    plain, holed = (
        cq.Workplane("XY").box(20, 20, 10),
        cq.Workplane("XY").box(20, 20, 10).faces(">Z").workplane().hole(2),
    )
    a, b = Model(plain.val().wrapped).boundary, Model(holed.val().wrapped).boundary
    assert a.farthest_from(a)[0] < 1e-9
    assert b.farthest_from(a)[0] > 1, "the wall of the extra hole lies inside the plain block"


def test_a_closest_point_missed_by_the_kernel_is_corrected(monkeypatch):
    """The kernel's search can miss a face at the seam of its surface and report several millimetres."""

    class Missed(BRepExtrema_DistShapeShape):
        def Value(self):
            return 3.5

    monkeypatch.setattr(geometry, "BRepExtrema_DistShapeShape", Missed)
    part = Model(cq.Solid.makeCylinder(32, 7).cut(cq.Solid.makeBox(9, 9, 9)).wrapped).boundary
    assert part.farthest_from(part)[0] < 1e-3
    smaller = Model(cq.Solid.makeCylinder(31, 7).cut(cq.Solid.makeBox(9, 9, 9)).wrapped).boundary
    assert part.farthest_from(smaller)[0] >= 1, "a real deviation must stay visible"


def test_axes_that_differ_by_noise_get_the_same_sign():
    for noise in (2e-6, -2e-6):
        assert _canonical_axis(np.array([noise, 0.0, 1.0]))[2] > 0


def test_there_are_24_rotations_and_no_mirrors():
    rotations = axis_rotations()
    assert len({tuple(r.ravel()) for r in rotations}) == 24
    assert all(np.linalg.det(r) == pytest.approx(1) for r in rotations)
    assert (rotations[0] == np.eye(3)).all()


def test_all_24_orientations_of_a_handed_part_pass_and_mirrors_fail(cases):
    case, good = cases["easy-angle-bracket"], models.build("easy-angle-bracket")
    mirrored = Model(models.shape_of(good.mirror("XZ")))
    for rotation in axis_rotations():
        outcomes, _ = evaluate(Model(models.shape_of(good)).posed(rotation, np.array([3.0, -5.0, 7.0])), case)
        assert all(o.passed for o in outcomes)
        outcomes, _ = evaluate(mirrored.posed(rotation, np.zeros(3)), case)
        assert not all(o.passed for o in outcomes)


@pytest.mark.parametrize("offset, passes", [(0.009, True), (0.011, False)])
def test_length_tolerance_boundary(cases, offset, passes):
    outcomes, _ = evaluate(
        Model(models.shape_of(models.four_hole_plate(hole=5.5 + offset))), cases["easy-four-hole-plate"]
    )
    assert next(o for o in outcomes if o.id == "holes").passed is passes


def test_measurement_failure_is_a_failed_check():
    broken = {
        "id": "x",
        "type": "probes",
        "verifies": ["R1"],
        "lines": [{"origin": [0, 0, 0], "direction": [0, 0, 0], "solid": []}],
    }
    outcome = run_check(Model(cq.Solid.makeBox(1, 1, 1).wrapped), broken, TOL)
    assert not outcome.passed and "could not be measured" in outcome.message
