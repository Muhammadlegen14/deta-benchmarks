# Plain spacer bushing

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-spacer-bushing` · easy · fasteners and spacers

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A plain round spacer for an M10 bolt: 20 mm outside diameter, 10.5 mm bore straight through, 15 mm long. No chamfers.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Outside diameter 20 mm | `single-solid`, `overall-size`, `outside`, `volume`, `whole-surface` |
| R2 | Through bore 10.5 mm | `single-solid`, `bore`, `volume`, `whole-surface` |
| R3 | Length 15 mm | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R4 | No chamfers | `single-solid`, `outside`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along Z, one end face at Z = 0.

Overall size of a correct part: 20 × 20 × 15 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-spacer-bushing your-part.step`.
