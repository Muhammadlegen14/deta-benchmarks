# Hydraulic manifold with intersecting ports

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-ported-manifold` · advanced · fluid power

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A hydraulic manifold block, 80 mm long (X), 50 mm deep (Y) and 40 mm high (Z), with one corner at the origin. A main gallery 12 mm in diameter is drilled from the X = 0 face along the centre of the block (Y = 25, Z = 20) to a depth of 70 mm, flat bottomed, and does not break out of the far end. Three 8 mm ports are drilled straight down from the top face at X = 20, 40 and 60, all at Y = 25, each ending on the gallery centreline (Z = 20) so that they open into the gallery. Each top port has a concentric 14 mm spotface, 2 mm deep with a flat floor, at the top face. One 10 mm side port is drilled from the Y = 0 face at X = 30, Z = 20, and also ends on the gallery centreline (Y = 25). The ports end square, without a drill point. Four 6.5 mm mounting holes run vertically right through the block, 7 mm in from the neighbouring side faces at each corner. All internal edges stay sharp.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Block 80 x 50 x 40 mm | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Blind 12 mm gallery at Y = 25, Z = 20, 70 mm deep from X = 0 | `single-solid`, `drillings`, `connected-passages`, `volume`, `whole-surface` |
| R3 | Three 8 mm top ports at X = 20, 40, 60, opening into the gallery | `single-solid`, `drillings`, `connected-passages`, `volume`, `whole-surface` |
| R4 | 14 mm spotfaces, 2 mm deep, on the top ports | `single-solid`, `drillings`, `volume`, `whole-surface` |
| R5 | 10 mm side port from Y = 0 at X = 30, Z = 20, opening into the gallery | `single-solid`, `drillings`, `connected-passages`, `volume`, `whole-surface` |
| R6 | Four 6.5 mm through holes, 7 mm from the sides at the corners | `single-solid`, `drillings`, `volume`, `whole-surface` |
| R7 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

One corner at the origin, X 0 to 80, Y 0 to 50, Z 0 to 40.

Overall size of a correct part: 80 × 50 × 40 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-ported-manifold your-part.step`.
