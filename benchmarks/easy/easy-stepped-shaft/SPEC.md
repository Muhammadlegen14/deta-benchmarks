# Three-step shaft

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-stepped-shaft` · easy · power transmission

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A solid stepped shaft, 75 mm long overall, with three diameters in a row along one axis: 12 mm diameter for the first 20 mm, 18 mm diameter for the next 30 mm, then 10 mm diameter for the last 25 mm. Put a 1 mm x 45 degree chamfer on the outer edge of each end face. The shoulders are sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | 12 mm diameter for 20 mm, including the chamfer | `single-solid`, `overall-size`, `steps`, `volume`, `whole-surface` |
| R2 | 18 mm diameter for 30 mm | `single-solid`, `overall-size`, `steps`, `volume`, `whole-surface` |
| R3 | 10 mm diameter for 25 mm, including the chamfer | `single-solid`, `overall-size`, `steps`, `volume`, `whole-surface` |
| R4 | 1 mm x 45 degree chamfers at both ends | `single-solid`, `steps`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along X, the 12 mm end at X = 0.

Overall size of a correct part: 75 × 18 × 18 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-stepped-shaft your-part.step`.
