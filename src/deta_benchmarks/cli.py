"""Command line interface: ``deta-bench``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .runner import grade_isolated, markdown, run_suite
from .suite import LEVELS, SuiteError, load_suite, prompt_text


def _select(args) -> list[dict]:
    cases = load_suite(args.suite)
    if getattr(args, "level", None):
        cases = [c for c in cases if c["level"] == args.level]
    return cases


def _one(args) -> dict:
    for case in load_suite(args.suite):
        if case["id"] == args.case:
            return case
    raise SuiteError(f"unknown case {args.case}")


def cmd_list(args) -> int:
    for case in _select(args):
        print(f"{case['id']:<40} {case['domain']:<24} {case['title']}")
    return 0


def cmd_show(args) -> int:
    case = _one(args)
    print(f"{case['title']} ({case['id']})\n\n{prompt_text(case)}\n\nRequirements")
    for requirement in case["requirements"]:
        print(f"  {requirement['id']:<4} {requirement['text']}")
    return 0


def cmd_prompts(args) -> int:
    lines = [
        json.dumps({"id": c["id"], "level": c["level"], "prompt": prompt_text(c)}, ensure_ascii=False)
        for c in _select(args)
    ]
    text = "\n".join(lines) + "\n"
    if args.output:
        Path(args.output).write_text(text, "utf-8")
        print(f"wrote {len(lines)} prompts to {args.output}")
    else:
        sys.stdout.write(text)
    return 0


def cmd_check(args) -> int:
    case, path = _one(args), Path(args.step)
    if not path.is_file():
        raise SuiteError(f"no such file: {path}")
    result = grade_isolated(case, path, args.timeout)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for check in result["checks"]:
            print(f"{'PASS' if check['passed'] else 'FAIL'}  {check['id']:<20} {check['message']}")
        print(f"\n{case['id']}: {result['status'].upper()} {result['message']}".rstrip())
    return 0 if result["status"] == "pass" else 1


def cmd_run(args) -> int:
    submissions = Path(args.submissions)
    if not submissions.is_dir():
        raise SuiteError(f"no such folder: {submissions}")
    cases = _select(args)
    known = {c["id"] for c in load_suite(args.suite)}
    for entry in sorted(submissions.iterdir()):
        if entry.suffix.lower() in (".step", ".stp") and entry.stem not in known:
            print(f"warning: {entry.name} does not match any case id", file=sys.stderr)
    report = run_suite(cases, submissions, args.system, args.jobs, args.timeout)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", "utf-8")
    (output / "report.md").write_text(markdown(report), "utf-8")
    for result in report["results"]:
        print(f"{result['status'].upper():<8} {result['id']}")
    total = report["summary"]["all"]
    print(f"\n{total['pass']} of {total['total']} cases passed. Report: {output / 'report.md'}")
    return 1 if args.strict and total["pass"] < total["total"] else 0


def cmd_interop(args) -> int:
    from .geometry import StepReadError, read_step
    from .stepio import read_header, round_trips

    try:
        shape = read_step(args.step)
    except StepReadError as error:
        raise SuiteError(str(error)) from error
    results = round_trips(shape)
    if args.json:
        print(json.dumps({"header": read_header(args.step), "routes": [r.to_dict() for r in results]}, indent=2))
    else:
        for r in results:
            print(
                f"{'PASS' if r.passed else 'FAIL'}  {r.route:<22} volume {r.volume_error:.1e}  "
                f"area {r.area_error:.1e}  size {r.size_error_mm:.1e} mm  {r.message}".rstrip()
            )
    return 0 if all(r.passed for r in results) else 1


def _seconds(text: str) -> float:
    value = float(text)
    if not 0 < value < float("inf"):
        raise argparse.ArgumentTypeError("must be a positive number of seconds")
    return value


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="deta-bench", description="Benchmark suite for automated CAD generation.")
    root.add_argument("--version", action="version", version=__version__)
    root.add_argument("--suite", help="folder of benchmark cases (default: the bundled suite)")
    commands = root.add_subparsers(dest="command", required=True)

    def add(name, function, text):
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(function=function)
        return command

    c = add("list", cmd_list, "List the cases.")
    c.add_argument("--level", choices=LEVELS)
    c = add("show", cmd_show, "Print one task and its requirements.")
    c.add_argument("case")
    c = add("prompts", cmd_prompts, "Export the task prompts as JSON Lines.")
    c.add_argument("--level", choices=LEVELS)
    c.add_argument("-o", "--output")
    c = add("check", cmd_check, "Grade one STEP file against one case.")
    c.add_argument("case")
    c.add_argument("step")
    c.add_argument("--json", action="store_true")
    c.add_argument("--timeout", type=_seconds, default=120)
    c = add("run", cmd_run, "Grade a folder of <case-id>.step files and write a report.")
    c.add_argument("submissions")
    c.add_argument("-o", "--output", default="report")
    c.add_argument("--system", default="unnamed", help="name of the system that made the files")
    c.add_argument("--level", choices=LEVELS)
    c.add_argument("--jobs", type=int, default=2)
    c.add_argument("--timeout", type=_seconds, default=120, help="seconds allowed per case")
    c.add_argument("--strict", action="store_true", help="exit with status 1 unless every case passes")
    c = add("interop", cmd_interop, "Check that a STEP file survives exchange round trips.")
    c.add_argument("step")
    c.add_argument("--json", action="store_true")
    return root


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")  # a terminal may lack characters such as Ø
    args = parser().parse_args(argv)
    try:
        return args.function(args)
    except (SuiteError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
