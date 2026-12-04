# Six-station Geneva wheel

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-geneva-wheel` · advanced · mechanisms

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A six-station Geneva wheel with its axis along Z. The wheel is cut from a disc 60 mm in diameter and 6 mm thick. Six radial slots, 5 mm wide, are cut through the thickness and open at the rim. Each slot runs inward to a full round bottom whose 2.5 mm radius is centred 14 mm from the wheel axis. The slots are equally spaced with one pointing along +X. Midway between each pair of neighbouring slots the rim is cut away by a concave locking arc of 14 mm radius. The centre of each locking arc is 34.641 mm from the wheel axis (30 mm divided by the cosine of 30 degrees). On one side of the disc there is a concentric hub, 20 mm in diameter, standing 6 mm above the disc, so the part is 12 mm thick overall. A 10 mm bore runs through the hub and disc. No keyway and no fillets.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Disc 60 mm diameter, 6 mm thick | `single-solid`, `overall-size`, `wheel-section`, `volume`, `whole-surface` |
| R2 | Six 5 mm slots, equally spaced, one on +X, round bottoms centred 14 mm from the axis | `single-solid`, `overall-size`, `wheel-section`, `slot-bottoms`, `volume`, `whole-surface` |
| R3 | Six locking arcs of 14 mm radius centred 34.641 mm from the axis, midway between the slots | `single-solid`, `overall-size`, `wheel-section`, `locking-arcs`, `volume`, `whole-surface` |
| R4 | Hub 20 mm diameter, 6 mm above the disc | `single-solid`, `overall-size`, `hub`, `volume`, `whole-surface` |
| R5 | 10 mm through bore | `single-solid`, `wheel-section`, `bore`, `volume`, `whole-surface` |
| R6 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along Z, flat side at Z = 0, hub towards +Z, one slot along +X.

Overall size of a correct part: 59.7914 × 54.9638 × 12 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-geneva-wheel your-part.step`.
