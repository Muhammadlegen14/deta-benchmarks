# Examples

## A rejected part

A mirrored copy of the bracket in `easy-angle-bracket`. Its overall size, thickness and volume are all correct:

```text
$ deta-bench check easy-angle-bracket my-part.step
PASS  single-solid         valid closed geometry
PASS  overall-size         within 0.01 mm
FAIL  holes                no Ø9 hole from [0.0, 12.0, 45.0] to [5.0, 12.0, 45.0]; unexpected Ø9.000 hole at [0.0, 28.0, 45.0]
PASS  thickness            all lines match
PASS  volume               error +0.0000% (limit 0.1%)
FAIL  whole-surface        largest deviation 2.5000 mm (limit 0.02) near [2.5, 28.0, 49.5]

easy-angle-bracket: FAIL
```

## A complete submission

[blind_rebuild/build.py](blind_rebuild/build.py) models all 24 parts. An AI coding agent (Claude Opus 5.5) wrote it from
the exported prompts, without access to the specifications, reference models or grader. It could run code and measure its
own solids before submitting. This is one run, with one part rebuilt
after its task was redesigned, made to find unclear prompts, and not a model ranking.

Building the parts needs CadQuery, which `pip install -e ".[dev]"` provides.

```bash
python examples/blind_rebuild/build.py my-results
deta-bench run my-results --system "Blind rebuild" -o my-report
```

The resulting [report.md](blind_rebuild/report.md) and [report.json](blind_rebuild/report.json) show the report format.

## A complete specification

Every case has a readable specification, for example
[the hydraulic manifold](../benchmarks/advanced/advanced-ported-manifold/SPEC.md) and
[the clamping collar](../benchmarks/intermediate/intermediate-clamp-collar/SPEC.md).
