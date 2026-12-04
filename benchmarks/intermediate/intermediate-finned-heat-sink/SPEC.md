# Plate-fin heat sink

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-finned-heat-sink` · intermediate · thermal

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A plate-fin heat sink. The base plate is 70 mm x 60 mm and 5 mm thick. Twelve straight fins stand on the base and run the full 60 mm length. Each fin is 1.5 mm thick and 20 mm tall, so the part is 25 mm high overall. The first and last fins are flush with the two 60 mm edges of the base and the gaps between fins are all equal. Two blind mounting holes are drilled up into the underside of the base, 2.5 mm diameter and 4 mm deep with flat bottoms, on the centre of the 60 mm length, one 15 mm in from each 60 mm edge.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Base 70 x 60 x 5 mm | `single-solid`, `overall-size`, `base-thickness`, `volume`, `whole-surface` |
| R2 | Twelve fins, 1.5 mm thick, 20 mm above the base, full length | `single-solid`, `overall-size`, `fin-spacing`, `base-thickness`, `volume`, `whole-surface` |
| R3 | Outer fins flush with the base, equal gaps | `single-solid`, `fin-spacing`, `volume`, `whole-surface` |
| R4 | Two blind holes 2.5 mm diameter, 4 mm deep in the underside, 15 mm from the 60 mm edges on the centre of the length | `single-solid`, `holes`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

70 mm along X, fins running along Y, underside at Z = 0.

Overall size of a correct part: 70 × 60 × 25 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-finned-heat-sink your-part.step`.
