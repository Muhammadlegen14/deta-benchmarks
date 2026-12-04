# Tapered wedge with a bolt hole

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`easy-taper-wedge` · easy · fixtures and tooling

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A leveling wedge with a flat rectangular base, 60 mm long and 30 mm wide. It is 12 mm thick at one end and tapers in a straight line to 4 mm thick at the other end. One 6 mm hole runs straight through, square to the flat base, on the centre of the width and 20 mm from the thick end.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Base 60 x 30 mm | `single-solid`, `overall-size`, `volume`, `whole-surface` |
| R2 | Straight taper from 12 mm to 4 mm thick along the length | `single-solid`, `overall-size`, `taper`, `volume`, `whole-surface` |
| R3 | 6 mm hole square to the base, 20 mm from the thick end, on the centre of the width | `single-solid`, `hole`, `volume`, `whole-surface` |
| R4 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Base on Z = 0, thick end at X = 0, width along Y from 0 to 30.

Overall size of a correct part: 60 × 30 × 12 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check easy-taper-wedge your-part.step`.
