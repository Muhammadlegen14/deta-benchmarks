# Hexagonal standoff

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-hex-standoff` · easy · fasteners and spacers

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A hexagonal standoff, 10 mm across flats and 25 mm long, with a plain 4.3 mm hole straight through the centre from end to end. Orient the hexagon so that one pair of flats is parallel to the XZ plane, with the length along Z. No chamfers.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Regular hexagon, 10 mm across flats | `single-solid`, `overall-size`, `flats`, `volume`, `whole-surface` |
| R2 | Length 25 mm | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R3 | Central 4.3 mm through hole | `single-solid`, `bore`, `volume`, `whole-surface` |
| R4 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along Z, one end at Z = 0, one pair of flats perpendicular to Y.

Overall size of a correct part: 11.547 × 10 × 25 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-hex-standoff your-part.step`.
