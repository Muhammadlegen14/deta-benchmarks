# Slotted adjustment strap

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-slotted-strap` · easy · structural

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A flat adjustment strap, 4 mm thick, 20 mm wide and 100 mm long overall, with fully rounded ends (10 mm end radius). In the middle there is a lengthwise through slot, 8 mm wide and 40 mm long overall including its rounded ends. There is a 6.5 mm through hole on the centre of each end radius.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Strap 100 x 20 x 4 mm overall | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Fully rounded ends, 10 mm radius | `single-solid`, `rounded-ends`, `volume`, `whole-surface` |
| R3 | Central through slot, 8 mm wide, 40 mm overall, rounded ends | `single-solid`, `holes-and-slot-ends`, `slot-width`, `volume`, `whole-surface` |
| R4 | 6.5 mm through holes at the centres of the end radii | `single-solid`, `holes-and-slot-ends`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Centred on X and Y, length along X, one face at Z = 0.

Overall size of a correct part: 100 × 20 × 4 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-slotted-strap your-part.step`.
