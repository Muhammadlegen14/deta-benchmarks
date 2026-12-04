# Methodology

## What a case is

A case is one part or small assembly, described by:

- a **prompt** in ordinary engineering language that fixes every dimension the checks use,
- a list of **requirements**, the individual facts in that prompt,
- a **frame**, the coordinate system the checks use,
- a list of **checks**, each naming the requirements it verifies.

Two rules are enforced when a case is loaded: every requirement is verified by at least one check that measures the part
(validity of the solid does not count), and every check verifies a stated requirement. A system cannot lose marks for
something it was not asked for.

## Levels

| Level | What makes it harder |
| --- | --- |
| Easy | One basic shape with a few features. One or two axes. Includes a handed part and an inch part. |
| Intermediate | Several dependent features, blind depths, patterns, counterbores and countersinks, keyways. |
| Advanced | Intersecting passages, curved or tapered walls, merged profiles, offset axes, two bodies with a clearance. |

Levels are the authors' judgement of geometric difficulty. They have not been calibrated against results.

## Checks

| Type | Measures | Typical use |
| --- | --- | --- |
| `solid` | Number of solids, B-rep validity, closed boundary, no loose faces or edges | Every case |
| `size` | Bounding box from exact geometry | Every case |
| `volume` | Volume of the part, or of each body | Every case |
| `rounds` | Cylinders and cones: diameter, axis line, both ends, hole or boss | Holes, shafts, countersinks, rounded ends |
| `probes` | Intervals of material along a straight line | Wall thickness, depths, fin spacing |
| `section` | Area of material cut by a plane | Profiles and constant walls |
| `gap` | Smallest distance between two bodies | Running clearance |
| `surface` | Largest distance between the surfaces of the submission and the reference part | Every case |

`rounds` merges faces that belong to one feature, so a hole stored as one, two or four faces counts once. Free-form
faces that are cylinders or cones to within 0.001 mm are recognised as such. A check is exclusive unless it says
otherwise: an additional full hole that nobody asked for is a failure. Partial rounds, such as fillets, are not
subject to that rule. The `surface` check catches them.

`surface` takes points on every edge and face of the submission and measures how far each lies from the faces of
`reference.step`, then does the same the other way round. It does not care how the faces are split or stored. The other
checks come from the task's dimensions and do not use the reference, so they explain what is wrong and guard against a
faulty reference. This check finds an unrequested rounding, a small extra hole, or a pocket that moved
without changing the volume.

## Pose

Prompts describe directions ("towards +X") so that a part can be described without a drawing. Submissions may still be
placed anywhere and turned in 90 degree steps. The grader moves the centre of the submission's bounding box to the
centre of the documented frame, keeps the orientations whose overall size agrees best with the specification, and uses
the first that passes every check. If none passes, the one that passes the most checks is reported. A wrong size
therefore also shifts feature positions, so one mistake can make several checks fail. Treat the list of failed checks
as a diagnosis aid, and the pass or fail of the case as the result.

Only the 24 proper rotations are tried. A part rotated by another angle fails, unless it is round about that axis.

## Tolerances

CAD models carry nominal dimensions, so the honest tolerance is zero plus numerical noise. Kernels commonly work to
1e-7 mm to 1e-3 mm, and STEP translation can add a similar amount. We use 0.01 mm: well above that noise and well below
any dimension difference a drawing would state. The running clearance in `advanced-journal-assembly` is 0.05 mm, so its
check uses 0.002 mm.

Volume and section area use 0.1%. Volume is a safety net that does not depend on the reference part. On a large part
0.1% can hide a small feature, which is why each feature also has its own check and the surface is compared.

The surface limit is 0.02 mm, because a deviation there can combine a permitted length error with a permitted position
error. For correct parts in other forms, the deviation we measured was below 0.0001 mm.

Volumes and areas are integrated to a requested relative accuracy of 1e-8. This matters: the kernel's default
integration is up to 1% wrong on NURBS versions of round faces, which would make the grader reject correct parts from
some CAD systems.

Manufacturing tolerances and fits are out of scope. A submission must not apply them to the nominal geometry.

## Scoring

The primary score is the number of cases passed out of all cases attempted or not. Report it per level too. There is
no partial credit: a part with one wrong hole is scrap. The report lists failed checks for analysis.

When publishing results, state:

- the suite version and `suite_sha256` from the report,
- whether the system could run code, measure its output or retry, and how often,
- the number of runs per case, with every run counted rather than the best one,
- any human involvement between prompt and file.

## Validation of the cases

Each case is tested automatically against:

1. hand-derived volumes and section areas ([tests/analytic.py](../tests/analytic.py)),
2. its stored reference file,
3. four equivalent forms of the correct part ([tests/variants.py](../tests/variants.py)),
4. three to eight deliberately wrong parts ([reference_models/models.py](../reference_models/models.py)), and one copy
   with a single 0.1 mm chamfer that nobody asked for,
5. five exchange round trips.

The prompts were also tested once for completeness: an AI coding agent that could see only the prompts built all 24
parts. Its first set passed 24 of 24. Its notes on unclear phrases were used to improve the wording, and the one case
whose geometry changed as a result (`intermediate-clamp-collar`) was rebuilt blind from the new text.

## Contamination

The prompts and reference solutions are public, so later models may have seen them. The parametric models in
`reference_models/` make it simple to derive fresh variants with other dimensions, and we recommend doing that before
making strong claims about a system. A generator for such variants is on the [roadmap](roadmap.md).

Do not give a system under test access to this repository's `benchmarks/`, `reference_models/` or `tests/` folders.
`deta-bench prompts` exports the task text alone.

## Known blind spots

- The surface comparison uses sample points: five along each edge and up to sixteen on each face. A shallow dent within
  one smooth face, with no edge around it, could fall between them.
- `rounds` measures angular coverage in 5 degree steps, which is enough to tell full, half and quarter rounds apart.
- All measurement uses Open CASCADE Technology 7.9. Hand-derived values guard against errors in the volume and section
  results, but a translation defect specific to that kernel could affect the grading of unusual files.
