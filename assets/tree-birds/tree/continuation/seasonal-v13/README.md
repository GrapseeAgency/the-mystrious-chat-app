# Editable seasonal research checkpoint v13

This additive checkpoint preserves **three dated editable Maple-style scenes**, not a finished tree or an app release. It does not alter the earlier nine-sample continuation, native Profile, birds, or other species.

## Replay

From a checkout containing the existing tree assets, with Blender 4.3.2 and Python 3:

```sh
python3 assets/tree-birds/tree/continuation/seasonal-v13/rebuild.py /absolute/new/output-directory 1700
```

Supported static dates: **1700, 1777, 1793**. Each run verifies checksummed pose parts, source scripts and existing stage/prototype dependencies before producing `editable.blend`. The output contains individually addressable leaf/wood objects, stable organ/node IDs, editable meshes and leaf shape controls. Shared prototypes can be made single-user in Blender for independent edits. No output is installed in the app.

The dated JSON inputs expose actual woody rings, node frames and leaf cohorts for editing. They are fixed research snapshots, **not a complete general-purpose growth simulator**. The included cohort source documents the authored seasonal rule; regenerating arbitrary dates is not claimed by this entrypoint.

## What was checked

Historical exact-scene receipts for all three dates report zero detected lamina crossings and zero coplanar/near-coplanar pairs at the detector's documented tolerance. Replaying computes these again from evaluated geometry. Same station-facing/rest policies are applied across the three dates; there is no date-specific fitting in this entrypoint.

## Important unresolved limits

- **Day1688 fails** with the exact pair list in `evidence/known-boundary-failure.json`. It is intentionally not offered as a passing replay.
- Zero sampled lamina contacts does not establish continuous motion clearance, wind safety, blade–wood/petiole clearance, branch union or structural loading.
- The season schedule is an explicit **180 modeled-day research cycle**, not location/calendar behavior or botanical calibration. Autumn is a season, not a separate species. The geometry is synthetic Maple-style art, not independently cultivar-calibrated Japanese Maple.
- Later trunk/scaffold, station redistribution and growth candidates remain held separately and are not included here.
- Profile activation, mobile rendering, bird mounting and whole-tree acceptance remain out of scope for this checkpoint.

Input files and geometry scripts are project-authored. No reference photos or private sketches are redistributed.
