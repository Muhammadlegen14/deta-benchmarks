# Handed angle bracket

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-angle-bracket` · easy · structural

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> An L-shaped angle bracket from 5 mm thick material, 40 mm wide, with sharp corners inside and out. The horizontal foot is 50 mm long and the upright is 60 mm tall, both measured over the outside of the corner. Set it down with the foot pointing along +X, the upright rising along +Z at the X = 0 end, and the width running along Y from 0 to 40. The foot has two 6.6 mm through holes, both 35 mm from the back face of the upright (X = 0), at Y = 10 and Y = 30. The upright has one 9 mm through hole, 45 mm above the underside of the foot, at Y = 12. The bracket is handed, so do not mirror it.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | L section: 50 mm foot, 60 mm upright, 5 mm thick, 40 mm wide, sharp corners | `single-solid`, `overall-size`, `thickness`, `volume`, `whole-surface` |
| R2 | Two 6.6 mm through holes in the foot at X = 35, Y = 10 and 30 | `single-solid`, `holes`, `volume`, `whole-surface` |
| R3 | One 9 mm through hole in the upright at Y = 12, Z = 45, on the specified hand | `single-solid`, `holes`, `volume`, `whole-surface` |
| R4 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Outside corner at the origin, foot along +X, upright along +Z, width along +Y.

Overall size of a correct part: 50 × 40 × 60 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-angle-bracket your-part.step`.
