"""Loading and validating benchmark cases."""

from __future__ import annotations

import json
from importlib import resources
from pathlib import Path

import jsonschema

LEVELS = ("easy", "intermediate", "advanced")


class SuiteError(ValueError):
    """A benchmark case or suite is malformed."""


def schema() -> dict:
    text = resources.files("deta_benchmarks").joinpath("schema/case.schema.json").read_text("utf-8")
    return json.loads(text)


def default_suite_dir() -> Path:
    """The bundled cases: inside an installed wheel, or at the root of a source checkout."""
    packaged = Path(__file__).parent / "benchmarks"
    if packaged.is_dir():
        return packaged
    checkout = Path(__file__).resolve().parents[2] / "benchmarks"
    if checkout.is_dir():
        return checkout
    raise SuiteError("no benchmark cases found; pass --suite")


def lint_case(case: dict) -> list[str]:
    """Rules that a JSON schema cannot express."""
    problems = []
    requirement_ids = [r["id"] for r in case["requirements"]]
    check_ids = [c["id"] for c in case["checks"]]
    if len(set(requirement_ids)) != len(requirement_ids):
        problems.append("duplicate requirement ids")
    if len(set(check_ids)) != len(check_ids):
        problems.append("duplicate check ids")
    verified = {r for check in case["checks"] if check["type"] != "solid" for r in check["verifies"]}
    for unknown in sorted({r for check in case["checks"] for r in check["verifies"]} - set(requirement_ids)):
        problems.append(f"a check verifies unknown requirement {unknown}")
    for orphan in sorted(set(requirement_ids) - verified):
        problems.append(f"requirement {orphan} is not verified by any check that measures the part")
    if not case["id"].startswith(case["level"] + "-"):
        problems.append("the id must start with the level")
    low, high = case["frame"]["min"], case["frame"]["max"]
    if any(b <= a for a, b in zip(low, high)):
        problems.append("the frame must have positive size")
    for check in case["checks"]:
        if check["type"] == "size" and any(abs((b - a) - s) > 1e-3 for a, b, s in zip(low, high, check["size"])):
            problems.append("the size check disagrees with the frame")
        directions = [line["direction"] for line in check.get("lines", [])]
        if "normal" in check:
            directions.append(check["normal"])
        if any(not any(d) for d in directions):
            problems.append(f"{check['id']} has a direction of zero length")
        if check["type"] == "rounds" and not check["features"] and not check.get("exclusive", True):
            problems.append(f"{check['id']} can never fail")
        if any(f["from"] == f["to"] for f in check.get("features", [])):
            problems.append(f"{check['id']} has a feature of zero length")
    return problems


def _no_constant(name: str):
    raise SuiteError(f"{name} is not allowed as a number")


def load_case(path: str | Path) -> dict:
    path = Path(path)
    if path.is_dir():
        path = path / "case.json"
    try:
        case = json.loads(path.read_text("utf-8"), parse_constant=_no_constant)
        jsonschema.validate(case, schema())
    except (json.JSONDecodeError, SuiteError, jsonschema.ValidationError) as error:
        raise SuiteError(f"{path}: {getattr(error, 'message', error)}") from error
    problems = lint_case(case)
    if problems:
        raise SuiteError(f"{path}: " + "; ".join(problems))
    for check in case["checks"]:
        if check["type"] == "surface" and not (path.parent / check["reference"]).is_file():
            raise SuiteError(f"{path}: {check['reference']} is missing")
    case["_dir"] = path.parent
    return case


def load_suite(directory: str | Path | None = None) -> list[dict]:
    directory = Path(directory) if directory else default_suite_dir()
    cases = []
    for path in sorted(directory.glob("*/*/case.json")):
        case = load_case(path)
        if (path.parent.parent.name, path.parent.name) != (case["level"], case["id"]):
            raise SuiteError(f"{path}: folder names must match level and id")
        cases.append(case)
    if not cases:
        raise SuiteError(f"no cases found in {directory}")
    return sorted(cases, key=lambda c: (LEVELS.index(c["level"]), c["id"]))


def prompt_text(case: dict) -> str:
    """The exact text given to a system under test."""
    return case["prompt"].strip() + "\n\n" + OUTPUT_RULES


OUTPUT_RULES = (
    "Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given "
    "above describe how the features relate to each other. The finished part may be moved anywhere "
    "and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw "
    "threads. Add no features beyond those described, and leave edges sharp unless a rounding or "
    "chamfer is described."
)
