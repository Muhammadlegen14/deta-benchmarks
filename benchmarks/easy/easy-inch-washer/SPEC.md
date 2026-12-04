# Washer dimensioned in inches

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-inch-washer` · easy · fasteners and spacers

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> Flat washer, all dimensions in inches: 1.000 outside diameter, 0.406 inside diameter, 0.063 thick. No chamfers or burr radius. Make sure the STEP file opens at the true size.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Outside diameter 1.000 in (25.4 mm) | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Inside diameter 0.406 in (10.3124 mm) | `single-solid`, `bore`, `volume`, `whole-surface` |
| R3 | Thickness 0.063 in (1.6002 mm) | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R4 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along Z, one face at Z = 0. Values are converted at 25.4 mm per inch.

Overall size of a correct part: 25.4 × 25.4 × 1.6002 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-inch-washer your-part.step`.
