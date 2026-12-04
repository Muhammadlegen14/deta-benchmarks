"""Grading submissions, one isolated process per file."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib import metadata
from pathlib import Path

from . import __version__
from .suite import LEVELS

STATUSES = ("pass", "fail", "missing", "error")
MAX_FILE_BYTES = 100 * 1024 * 1024
STEP_SUFFIXES = (".step", ".stp")


def grade(case: dict, step_path: str | Path) -> dict:
    """Grade one STEP file in this process."""
    from .checks import evaluate
    from .geometry import Model, StepReadError

    try:
        model = Model.from_step(step_path)
        outcomes, pose = evaluate(model, case)
    except (StepReadError, ValueError) as error:
        return {"status": "error", "message": str(error), "checks": []}
    passed = sum(o.passed for o in outcomes)
    return {
        "status": "pass" if passed == len(outcomes) else "fail",
        "message": "",
        "checks_passed": passed,
        "checks_total": len(outcomes),
        "checks": [o.to_dict() for o in outcomes],
        "pose": pose,
    }


def find_submissions(directory: Path, case_id: str) -> list[Path]:
    return [
        entry
        for entry in sorted(directory.iterdir())
        if entry.is_file() and entry.stem == case_id and entry.suffix.lower() in STEP_SUFFIXES
    ]


#: Starts the child without the current folder or environment settings on its import path, so that
#: Python files lying next to a submission are never executed.
BOOTSTRAP = "import sys, json; sys.path[:] = json.loads(sys.argv[1]); from deta_benchmarks.worker import main; main()"


def _import_path() -> list[str]:
    package_root = str(Path(__file__).resolve().parents[1])
    here = Path.cwd().resolve()
    return [package_root, *(p for p in sys.path if p and Path(p).resolve() != here and p != package_root)]


def grade_isolated(case: dict, step_path: Path, timeout: float) -> dict:
    """Grade in a child process, so a crash or hang in the CAD kernel affects one case only."""
    if step_path.stat().st_size > MAX_FILE_BYTES:
        return {"status": "error", "message": "the file is larger than 100 MB", "checks": []}
    job = {"case": {**case, "_dir": str(case["_dir"])}, "step": str(step_path.resolve())}
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-c", BOOTSTRAP, json.dumps(_import_path())],
            input=json.dumps(job),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": f"timed out after {timeout:g} s", "checks": []}
    marker = "DETA-RESULT:"
    for line in reversed(done.stdout.splitlines() if done.returncode == 0 else []):
        if line.startswith(marker):
            return json.loads(line[len(marker) :])
    return {"status": "error", "message": f"the grader stopped with exit code {done.returncode}", "checks": []}


def environment() -> dict:
    versions = {}
    for package in ("cadquery-ocp", "numpy"):
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = None
    return {
        "deta_benchmarks": __version__,
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        **versions,
    }


def suite_digest(cases: list[dict]) -> str:
    """Identifies the exact benchmark content a result was produced with."""
    content = [{k: v for k, v in case.items() if k != "_dir"} for case in cases]
    content += [hashlib.sha256((case["_dir"] / "reference.step").read_bytes()).hexdigest() for case in cases]
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


def run_suite(
    cases: list[dict], submissions: Path, system: str = "unnamed", jobs: int = 2, timeout: float = 120
) -> dict:
    def one(case: dict) -> dict:
        record = {"id": case["id"], "title": case["title"], "level": case["level"]}
        paths = find_submissions(submissions, case["id"])
        if not paths:
            return {**record, "status": "missing", "message": "no STEP file", "checks": []}
        if len(paths) > 1:
            names = ", ".join(p.name for p in paths)
            return {**record, "status": "error", "message": f"more than one file: {names}", "checks": []}
        digest = hashlib.sha256()
        with paths[0].open("rb") as file:
            while block := file.read(1 << 20):
                digest.update(block)
        result = grade_isolated(case, paths[0], timeout)
        return {**record, "file": paths[0].name, "sha256": digest.hexdigest(), **result}

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        results = list(pool.map(one, cases))
    return {
        "report_version": 1,
        "system": system,
        "suite_sha256": suite_digest(cases),
        "environment": environment(),
        "summary": summarise(results),
        "results": results,
    }


def summarise(results: list[dict]) -> dict:
    def counts(items: list[dict]) -> dict:
        return {"total": len(items), **{s: sum(r["status"] == s for r in items) for s in STATUSES}}

    return {
        "all": counts(results),
        **{level: counts([r for r in results if r["level"] == level]) for level in LEVELS},
    }


def _cell(text: str) -> str:
    """Text from a submission or a case, made safe for a Markdown table."""
    text = " ".join(str(text).split()).replace("\\", "\\\\")
    return text.replace("|", "\\|").replace("<", "&lt;")


def markdown(report: dict) -> str:
    lines = [
        f"# Benchmark report: {_cell(report['system'])}",
        "",
        "A case passes only when every check passes. Missing files and unreadable files count against the total.",
        "",
        "| Level | Passed | Failed | Missing | Error | Total |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, c in report["summary"].items():
        if c["total"]:
            lines.append(f"| {name} | {c['pass']} | {c['fail']} | {c['missing']} | {c['error']} | {c['total']} |")
    lines += ["", "| Case | Result | Checks | Notes |", "| --- | --- | ---: | --- |"]
    for r in report["results"]:
        failed = [f"`{c['id']}`: {c['message']}" for c in r["checks"] if not c["passed"]]
        notes = _cell("; ".join(failed) or r["message"])
        checks = f"{r['checks_passed']}/{r['checks_total']}" if r["checks"] else "–"
        lines.append(f"| {r['id']} | {r['status']} | {checks} | {notes} |")
    env = ", ".join(f"{k} {v}" for k, v in report["environment"].items())
    lines += ["", f"Suite `{report['suite_sha256'][:16]}`. {env}.", ""]
    return "\n".join(lines)
