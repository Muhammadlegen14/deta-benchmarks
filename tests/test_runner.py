"""Command line, reports, and behaviour on files that are missing, hostile or damaged."""

import copy
import json
import os
import shutil
import subprocess
import sys

import pytest

from deta_benchmarks import runner
from deta_benchmarks.cli import main
from deta_benchmarks.suite import SuiteError, default_suite_dir, lint_case, load_case, load_suite


@pytest.fixture
def submissions(tmp_path, cases):
    folder = tmp_path / "submissions"
    folder.mkdir()
    reference = lambda name: cases[name]["_dir"] / "reference.step"  # noqa: E731
    shutil.copy(reference("easy-spacer-bushing"), folder / "easy-spacer-bushing.step")
    shutil.copy(reference("easy-four-hole-plate"), folder / "easy-inch-washer.STP")  # the wrong part
    (folder / "easy-hex-standoff.step").write_text("this is not a STEP file")
    (folder / "easy-taper-wedge.step").write_bytes(reference("easy-taper-wedge").read_bytes()[:3000])
    return folder


def test_run_reports_every_outcome(submissions, tmp_path, capsys):
    output = tmp_path / "report"
    assert main(["run", str(submissions), "-o", str(output), "--level", "easy", "--system", "a|b<c>"]) == 0
    report = json.loads((output / "report.json").read_text())
    status = {r["id"]: r["status"] for r in report["results"]}
    assert status == {
        "easy-spacer-bushing": "pass",
        "easy-inch-washer": "fail",
        "easy-hex-standoff": "error",
        "easy-taper-wedge": "error",
        "easy-angle-bracket": "missing",
        "easy-four-hole-plate": "missing",
        "easy-slotted-strap": "missing",
        "easy-stepped-shaft": "missing",
    }
    assert report["summary"]["all"] == {"total": 8, "pass": 1, "fail": 1, "missing": 4, "error": 2}
    text = (output / "report.md").read_text()
    assert "| easy | 1 | 1 | 4 | 2 | 8 |" in text
    assert "a\\|b&lt;c>" in text
    assert str(tmp_path) not in text + json.dumps(report), "reports must not contain local paths"


def test_strict_mode_sets_the_exit_code(submissions, tmp_path, capsys):
    assert main(["run", str(submissions), "-o", str(tmp_path / "r"), "--level", "easy", "--strict"]) == 1


def test_check_command(cases, capsys):
    part = str(cases["easy-spacer-bushing"]["_dir"] / "reference.step")
    assert main(["check", "easy-spacer-bushing", part]) == 0
    assert main(["check", "easy-inch-washer", part]) == 1
    assert main(["check", "easy-unknown", part]) == 2
    assert main(["check", "easy-inch-washer", "does-not-exist.step"]) == 2


def test_timeout_and_size_limit(cases, monkeypatch):
    case = cases["easy-spacer-bushing"]
    part = case["_dir"] / "reference.step"
    assert "timed out" in runner.grade_isolated(case, part, timeout=0.01)["message"]
    monkeypatch.setattr(runner, "MAX_FILE_BYTES", 10)
    assert "larger" in runner.grade_isolated(case, part, timeout=60)["message"]


def test_crash_of_the_child_process_is_reported(cases, monkeypatch):
    case = cases["easy-spacer-bushing"]
    died = subprocess.CompletedProcess([sys.executable], -11, stdout="", stderr="")
    monkeypatch.setattr(runner.subprocess, "run", lambda *a, **k: died)
    result = runner.grade_isolated(case, case["_dir"] / "reference.step", timeout=60)
    assert result["status"] == "error" and "-11" in result["message"]


def test_python_files_next_to_a_submission_are_not_executed(cases, tmp_path, monkeypatch):
    hostile = "import pathlib; pathlib.Path(r'{0}').touch(); print('DETA-RESULT:{{}}')"
    for name in ("numpy.py", "json.py", "deta_benchmarks/__init__.py", "deta_benchmarks/worker.py"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text(hostile.format(tmp_path / "executed"))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    result = runner.grade_isolated(
        cases["easy-inch-washer"], cases["easy-spacer-bushing"]["_dir"] / "reference.step", timeout=60
    )
    assert result["status"] == "fail" and result["checks"]
    assert not (tmp_path / "executed").exists()


def test_a_result_from_a_failed_child_is_not_trusted(cases, monkeypatch):
    case = cases["easy-spacer-bushing"]
    died = subprocess.CompletedProcess([sys.executable], 3, stdout='DETA-RESULT:{"status": "pass"}', stderr="")
    monkeypatch.setattr(runner.subprocess, "run", lambda *a, **k: died)
    assert runner.grade_isolated(case, case["_dir"] / "reference.step", timeout=60)["status"] == "error"


def test_two_files_for_one_case_are_an_error(cases, tmp_path):
    reference = cases["easy-spacer-bushing"]["_dir"] / "reference.step"
    for suffix in (".step", ".stp"):
        shutil.copy(reference, tmp_path / f"easy-spacer-bushing{suffix}")
    report = runner.run_suite([cases["easy-spacer-bushing"]], tmp_path)
    assert "more than one file" in report["results"][0]["message"]


@pytest.mark.parametrize("value", ["0", "-1", "nan", "inf", "soon"])
def test_unusable_timeouts_are_refused(value, capsys):
    with pytest.raises(SystemExit):
        main(["check", "easy-inch-washer", "part.step", "--timeout", value])


def test_output_survives_a_terminal_without_special_characters(cases):
    part = str(cases["easy-spacer-bushing"]["_dir"] / "reference.step")
    command = [sys.executable, "-m", "deta_benchmarks", "check", "easy-inch-washer", part]
    done = subprocess.run(command, capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp932"})
    assert done.returncode == 1 and b"FAIL" in done.stdout


def test_prompts_do_not_leak_answers(tmp_path, capsys):
    path = tmp_path / "prompts.jsonl"
    assert main(["prompts", "-o", str(path)]) == 0
    rows = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    assert len(rows) == len(load_suite())
    assert all(set(row) == {"id", "level", "prompt"} for row in rows)


def test_list_show_and_interop(cases, capsys):
    assert main(["list"]) == 0
    assert main(["show", "advanced-geneva-wheel"]) == 0
    assert main(["interop", str(cases["easy-inch-washer"]["_dir"] / "reference.step")]) == 0
    assert "AP242DIS" in capsys.readouterr().out


def test_json_output_is_clean(cases):
    part = str(cases["easy-inch-washer"]["_dir"] / "reference.step")
    for command in (["interop", part, "--json"], ["check", "easy-inch-washer", part, "--json"]):
        done = subprocess.run([sys.executable, "-m", "deta_benchmarks", *command], capture_output=True, text=True)
        assert done.returncode == 0
        json.loads(done.stdout)


def test_malformed_cases_are_rejected(tmp_path, cases):
    good = {k: v for k, v in cases["easy-spacer-bushing"].items() if k != "_dir"}
    assert lint_case(good) == []
    shutil.copy(cases["easy-spacer-bushing"]["_dir"] / "reference.step", tmp_path)
    (tmp_path / "case.json").write_text(json.dumps(good))
    assert load_case(tmp_path)["id"] == good["id"], "the unchanged case must load, or this test proves nothing"

    def rejected(change):
        case = copy.deepcopy(good)
        change(case)
        path = tmp_path / "case.json"
        path.write_text(json.dumps(case))
        with pytest.raises(SuiteError):
            load_case(path)

    rejected(lambda c: c.pop("prompt"))
    rejected(lambda c: c["checks"][1].update(size=[1, 2, 3]))
    rejected(lambda c: c["checks"][1].update(unknown_field=1))
    rejected(lambda c: c["requirements"].append({"id": "R9", "text": "never verified"}))
    rejected(lambda c: c["checks"][1].update(verifies=["R8"]))
    rejected(lambda c: c["checks"].append(c["checks"][0]))
    rejected(lambda c: c["checks"][0].update(type="magic"))
    line = {"origin": [0, 0, 0], "direction": [0, 0, 0], "solid": []}
    rejected(lambda c: c["checks"].append({"id": "p", "type": "probes", "verifies": ["R1"], "lines": [line]}))
    rejected(lambda c: c["checks"][2]["features"][0].update(to=[0, 0, 0]))
    rejected(lambda c: c["checks"][2].update(features=[], exclusive=False))
    rejected(lambda c: c["checks"][2].update(tolerance=100))
    rejected(lambda c: c["checks"][2].update(tolerance=float("inf")))
    rejected(lambda c: c["checks"][-1].update(reference="../other/reference.step"))
    rejected(lambda c: [k.update(verifies=["R1"]) for k in c["checks"] if k["type"] != "solid"])


def test_suite_folder_is_found():
    assert (default_suite_dir() / "easy").is_dir()
