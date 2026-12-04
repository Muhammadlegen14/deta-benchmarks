# Shaft with keyway and retaining ring groove

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-keyed-shaft` · intermediate · power transmission

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A solid round shaft, 25 mm in diameter and 100 mm long. Near one end there is a closed keyway cut with an end mill: 8 mm wide, 36 mm long overall with full round ends, and 4 mm deep measured from the top of the shaft, with a flat floor. The near end of the keyway is 10 mm from that end of the shaft. Near the opposite end there is a retaining ring groove, 1.3 mm wide with a 23.9 mm root diameter. The outer edge of the groove, the side closest to the end of the shaft, is 5 mm from the end face. Use the shaft axis as X, with the keyway at the X = 0 end and opening towards +Z. No chamfers.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Shaft 25 mm diameter, 100 mm long | `single-solid`, `overall-size`, `diameters`, `volume`, `whole-surface` |
| R2 | Keyway 8 mm wide, 36 mm overall, round ends | `single-solid`, `keyway-ends`, `keyway-section`, `volume`, `whole-surface` |
| R3 | Keyway floor 4 mm below the top of the shaft | `single-solid`, `keyway-section`, `volume`, `whole-surface` |
| R4 | Keyway starts 10 mm from the end | `single-solid`, `keyway-ends`, `keyway-section`, `volume`, `whole-surface` |
| R5 | Retaining ring groove 1.3 mm wide, 23.9 mm root diameter, outer edge 5 mm from the other end | `single-solid`, `diameters`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along X, keyway end at X = 0, keyway opening towards +Z.

Overall size of a correct part: 100 × 25 × 25 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-keyed-shaft your-part.step`.
