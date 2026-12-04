# Fork clevis with round shank

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-clevis` · intermediate · linkages

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A fork clevis. The body is 50 mm long, 30 mm wide and 24 mm high. A round shank, 16 mm in diameter and 30 mm long, projects from the centre of the back face, so the whole part is 80 mm long. At the other end a slot 12 mm wide, centred on the 30 mm width, is cut through the full height, 32 mm deep from the tip with a flat bottom, leaving two lugs 9 mm thick. The lug tips are fully rounded with a 12 mm radius when seen from the side, centred on the pin hole. The pin hole is 10 mm in diameter, passes square through both lugs across the width, and sits 12 mm from the tip at mid-height. A blind hole 8.5 mm in diameter and 20 mm deep with a flat bottom is drilled into the end of the shank on its axis.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Body 50 x 30 x 24 mm with a 16 mm shank, 30 mm long, on the centre of the back face | `single-solid`, `overall-size`, `shank-and-tips`, `volume`, `whole-surface` |
| R2 | Central slot 12 mm wide and 32 mm deep | `single-solid`, `slot`, `volume`, `whole-surface` |
| R3 | Lug tips rounded to 12 mm radius about the pin hole | `single-solid`, `shank-and-tips`, `volume`, `whole-surface` |
| R4 | 10 mm pin hole through both lugs, 12 mm from the tip at mid-height | `single-solid`, `holes`, `volume`, `whole-surface` |
| R5 | Blind hole 8.5 mm diameter, 20 mm deep in the shank | `single-solid`, `holes`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Shank axis along X at Z = 12, back face of the body at X = 0, pin axis along Y.

Overall size of a correct part: 80 × 30 × 24 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-clevis your-part.step`.
