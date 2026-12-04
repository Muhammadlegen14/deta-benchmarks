# Bearing pillow block

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-pillow-block` · intermediate · power transmission

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A one-piece pillow block for a ball bearing. The base is 100 mm long, 30 mm deep and 12 mm thick. Centred on the base is an upright housing, 50 mm wide and the same 30 mm deep, with a fully rounded top (25 mm radius) concentric with the shaft axis. The shaft axis is 40 mm above the underside of the base and runs front to back. From the front face, a bearing seat 32 mm in diameter is bored 9 mm deep. Behind it a 26 mm bore continues through to the back face, leaving a shoulder. Two 9 mm mounting holes go vertically through the base, 76 mm apart, centred on the base in both directions. No fillets.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Base 100 x 30 x 12 mm | `single-solid`, `overall-size`, `base-and-sides`, `volume`, `whole-surface` |
| R2 | Housing 50 mm wide with a 25 mm radius top concentric with the shaft axis | `single-solid`, `overall-size`, `rounded-top`, `base-and-sides`, `volume`, `whole-surface` |
| R3 | Shaft axis 40 mm above the underside | `single-solid`, `overall-size`, `bores`, `rounded-top`, `volume`, `whole-surface` |
| R4 | Bearing seat 32 mm diameter, 9 mm deep from the front, then 26 mm through | `single-solid`, `bores`, `volume`, `whole-surface` |
| R5 | Two 9 mm mounting holes, 76 mm apart, centred | `single-solid`, `bores`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Underside at Z = 0, length centred on X, front face at Y = 0, shaft axis along Y at Z = 40.

Overall size of a correct part: 100 × 30 × 65 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-pillow-block your-part.step`.
