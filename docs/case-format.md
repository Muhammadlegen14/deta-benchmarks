# Case format

A case is a folder `benchmarks/<level>/<id>/` containing:

| File | Purpose | Edited by hand |
| --- | --- | --- |
| `case.json` | The specification. Source of truth. | Yes |
| `SPEC.md` | Readable version of the specification | No, generated |
| `reference.step` | One correct solution in the documented frame, AP214, millimetres | No, generated |
| `preview.svg` | Line drawing | No, generated |

`case.json` is validated against [case.schema.json](../src/deta_benchmarks/schema/case.schema.json). Lengths are
millimetres.

```json
{
  "schema_version": 1,
  "id": "easy-spacer-bushing",
  "title": "Plain spacer bushing",
  "level": "easy",
  "domain": "fasteners and spacers",
  "tags": ["turned", "through-hole"],
  "prompt": "A plain round spacer for an M10 bolt: ...",
  "frame": {
    "description": "Axis along Z, one end face at Z = 0.",
    "min": [-10, -10, 0],
    "max": [10, 10, 15]
  },
  "requirements": [{"id": "R1", "text": "Outside diameter 20 mm"}],
  "checks": [{"id": "single-solid", "type": "solid", "verifies": ["R1"], "count": 1}]
}
```

`frame.min` and `frame.max` are the bounding box of a correct part in the frame. An optional `tolerances` object
overrides `length_mm`, `position_mm`, `relative` or `surface_mm` for the whole case.

The system under test receives `prompt` followed by a fixed paragraph of output rules, which
`deta-bench show <id>` prints.

## Checks

Every check has an `id`, a `type` and a `verifies` list of requirement ids.

**`solid`**: `count`, the number of solids.

**`size`**: `size`, the X, Y and Z extents. Optional `tolerance`.

**`volume`**: `value` for the total, or `bodies` for a list ordered from the largest body to the smallest.
Optional `relative_tolerance`.

**`rounds`**: `kind` is `hole` (material outside the surface) or `boss` (material inside). `features` lists:

| Field | Meaning |
| --- | --- |
| `from`, `to` | Points on the axis at the two ends of the feature. Their order does not matter. |
| `diameter` | For a cylinder |
| `diameter_from`, `diameter_to` | For a cone, at each end |
| `coverage` | Accepted fraction of a full turn, default `[0.9, 1]`. Use `[0.45, 0.55]` for a half round. |
| `open_ended` | `true` to compare the axis and diameter only |

Where a hole meets a curved or sloping surface, its end is the furthest point that the cylindrical surface reaches. With
`"exclusive": false` the check ignores additional full features. Optional `tolerance` and `position_tolerance`.

**`probes`**: `lines`, each with `origin`, `direction` and `solid`, the list of `[enter, leave]` distances from the
origin along the direction. Distances may be negative, because the whole line is tested. Avoid lines that touch an edge
or run along a face.

**`section`**: `origin` and `normal` of a plane, and the `area` of material it cuts. Optional `relative_tolerance`.

**`gap`**: `distance` between exactly two bodies. Optional `tolerance`. Contact and overlap always fail.

**`surface`**: `reference`, always `"reference.step"` in the same folder. Optional `tolerance`, the largest allowed
distance between the two surfaces. The measured values are `added_mm` (surface that the reference does not have) and
`missing_mm` (reference surface that the submission lacks).

## Report format

`report.json` contains the suite fingerprint (which covers the case files and the reference parts), package versions, a
summary by level, and for every case the status (`pass`, `fail`, `missing` or `error`), the SHA-256 of the submitted
file, the pose used, and each check with its measured and expected values. It contains no local paths, user names or
host names.