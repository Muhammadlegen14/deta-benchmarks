# Contributing

Thank you for helping. Useful contributions, roughly in order:

1. **A file the grader judges wrongly.** Open an issue with the STEP file, the case id and the CAD system that wrote it.
2. **A new case**, especially one that current systems fail for a good engineering reason.
3. **Results** from a system you can run, with the conditions listed under
   [Scoring](docs/methodology.md#scoring).
4. Fixes to prompts that can be read in more than one way.

## Set up

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check . && ruff format --check .
pytest
```

The full test run builds several hundred solids and takes a few minutes. `pytest -k spacer` runs one case.

## Adding a case

1. Add the parametric model to `reference_models/models.py` and register it in `MODELS`.
2. Add at least three entries to `WRONG`: mistakes a person or program might really make. Together they must make every
   dimensional check fail at least once.
3. Derive the volume, and any section area, by hand in `tests/analytic.py`. Do not copy the number from CAD.
4. Write `benchmarks/<level>/<id>/case.json`. [docs/case-format.md](docs/case-format.md) describes the format.
5. Every case ends with a `surface` check, which compares the part with the generated `reference.step`.
6. Run `python scripts/generate_case_files.py`, look at the drawing, and run `pytest`.
7. Update the counts in `README.md`.

A good prompt reads like a message from one engineer to another, states every dimension that is checked, and can only
be understood one way. Ask someone who has not seen the model to sketch the part from the text.

Design the part yourself, or from dimensions in the public domain. Do not submit customer parts, vendor CAD models,
text or tables copied from a standard, or anything you lack the right to license. Remove names, paths and company data
from STEP headers; the generator does this for reference files.

## Changing an existing case

A change to a prompt, expected value or tolerance makes old results incomparable. Say so in `CHANGELOG.md`, and explain
why the case was wrong rather than only inconvenient.

## Licence of contributions

Contributions are accepted under the [Apache License 2.0](LICENSE), as described in section 5 of the licence. There is
no separate contributor agreement. By opening a pull request you confirm that you have the right to submit the work.
If you used AI tools, check the result yourself and say so in the pull request.

Please be kind and stick to the engineering. The maintainer may close discussions that are not.
