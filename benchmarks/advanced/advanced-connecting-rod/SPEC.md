# Connecting rod with I-section shank

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-connecting-rod` · advanced · engines and pumps

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A one-piece connecting rod. The big end is a ring 44 mm outside with a 30 mm bore. The small end is a ring 24 mm outside with a 14 mm bore. The two bores are parallel, 90 mm apart centre to centre, and both rings are 20 mm thick. A straight shank joins the rings along the line of centres. It is 16 mm wide and 12 mm thick, centred on the ring thickness, and runs into the outside of each ring. Both flat faces of the shank have a rectangular pocket with sharp corners, 8 mm wide, 3 mm deep and 44 mm long, centred on the shank width, leaving a 6 mm web and giving an I-shaped cross-section. The pockets start 28 mm from the big end centre and finish 72 mm from it. No fillets and no split line.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Big end 44 mm outside, 30 mm bore, 20 mm thick | `single-solid`, `overall-size`, `bores`, `ring-outsides`, `volume`, `whole-surface` |
| R2 | Small end 24 mm outside, 14 mm bore, 20 mm thick | `single-solid`, `overall-size`, `bores`, `ring-outsides`, `volume`, `whole-surface` |
| R3 | Bore centres 90 mm apart, axes parallel | `single-solid`, `overall-size`, `bores`, `volume`, `whole-surface` |
| R4 | Shank 16 mm wide, 12 mm thick, centred | `single-solid`, `shank-section`, `volume`, `whole-surface` |
| R5 | Pockets 44 x 8 x 3 mm in both faces, 28 to 72 mm from the big end centre | `single-solid`, `shank-section`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Big end centre at the origin, small end towards +X, bores along Z, mid-thickness at Z = 0.

Overall size of a correct part: 124 × 44 × 20 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-connecting-rod your-part.step`.
