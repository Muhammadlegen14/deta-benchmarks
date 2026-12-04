# Flat mounting plate with four holes

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-four-hole-plate` · easy · structural

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A flat rectangular plate, 80 mm x 50 mm and 6 mm thick, with four 5.5 mm clearance holes drilled straight through, one in each corner. Each hole centre is 8 mm in from both neighbouring edges. Leave the corners and edges sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Plate 80 x 50 x 6 mm with sharp edges | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Four 5.5 mm through holes | `single-solid`, `holes`, `volume`, `whole-surface` |
| R3 | Hole centres 8 mm from both neighbouring edges | `single-solid`, `holes`, `volume`, `whole-surface` |
| R4 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

One corner at the origin, 80 mm along X, 50 mm along Y, thickness along Z.

Overall size of a correct part: 80 × 50 × 6 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-four-hole-plate your-part.step`.
