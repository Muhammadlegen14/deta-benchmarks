# Raised-face pipe flange

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-pipe-flange` · intermediate · piping and pressure

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A round pipe flange. The main disc is 120 mm in diameter and 14 mm thick. One side carries a raised sealing face, 78 mm in diameter and standing 2 mm proud of the disc, so the flange is 16 mm thick in total. A 40 mm bore runs right through the centre. Eight 11 mm bolt holes run through the disc, equally spaced on a 98 mm pitch circle. Clock the pattern so that one bolt hole sits exactly on the +X axis, with the flange axis along Z. All edges sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Disc 120 mm diameter, 14 mm thick | `single-solid`, `overall-size`, `disc-and-face`, `volume`, `whole-surface` |
| R2 | Raised face 78 mm diameter, 2 mm high | `single-solid`, `overall-size`, `disc-and-face`, `volume`, `whole-surface` |
| R3 | 40 mm bore through the full thickness | `single-solid`, `holes`, `volume`, `whole-surface` |
| R4 | Eight 11 mm through holes, equally spaced on a 98 mm pitch circle, one on the +X axis | `single-solid`, `holes`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along Z, back face at Z = 0, raised face at Z = 16, one bolt hole on +X.

Overall size of a correct part: 120 × 120 × 16 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-pipe-flange your-part.step`.
