# One-piece clamping shaft collar

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-clamp-collar` · intermediate · power transmission

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A one-piece clamping shaft collar: 44 mm outside diameter, 20 mm bore, 14 mm wide, axis along Z. A 2 mm wide slit cuts through one side of the ring only, from the bore to the outside, over the full width. The slit is centred on the +X direction, so it lies between Y = -1 and Y = +1. One clamping screw crosses the slit at right angles, with its axis parallel to Y, 15 mm from the collar axis and at the middle of the width. On the +Y side of the slit the screw hole is 5.5 mm clearance, with a flat-bottomed 9.5 mm counterbore whose flat seat is at Y = 7, that is 7 mm from the plane through the collar axis and the middle of the slit. The counterbore is open from there to the outside of the ring. On the -Y side the hole is 4.2 mm, the tapping drill size, and runs out through the outside of the ring. Do not continue the screw hole anywhere else.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Ring 44 mm outside, 20 mm bore, 14 mm wide | `single-solid`, `overall-size`, `bores`, `outside`, `volume`, `whole-surface` |
| R2 | 2 mm slit through one side, centred on +X | `single-solid`, `slit-and-seat`, `volume`, `whole-surface` |
| R3 | Screw axis parallel to Y, 15 mm from the collar axis, at mid-width | `single-solid`, `bores`, `volume`, `whole-surface` |
| R4 | 5.5 mm clearance hole with a 9.5 mm counterbore seated at Y = 7 | `single-solid`, `bores`, `slit-and-seat`, `volume`, `whole-surface` |
| R5 | 4.2 mm hole through the opposite side of the slit | `single-solid`, `bores`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Collar axis along Z, one face at Z = 0, slit towards +X, screw head on the +Y side.

Overall size of a correct part: 43.9773 × 44 × 14 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-clamp-collar your-part.step`.
