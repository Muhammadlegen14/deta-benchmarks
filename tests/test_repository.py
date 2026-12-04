"""Documents must agree with the suite they describe."""

import re
import subprocess
import sys
from pathlib import Path

import deta_benchmarks

ROOT = Path(__file__).resolve().parents[1]


def test_generated_documents_are_current():
    done = subprocess.run(
        [sys.executable, "scripts/generate_case_files.py", "--check"], cwd=ROOT, capture_output=True, text=True
    )
    assert done.returncode == 0, done.stdout + done.stderr


def test_readme_counts_match_the_suite(cases):
    from reference_models.models import WRONG

    readme = (ROOT / "README.md").read_text("utf-8")
    assert f"{len(cases)} validated cases" in readme
    assert f"{sum(len(v) for v in WRONG.values())} deliberately wrong parts" in readme


def test_version_is_consistent():
    version = deta_benchmarks.__version__
    assert re.search(rf"^version: {re.escape(version)}$", (ROOT / "CITATION.cff").read_text("utf-8"), re.M)
    assert f"## [{version}]" in (ROOT / "CHANGELOG.md").read_text("utf-8")


def test_relative_links_in_documents_resolve():
    for document in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"), *(ROOT / "benchmarks").rglob("*.md")]:
        text = document.read_text("utf-8")
        for target in re.findall(r"\]\(([^)#\s]+)[^)]*\)|(?:src|href)=\"([^\"#]+)\"", text):
            link = target[0] or target[1]
            if "://" in link or link.startswith(("mailto:", "../../")):
                continue
            assert (document.parent / link).exists(), f"{document.relative_to(ROOT)} links to missing {link}"
