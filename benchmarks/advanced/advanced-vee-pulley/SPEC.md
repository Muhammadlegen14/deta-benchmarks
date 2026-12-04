# Vee-belt pulley with web and keyed hub

<!-- Generated from case.json by scripts/generate_case_files.py. Do not edit. -->

`advanced-vee-pulley` · advanced · power transmission

<img src="preview.svg" alt="Line drawing of the reference part" width="420">

## Task given to the system under test

> A single-groove vee-belt pulley with its axis along Z. The rim is 80 mm in outside diameter and 20 mm wide, with its inside turned to 52 mm diameter. The belt groove is centred on the rim, 13 mm wide at the outside diameter, 11 mm deep measured radially, with a 38 degree included angle and a flat bottom. A flat web, 6 mm thick and centred on the rim width, joins the rim to a hub of 30 mm diameter and 28 mm length, also centred, so the hub stands 4 mm beyond the rim on each side. The bore is 14 mm through the full hub length. A keyway 5 mm wide runs the full length of the bore, towards +X, with its flat top 9.3 mm from the bore centreline, which makes 16.3 mm from the opposite side of the bore. Four 8 mm lightening holes go through the web on a 41 mm pitch circle, equally spaced, with one in line with the keyway on +X. No fillets or chamfers.
>
> Deliver one STEP file. Model the nominal dimensions exactly. Positions and directions given above describe how the features relate to each other. The finished part may be moved anywhere and turned in steps of 90 degrees about X, Y or Z, but not mirrored. Do not model screw threads. Add no features beyond those described, and leave edges sharp unless a rounding or chamfer is described.

## Requirements

| ID | Requirement | Verified by |
| --- | --- | --- |
| R1 | Rim 80 mm outside, 52 mm inside, 20 mm wide | `single-solid`, `overall-size`, `bores`, `rim-groove-hub`, `volume`, `whole-surface` |
| R2 | Central vee groove 13 mm wide at the top, 11 mm deep, 38 degrees included | `single-solid`, `rim-groove-hub`, `volume`, `whole-surface` |
| R3 | Central web 6 mm thick | `single-solid`, `bores`, `rim-groove-hub`, `volume`, `whole-surface` |
| R4 | Hub 30 mm diameter, 28 mm long, centred | `single-solid`, `overall-size`, `bores`, `rim-groove-hub`, `volume`, `whole-surface` |
| R5 | 14 mm bore with a 5 mm keyway towards +X, top 9.3 mm from the centreline | `single-solid`, `bores`, `keyway`, `volume`, `whole-surface` |
| R6 | Four 8 mm holes in the web on a 41 mm pitch circle, one on +X | `single-solid`, `bores`, `volume`, `whole-surface` |
| R7 | No other features: edges are sharp unless the task says otherwise | `whole-surface` |

## Coordinate frame and size

Axis along Z, mid-plane of the pulley at Z = 0, keyway towards +X.

Overall size of a correct part: 80 × 80 × 28 mm.

## Acceptance

Lengths and diameters ± 0.01 mm, positions ± 0.01 mm, volumes and section areas ± 0.1%, surface deviation up to 0.02 mm, unless a check in [case.json](case.json) sets its own limit. A submission passes only if every check passes.

Grade a file with `deta-bench check advanced-vee-pulley your-part.step`.
