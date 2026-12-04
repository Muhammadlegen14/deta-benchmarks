"""Benchmark checks: compare measurements of a submission with a case specification.

Each check returns an :class:`Outcome`. A check never raises for a wrong part, only for a
malformed specification, so one failure never hides the result of another check.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from itertools import permutations
from pathlib import Path
from typing import Any

import numpy as np

from .geometry import Boundary, Model, Round, read_step, volume

#: Default numerical tolerances. They absorb kernel and translator noise; they are not
#: manufacturing tolerances. See docs/methodology.md for how they were chosen.
DEFAULT_TOLERANCES = {
    "length_mm": 0.01,
    "position_mm": 0.01,
    "relative": 0.001,
    "surface_mm": 0.02,
}

#: A round feature must cover at least this fraction of a turn to count as a full hole or boss.
FULL_COVERAGE = 0.9


@dataclass
class Outcome:
    id: str
    type: str
    passed: bool
    message: str
    measured: Any = None
    expected: Any = None
    verifies: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _round(value: Any, digits: int = 5) -> Any:
    if isinstance(value, (list, tuple, np.ndarray)):
        return [_round(v, digits) for v in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), digits) + 0.0
    return value


def _close(a: float, b: float, tolerance: float) -> bool:
    # The tiny allowance keeps a value exactly on the limit from failing on rounding noise.
    return abs(a - b) <= tolerance + 1e-9


def check_solid(model: Model, spec: dict, tol: dict):
    problems = []
    found = len(model.solids)
    if found != spec["count"]:
        problems.append(f"expected {spec['count']} solid(s), found {found}")
    if model.stray_count:
        problems.append(f"{model.stray_count} loose face(s) or edge(s) outside any solid")
    if not model.is_valid:
        problems.append("the boundary representation is not valid")
    if found and not model.is_closed:
        problems.append("the boundary is not closed")
    if any(volume(solid) <= 0 for solid in model.solids):
        problems.append("a solid has no positive volume")
    return not problems, "; ".join(problems) or "valid closed geometry", {"solids": found}, {"solids": spec["count"]}


def check_size(model: Model, spec: dict, tol: dict):
    low, high = model.bounds
    measured = high - low
    limit = spec.get("tolerance", tol["length_mm"])
    wrong = [
        f"{axis}: {m:.4f} instead of {e:.4f}"
        for axis, m, e in zip("XYZ", measured, spec["size"])
        if not _close(m, e, limit)
    ]
    return not wrong, "; ".join(wrong) or f"within {limit} mm", _round(measured), spec["size"]


def check_volume(model: Model, spec: dict, tol: dict):
    limit = spec.get("relative_tolerance", tol["relative"])
    if "bodies" in spec:
        measured = [volume(solid) for solid in model.solids]
        expected = spec["bodies"]
    else:
        measured, expected = [model.volume], [spec["value"]]
    if len(measured) != len(expected):
        return False, f"expected {len(expected)} bodies, found {len(measured)}", _round(measured, 3), expected
    errors = [(m - e) / e for m, e in zip(measured, expected)]
    ok = all(abs(e) <= limit + 1e-12 for e in errors)
    text = ", ".join(f"{100 * e:+.4f}%" for e in errors)
    return ok, f"error {text} (limit {100 * limit:g}%)", _round(measured, 3), expected


def _matches(found: Round, want: dict, length: float, position: float) -> bool:
    low, high = want.get("coverage", [FULL_COVERAGE, 1.0])
    if not low <= found.coverage <= high:
        return False
    d_from = want.get("diameter", want.get("diameter_from"))
    d_to = want.get("diameter", want.get("diameter_to"))
    start, end = np.array(found.start), np.array(found.end)
    a, b = np.array(want["from"], float), np.array(want["to"], float)
    for p, q, dp, dq in ((start, end, found.d_start, found.d_end), (end, start, found.d_end, found.d_start)):
        if not (_close(dp, d_from, length) and _close(dq, d_to, length)):
            continue
        if want.get("open_ended"):
            # The ends are cut by other geometry: compare the axis line only.
            axis = (b - a) / np.linalg.norm(b - a)
            offsets = [np.linalg.norm(np.cross(point - a, axis)) for point in (p, q)]
            if max(offsets) <= position and (np.linalg.norm(q - p) > 0):
                return True
        elif np.linalg.norm(p - a) <= position + 1e-9 and np.linalg.norm(q - b) <= position + 1e-9:
            return True
    return False


def _describe(item: Round) -> dict:
    return {
        "kind": item.kind,
        "diameter": _round([item.d_start, item.d_end], 4),
        "from": _round(item.start, 4),
        "to": _round(item.end, 4),
        "coverage": _round(item.coverage, 3),
    }


def check_rounds(model: Model, spec: dict, tol: dict):
    """Match the cylindrical and conical features of one kind, one to one."""
    length = spec.get("tolerance", tol["length_mm"])
    position = spec.get("position_tolerance", tol["position_mm"])
    candidates = [r for r in model.rounds if r.kind == spec["kind"]]
    used: set[int] = set()
    missing = []
    for want in spec["features"]:
        for index, found in enumerate(candidates):
            if index not in used and _matches(found, want, length, position):
                used.add(index)
                break
        else:
            size = want.get("diameter", f"{want.get('diameter_from')} to {want.get('diameter_to')}")
            missing.append(f"no Ø{size} {spec['kind']} from {want['from']} to {want['to']}")
    extra = []
    if spec.get("exclusive", True):
        extra = [
            f"unexpected Ø{r.d_start:.3f} {r.kind} at {_round(r.start, 3)}"
            for i, r in enumerate(candidates)
            if i not in used and r.coverage >= FULL_COVERAGE
        ]
    problems = missing + extra
    message = "; ".join(problems) or f"all {len(spec['features'])} {spec['kind']} feature(s) found"
    return not problems, message, [_describe(r) for r in candidates], spec["features"]


def check_probes(model: Model, spec: dict, tol: dict):
    """Compare material intervals along straight lines: wall thickness, depth, spacing."""
    limit = spec.get("tolerance", tol["length_mm"])
    measured, problems = [], []
    for number, line in enumerate(spec["lines"], 1):
        found = model.material_along(line["origin"], line["direction"])
        measured.append(_round(found, 4))
        want = line["solid"]
        same = len(found) == len(want) and all(
            _close(f[0], w[0], limit) and _close(f[1], w[1], limit) for f, w in zip(found, want)
        )
        if not same:
            problems.append(f"line {number}: material at {_round(found, 3)} instead of {want}")
    return not problems, "; ".join(problems) or "all lines match", measured, [line["solid"] for line in spec["lines"]]


def check_section(model: Model, spec: dict, tol: dict):
    limit = spec.get("relative_tolerance", tol["relative"])
    measured = model.section_area(spec["origin"], spec["normal"])
    error = (measured - spec["area"]) / spec["area"]
    message = f"error {100 * error:+.4f}% (limit {100 * limit:g}%)"
    return abs(error) <= limit + 1e-12, message, _round(measured, 4), spec["area"]


def check_gap(model: Model, spec: dict, tol: dict):
    if len(model.solids) != 2:
        return False, f"expected 2 bodies, found {len(model.solids)}", None, spec["distance"]
    limit = spec.get("tolerance", tol["length_mm"])
    measured = model.gap(0, 1)
    ok = measured > 0 and _close(measured, spec["distance"], limit)
    message = f"gap {measured:.4f} mm, expected {spec['distance']} ± {limit}"
    return ok, message, _round(measured), spec["distance"]


@lru_cache(maxsize=4)
def _reference(path: str) -> Boundary:
    return Boundary(read_step(path))


def check_surface(model: Model, spec: dict, tol: dict):
    """Compare the whole boundary with the reference part, in both directions.

    The submission must not have surface where the reference has none, and it must not lack
    surface that the reference has. This catches what the feature checks do not look at:
    rounded corners, small extra features, and features moved without a change of volume.
    """
    limit = spec.get("tolerance", tol["surface_mm"])
    reference = _reference(spec["reference"])
    extra, extra_at = model.boundary.farthest_from(reference)
    lacking, lacking_at = reference.farthest_from(model.boundary)
    worst, where = (extra, extra_at) if extra >= lacking else (lacking, lacking_at)
    measured = {"added_mm": _round(extra), "missing_mm": _round(lacking)}
    message = f"largest deviation {worst:.4f} mm (limit {limit:g})"
    if worst > limit:
        message += f" near {_round(where, 2)}"
    return worst <= limit, message, measured, {"limit_mm": limit}


CHECKS: dict[str, Callable] = {
    "solid": check_solid,
    "size": check_size,
    "volume": check_volume,
    "rounds": check_rounds,
    "probes": check_probes,
    "section": check_section,
    "gap": check_gap,
    "surface": check_surface,
}


def run_check(model: Model, spec: dict, tolerances: dict) -> Outcome:
    common = {"id": spec["id"], "type": spec["type"], "verifies": spec["verifies"]}
    try:
        passed, message, measured, expected = CHECKS[spec["type"]](model, spec, tolerances)
    except Exception as error:  # a kernel failure on this geometry is a failed check
        return Outcome(passed=False, message=f"could not be measured: {type(error).__name__}: {error}", **common)
    return Outcome(passed=bool(passed), message=message, measured=measured, expected=expected, **common)


def axis_rotations() -> list[np.ndarray]:
    """The 24 proper rotations that map the coordinate axes onto each other.

    Mirror images are deliberately excluded: a mirrored part is a different part.
    The identity comes first, so a part already in the documented frame wins ties.
    """
    result = []
    for order in permutations(range(3)):
        for signs in np.ndindex(2, 2, 2):
            matrix = np.zeros((3, 3))
            for row, (column, sign) in enumerate(zip(order, signs)):
                matrix[row, column] = -1.0 if sign else 1.0
            if np.linalg.det(matrix) > 0:
                result.append(matrix)
    return result


def _with_reference(spec: dict, case: dict) -> dict:
    """Surface checks name a file next to ``case.json``; resolve it to a full path."""
    if spec["type"] != "surface":
        return spec
    return {**spec, "reference": str(Path(case["_dir"], spec["reference"]).resolve())}


def evaluate(model: Model, case: dict) -> tuple[list[Outcome], dict]:
    """Grade a submission in the axis-aligned pose that suits it best.

    The submission's bounding-box centre is moved to the centre of the documented
    frame. Every one of the 24 axis-aligned orientations whose overall size agrees best
    with the specification is tried, and the first one to pass every check is used.
    If none passes, the orientation with the most passed checks is reported.
    """
    tolerances = {**DEFAULT_TOLERANCES, **case.get("tolerances", {})}
    frame_low, frame_high = (np.array(v, float) for v in (case["frame"]["min"], case["frame"]["max"]))
    target_size, target_centre = frame_high - frame_low, (frame_high + frame_low) / 2
    low, high = model.bounds
    size, centre = high - low, (high + low) / 2
    # The surface check is the slowest, so it only runs in orientations that are otherwise the best.
    quick = [c for c in case["checks"] if c["type"] != "surface"]
    slow = [_with_reference(c, case) for c in case["checks"] if c["type"] == "surface"]

    ranked = []
    for rotation in axis_rotations():
        mismatch = float(np.abs(np.abs(rotation) @ size - target_size).sum())
        ranked.append((mismatch, rotation))
    best_mismatch = min(m for m, _ in ranked)
    candidates = [r for m, r in ranked if m <= best_mismatch + tolerances["length_mm"]]

    best: tuple[int, dict[str, Outcome], np.ndarray, np.ndarray] | None = None
    for rotation in candidates:
        translation = target_centre - rotation @ centre
        posed = model.posed(rotation, translation)
        found = {spec["id"]: run_check(posed, spec, tolerances) for spec in quick}
        score = sum(o.passed for o in found.values())
        if best is None or score == len(quick) or score > best[0]:
            found.update((spec["id"], run_check(posed, spec, tolerances)) for spec in slow)
            score = sum(o.passed for o in found.values())
        if best is None or score > best[0]:
            best = (score, found, rotation, translation)
        if score == len(case["checks"]):
            break
    _, found, rotation, translation = best
    outcomes = [found[spec["id"]] for spec in case["checks"]]
    pose = {
        "rotation": rotation.astype(int).tolist(),
        "translation": _round(translation, 6),
        "orientations_considered": len(candidates),
    }
    return outcomes, pose
