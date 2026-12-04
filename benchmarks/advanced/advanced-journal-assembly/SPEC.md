# Pin running in a flanged bushing

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-journal-assembly` · advanced · power transmission

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A two-part assembly in one STEP file: a flanged plain bushing with a pin through it, as two separate solids that do not touch. The bushing is 20 mm long in total, 24 mm outside diameter, with a flange 32 mm in diameter and 3 mm thick at one end (the flange is included in the 20 mm). Its bore is 16.10 mm straight through. One 3 mm oil hole goes radially through one wall only, towards +X, centred 12 mm from the outer face of the flange. The pin is solid, 16.00 mm in diameter and 40 mm long, with a 1 mm x 45 degree chamfer at each end. Place the pin exactly on the bushing axis, along Z, sticking out 10 mm beyond each end of the bushing. That leaves an even 0.05 mm gap all round.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Two separate solids that do not touch | `two-solids`, `running-clearance`, `volume`, `whole-surface` |
| R2 | Bushing 24 mm outside, 20 mm long, with a 32 mm x 3 mm flange at one end | `two-solids`, `outsides`, `volume`, `whole-surface` |
| R3 | Bushing bore 16.10 mm | `two-solids`, `bores`, `volume`, `whole-surface` |
| R4 | Radial 3 mm oil hole through one wall, 12 mm from the flange face | `two-solids`, `bores`, `volume`, `whole-surface` |
| R5 | Pin 16.00 mm diameter, 40 mm long, 1 mm x 45 degree chamfers | `two-solids`, `overall-size`, `outsides`, `volume`, `whole-surface` |
| R6 | Pin coaxial with the bushing, 10 mm proud at each end, 0.05 mm gap all round | `two-solids`, `overall-size`, `running-clearance`, `outsides`, `volume`, `whole-surface` |
| R7 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Common axis along Z, flange end face of the bushing at Z = 0, oil hole towards +X.

Overall size of a correct part: 32 × 32 × 40 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-journal-assembly your-part.step`.
