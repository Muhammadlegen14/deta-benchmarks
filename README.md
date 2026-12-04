![DETA Benchmarks](assets/banner.svg)

# DETA Benchmarks

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-21251e)](LICENSE)

An open benchmark suite for systems that turn engineering requirements into CAD. Each case is a plain-language
task, a machine-readable specification, a reference STEP file, and a set of geometric checks that decide whether a
submitted STEP file is the part that was asked for.

**24 validated cases** in three levels, from a spacer bushing to a hydraulic manifold with intersecting ports. The
grader runs locally, needs no account or API key, and reads STEP, so any CAD system can take part. So far it has been
tested only with files written by Open CASCADE.

> **Status: 0.1, early.** The suite is new and has no published third-party results yet. Case definitions may
> still change before 1.0; every report records a fingerprint of the exact suite it used.

![The 24 reference parts](assets/gallery.svg)

## The problem

Text-to-CAD and CAD-agent systems are usually judged by rendered images, by mesh similarity to a target, or by
whether a script runs. None of these tells an engineer whether the part will work:

- A bracket with its hole on the wrong side looks right and has the correct volume. It is the mirror-image part.
- A countersink cut at 82 degrees instead of 90 changes the volume of a strip by about 0.1%, and the screw does not seat.
- An elbow whose bore was never cut has the correct outside size and is a valid solid.

A useful benchmark has to measure the things a drawing would specify: hole sizes and positions, depths, wall
thickness, clearances, orientation, and whether the solid is valid at all. It also has to accept a correct part no
matter how it was modelled. DETA Benchmarks is an attempt at that, small enough to read in an afternoon.

## Quick start

Requires Python 3.11 to 3.13.

```bash
git clone https://github.com/Muhammadlegen14/deta-benchmarks.git
cd deta-benchmarks
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

On a minimal Linux machine the CAD kernel also needs `libgl1` from the system package manager.

```bash
deta-bench list                                  # the cases
deta-bench show intermediate-pipe-flange         # one task and its requirements
deta-bench prompts -o prompts.jsonl              # every task, ready to send to a system
deta-bench check easy-angle-bracket my-part.step # grade one file
deta-bench run my-results/ --system "My system"  # grade a folder of <case-id>.step files
deta-bench interop my-part.step                  # does the file survive STEP exchange?
```

`run` writes `report/report.json` for machines and `report/report.md` for people. A worked example is in
[examples/](examples/README.md).

## How grading works

1. The STEP file is read and converted to millimetres.
2. The part is tried in the 24 axis-aligned orientations, so position and 90 degree turns do not matter. Mirror
   images are never tried, because a mirrored part is a different part.
3. Exact geometry is measured on the boundary representation, not on a mesh: overall size, volume, every
   cylindrical and conical feature with its diameter, axis and ends, material along probe lines, section areas,
   and gaps between bodies. Finally points on every edge and face are compared with the reference part, in both
   directions.
4. Each measurement is compared with the specification. **A case passes only if every check passes.** Missing,
   unreadable and timed-out files count against the total.

| Quantity | Default limit | Meaning |
| --- | --- | --- |
| Lengths and diameters | ± 0.01 mm | Nominal dimensions must be modelled exactly |
| Positions of features | ± 0.01 mm | Distance between specified and found axis ends |
| Volumes and section areas | ± 0.1% | Independent of the reference part |
| Surface deviation | 0.02 mm | Catches rounded corners, small extra features and shifted details |

These limits absorb numerical noise from CAD kernels and file translation. They are not manufacturing tolerances.
[docs/methodology.md](docs/methodology.md) explains the choices and the known blind spots, and
[docs/case-format.md](docs/case-format.md) documents the JSON format.

## How the cases were validated

A benchmark that rejects correct parts, or accepts wrong ones, is worse than none. CI repeats the first four of these
on every change:

- **Hand-derived values.** Expected volumes and section areas are computed from the task dimensions with closed formulas
  or one-dimensional integrals, without a CAD kernel, and must agree with both the specification and the reference
  solid.
- **Correct parts in other forms must pass.** Each reference is re-posed, has its round faces split, is converted
  entirely to NURBS surfaces, and is written in inches as AP242. All 96 variants must be accepted.
- **Wrong parts must fail.** 132 deliberately wrong parts model plausible mistakes, such as a mirrored bracket, a
  stroke used as a crank throw, or a slot length measured between centres. Every one must be rejected, and every
  dimensional check must reject at least one of them. Each case must also reject a 0.1 mm chamfer on a single edge.
- **Exchange round trips.** Every reference must survive AP203, AP214, AP242, inch units and native BREP.
- **Blind rebuild.** An AI coding agent that saw only the prompts modelled every case from scratch. See below.

## Example results

| Submission | Easy | Intermediate | Advanced | Total |
| --- | ---: | ---: | ---: | ---: |
| Reference solutions (pass by design) | 8/8 | 8/8 | 8/8 | 24/24 |
| Blind rebuild: Claude Opus 5.5 writing and checking CadQuery code, one run | 8/8 | 8/8 | 8/8 | 24/24 |

The second row was run to find ambiguous prompts, not to rank a model. The agent could execute code, measure its own
solids and correct them before submitting; it did so on one part. After that run some prompts were reworded, and one
part (the clamping collar) was redesigned and rebuilt blind once more. The agent belongs to the same model family that
helped write the suite. Read it as two facts: the tasks can be solved from their text alone, and **version 0.1 does not
separate strong tool-using agents from each other.** It is more informative for single-shot generation, for fine-tuned
and specialised text-to-CAD models, and as a regression test. Harder cases are the main goal for 0.2.

We have not yet run other systems. If you do, please share the report.

## Scope and limits

- The suite checks **nominal geometry only**: not strength, manufacturability, cost, GD&T, threads, drawings or
  parametric editability.
- Tasks state every dimension. The suite does not measure how a system handles missing or conflicting information.
- Parts must be aligned with the coordinate axes.
- The grader uses Open CASCADE Technology for reading and measuring. No second CAD kernel is used as a cross-check yet.
- Reference solutions are public, so they can leak into training data. See
  [contamination](docs/methodology.md#contamination).

## Contributing

New cases are the most valuable contribution, especially ones that defeat current systems. So are STEP files that
the grader judges wrongly, in either direction. [CONTRIBUTING.md](CONTRIBUTING.md) explains what a case needs, and
[docs/roadmap.md](docs/roadmap.md) lists ideas.

## Citation

Use the "Cite this repository" button on GitHub, or [CITATION.cff](CITATION.cff):

```bibtex
@software{deta_benchmarks,
  author  = {Imran, Abdullah},
  title   = {DETA Benchmarks: an open benchmark suite for automated CAD generation},
  version = {0.1.0},
  year    = {2026},
  license = {Apache-2.0}
}
```

Please include the suite version and the `suite_sha256` from your report when you publish results.

## About DETA Facture

[DETA Facture](https://detafacture.com) is an engineering company founded by Abdullah Imran. Its commercial product,
the DETA design studio, turns a described need into a confirmed specification and editable CAD.

**This repository is separate from that product.** It contains no part of the DETA platform: no generation engine,
prompts, models, internal checks or customer data, and it does not connect to any DETA service. The grader was written
for this repository on public libraries. Results for DETA's own product are not published here, and the product gets
no special treatment in the suite.

The code, cases, documentation and CAD files are licensed under [Apache-2.0](LICENSE). The licence does not cover the
DETA and DETA Facture names and logo; see [NOTICE](NOTICE). Dependencies and their licences are listed in
[docs/dependencies.md](docs/dependencies.md).

Parts of this repository were written with AI assistance (Claude) under the direction of the maintainer.
