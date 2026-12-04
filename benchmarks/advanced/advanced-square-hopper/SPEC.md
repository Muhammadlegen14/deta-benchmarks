# Square feed hopper with flange

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-square-hopper` · advanced · material handling

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A square feed hopper, open at the top and bottom, standing on its outlet with the centreline along Z. From the bottom up: a straight square outlet spout, 40 mm x 40 mm outside and 20 mm tall; then four flat sloping sides that widen evenly to 120 mm x 120 mm outside over the next 80 mm of height; then a straight square collar, 120 mm x 120 mm outside and 10 mm tall. The hopper is 110 mm tall overall. The wall is 2 mm thick measured horizontally at every height, so the inside is 36 mm square at the spout and 116 mm square at the collar. Around the outside of the collar there is a flat square flange, 150 mm x 150 mm outside and 4 mm thick, with its top face level with the top of the collar. It does not cover the opening. The flange has four 7 mm through holes, one near each corner, centred 67 mm from the centreline in both X and Y. Corners are sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Spout 40 mm square outside, 20 mm tall | `single-solid`, `walls`, `volume`, `whole-surface` |
| R2 | Flat sides widening evenly from 40 mm to 120 mm over 80 mm | `single-solid`, `wall-section`, `walls`, `volume`, `whole-surface` |
| R3 | Collar 120 mm square outside, 10 mm tall | `single-solid`, `walls`, `volume`, `whole-surface` |
| R4 | Wall 2 mm thick measured horizontally, open at both ends | `single-solid`, `wall-section`, `walls`, `volume`, `whole-surface` |
| R5 | Flange 150 mm square, 4 mm thick, level with the top | `single-solid`, `overall-size`, `walls`, `volume`, `whole-surface` |
| R6 | Four 7 mm holes at 67 mm from the centreline in X and Y | `single-solid`, `flange-holes`, `volume`, `whole-surface` |
| R7 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Centreline along Z, outlet at Z = 0, sides parallel to X and Y.

Overall size of a correct part: 150 × 150 × 110 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-square-hopper your-part.step`.
