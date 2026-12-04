# Vee block with relief slot

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-v-block` · intermediate · fixtures and tooling

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A machinist's vee block, 60 mm long, 50 mm wide and 40 mm high. A 90 degree vee runs the full length of the top face on the centreline, 30 mm wide where it meets the top. A relief slot, 3 mm wide, runs along the bottom of the vee for the full length, with a flat floor 20 mm below the top face. Each long side face has a clamping groove running the full length: 8 mm high, 6 mm deep, with its lower edge 10 mm above the base. All edges sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Block 60 x 50 x 40 mm | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Central 90 degree vee, 30 mm wide at the top | `single-solid`, `profile-section`, `profile-lines`, `volume`, `whole-surface` |
| R3 | Relief slot 3 mm wide, floor 20 mm below the top | `single-solid`, `profile-section`, `profile-lines`, `volume`, `whole-surface` |
| R4 | Clamping grooves 8 x 6 mm on both sides, lower edge 10 mm above the base | `single-solid`, `profile-section`, `profile-lines`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Length along X from 0, width centred on Y, base at Z = 0, vee opening towards +Z.

Overall size of a correct part: 60 × 50 × 40 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-v-block your-part.step`.
