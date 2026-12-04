# Cover strip with countersunk holes

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`intermediate-countersunk-plate` · intermediate · fasteners and spacers

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A cover strip, 100 mm x 40 mm and 8 mm thick, with the four vertical corners rounded to a 6 mm radius. Three 5.5 mm through holes sit on the lengthwise centreline: one at the centre of the strip and one 35 mm to each side of it. All three are countersunk from the same face, 90 degrees included angle, 11 mm diameter at the surface. Other edges are sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Strip 100 x 40 x 8 mm | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Vertical corners rounded to 6 mm radius | `single-solid`, `corners`, `volume`, `whole-surface` |
| R3 | Three 5.5 mm through holes on the centreline, 35 mm apart, centred | `single-solid`, `holes`, `volume`, `whole-surface` |
| R4 | 90 degree countersinks, 11 mm at the surface, all on one face | `single-solid`, `holes`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

One corner of the enclosing rectangle at the origin, length along X, countersinks on the Z = 8 face.

Overall size of a correct part: 100 × 40 × 8 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check intermediate-countersunk-plate your-part.step`.
