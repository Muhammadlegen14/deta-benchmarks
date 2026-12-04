# Single-throw crankshaft

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-crankshaft-throw` · advanced · engines and pumps

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A single-throw crankshaft made as one solid piece, with its main axis along X. Starting at X = 0: a main journal 20 mm in diameter and 25 mm long, a web 10 mm thick, a crankpin 16 mm in diameter and 18 mm long, a second identical web 10 mm thick, and a second main journal 20 mm in diameter and 25 mm long. That makes 88 mm overall. The crankpin axis is parallel to the main axis and offset from it by 20 mm towards +Z. Each web is a flat plate with fully rounded ends: 32 mm wide, with one 16 mm end radius centred on the main axis and the other centred on the crankpin axis. A 6 mm lightening hole is drilled along the crankpin axis, right through both webs and the crankpin. No fillets, chamfers or counterweights.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Main journals 20 mm diameter, 25 mm long, coaxial | `single-solid`, `overall-size`, `journals-and-webs`, `volume`, `whole-surface` |
| R2 | Crankpin 16 mm diameter, 18 mm long | `single-solid`, `overall-size`, `journals-and-webs`, `web-gap`, `volume`, `whole-surface` |
| R3 | Crankpin offset 20 mm from the main axis | `single-solid`, `overall-size`, `journals-and-webs`, `volume`, `whole-surface` |
| R4 | Webs 10 mm thick, 32 mm wide, ends rounded about both axes | `single-solid`, `overall-size`, `journals-and-webs`, `web-gap`, `volume`, `whole-surface` |
| R5 | 6 mm hole through both webs and the crankpin on the crankpin axis | `single-solid`, `drilling`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Main axis along X at Y = Z = 0, crankpin offset towards +Z.

Overall size of a correct part: 88 × 32 × 52 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-crankshaft-throw your-part.step`.
