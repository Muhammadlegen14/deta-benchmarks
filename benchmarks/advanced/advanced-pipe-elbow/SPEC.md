# Flanged 90 degree pipe elbow

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-pipe-elbow` · advanced · piping and pressure

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A flanged 90 degree pipe elbow. The pipe is 34 mm outside and 28 mm inside, and its inside stays open from end to end at a constant 28 mm. The first flange face lies on the Z = 0 plane, centred on the origin. From there the pipe centreline runs 20 mm straight up along +Z, turns through 90 degrees towards +X on a 50 mm centreline bend radius, and then runs 20 mm straight along +X to the second flange face. The second flange face is therefore at X = 70, centred at Y = 0, Z = 70. Each end has a round flange, 70 mm in diameter and 8 mm thick, whose outer face is the end of the pipe; the 20 mm straight lengths include the flange thickness. Each flange has four 9 mm bolt holes through it, equally spaced on a 52 mm pitch circle and straddling the axes, so the holes sit at 45 degrees to the plane of the bend. No welds, gaskets or fillets.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Pipe 34 mm outside and 28 mm inside, open throughout | `single-solid`, `bores-and-bolts`, `flanges-and-pipe`, `bend-section`, `bend-wall`, `volume`, `whole-surface` |
| R2 | 90 degree bend with 50 mm centreline radius from +Z to +X, 20 mm straight at each end | `single-solid`, `overall-size`, `flanges-and-pipe`, `bend-section`, `bend-wall`, `volume`, `whole-surface` |
| R3 | Flanges 70 mm diameter, 8 mm thick, at both ends | `single-solid`, `overall-size`, `flanges-and-pipe`, `volume`, `whole-surface` |
| R4 | Four 9 mm holes per flange on a 52 mm pitch circle, at 45 degrees to the bend plane | `single-solid`, `bores-and-bolts`, `volume`, `whole-surface` |
| R5 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

First flange face on Z = 0 centred on the origin, second on X = 70 centred at Z = 70, bend in the XZ plane.

Overall size of a correct part: 105 × 70 × 105 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-pipe-elbow your-part.step`.
