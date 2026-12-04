"""Every published case must be internally consistent, solvable and discriminating."""

import pytest
from OCP.BRep import BRep_Builder
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopoDS import TopoDS_Compound

from deta_benchmarks.checks import evaluate
from deta_benchmarks.geometry import Model, volume
from deta_benchmarks.stepio import read_header, round_trips
from reference_models import models
from tests.analytic import SECTIONS, VOLUMES
from tests.variants import EQUIVALENT


def failures(shape, case):
    outcomes, _ = evaluate(Model(shape), case)
    return {o.id: o.message for o in outcomes if not o.passed}


def compound(*shapes):
    builder, result = BRep_Builder(), TopoDS_Compound()
    builder.MakeCompound(result)
    for shape in shapes:
        builder.Add(result, shape)
    return result


def hand_volumes(case):
    functions = VOLUMES[case["id"]]
    return [f() for f in (functions if isinstance(functions, tuple) else (functions,))]


def test_specified_volume_matches_hand_calculation(case):
    check = next(c for c in case["checks"] if c["type"] == "volume")
    specified = check.get("bodies", [check.get("value")])
    assert specified == pytest.approx(hand_volumes(case), rel=1e-6)


def test_specified_sections_match_hand_calculation(case):
    for check in case["checks"]:
        if check["type"] == "section":
            assert check["area"] == pytest.approx(SECTIONS[case["id"], check["id"]](), rel=1e-6)


def test_stored_reference_passes_and_matches_hand_calculation(case):
    model = Model.from_step(case["_dir"] / "reference.step")
    outcomes, pose = evaluate(model, case)
    assert [o for o in outcomes if not o.passed] == []
    assert pose["rotation"] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "references are stored in the documented frame"
    assert [volume(s) for s in model.solids] == pytest.approx(hand_volumes(case), rel=1e-6)


def test_stored_reference_matches_its_model(case):
    stored, built = Model.from_step(case["_dir"] / "reference.step"), Model(models.shape_of(models.build(case["id"])))
    assert stored.volume == pytest.approx(built.volume, rel=1e-7)
    assert stored.surface_area == pytest.approx(built.surface_area, rel=1e-7)
    assert stored.face_count == built.face_count


@pytest.mark.parametrize("form", EQUIVALENT)
def test_equivalent_forms_of_a_correct_part_pass(case, form, tmp_path):
    shape = EQUIVALENT[form](models.shape_of(models.build(case["id"])), tmp_path)
    assert BRepCheck_Analyzer(shape, True).IsValid(), "the test itself must supply a valid solid"
    assert failures(shape, case) == {}


def test_wrong_parts_fail_and_every_check_catches_one(case):
    caught = set()
    for name in models.WRONG[case["id"]]:
        failed = failures(models.shape_of(models.build_wrong(case["id"], name)), case)
        assert failed, f"the grader accepted: {name}"
        caught |= set(failed)
    # Solid validity is exercised by broken geometry in test_checks.py.
    expected = {c["id"] for c in case["checks"] if c["type"] != "solid"}
    assert expected - caught == set(), "no wrong variant makes these checks fail"


def test_one_slightly_softened_edge_is_rejected(case):
    """The whole boundary is compared, so even a 0.1 mm edge break that nobody asked for is found."""
    part = models.build(case["id"])
    for edge in sorted(part.edges().vals(), key=lambda e: -e.Length()):
        for solid in part.solids().vals():
            try:
                soft = solid.chamfer(0.1, None, [edge])
            except Exception:  # noqa: S112  a seam, a smooth edge, or an edge of the other body
                continue
            if soft.isValid() and abs(soft.Volume() - solid.Volume()) > 1e-4:
                others = [s.wrapped for s in part.solids().vals() if not s.isSame(solid)]
                shape = compound(soft.wrapped, *others) if others else soft.wrapped
                assert "whole-surface" in failures(shape, case)
                return
    pytest.fail("no edge could be softened")


def test_reference_survives_exchange_round_trips(case):
    shape = Model.from_step(case["_dir"] / "reference.step").shape
    assert [r.route + ": " + r.message for r in round_trips(shape) if not r.passed] == []


def test_reference_header_names_no_person_or_machine(case):
    header = read_header(case["_dir"] / "reference.step")
    name, stamp, author, organisation, _, system, authorisation = header["file_name_strings"]
    assert (name, stamp, author, authorisation) == (case["id"], "2000-01-01T00:00:00", "", "")
    assert (organisation, system) == ("DETA Benchmarks", "deta-benchmarks")


def test_every_case_has_supporting_material(case):
    assert case["id"] in models.MODELS and case["id"] in models.WRONG and case["id"] in VOLUMES
    for name in ("SPEC.md", "reference.step", "preview.svg"):
        assert (case["_dir"] / name).stat().st_size > 0
