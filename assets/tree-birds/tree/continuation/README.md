# Larger Autumn Tree: editable offline preview

This is an **authored synthetic continuation**, not a replacement for the published sapling, a production Profile asset, a biological forecast or a claim of complete seasonal growth. It retains the earlier lineage and organ IDs and adds editable branches and attached leaf organs after synthetic day 720. No bird, native screen or service requires this preview.

- [Larger fixed-camera render](figures/larger-crown.png)
- [Growth pose with the local clearance correction](figures/growth-1080.png)
- [Measured leaf projection comparison](evidence/projected-leaf-comparison.json)

The screenshots show real output from the editable scene. In Blender each leaf has a stable object ID and can be edited individually. Identical starting shapes can share mesh data for memory efficiency; select the leaf and run `source/make_leaf_unique.py` before changing its vertices or shape keys.

## Reproduce

Requires Python 3 with NumPy and Blender 4.3.2. Run from the repository root:

```sh
bash assets/tree-birds/tree/continuation/rebuild.sh /path/to/new-output 1080
```

Choose `1080`, `1440` or `1800`. The script reads pinned synthetic input records, reproduces all authored dated pose checksums, creates the requested editable Blender file, applies that pose's clearance, and independently checks its evaluated lamina triangles. The gzipped inputs are chunked for transfer; the runner joins them in order. It uses the original adjacent stage and leaf prototypes. Output scenes have no network, external texture or account dependencies.

## Release boundary

Independent still checks found no leaf intersections at 1080, 1440 or 1800. The same local day-1080 correction clears its six-leaf component at 1079 and 1081, but unrelated intersections were present in these baseline neighboring samples. No swept, windy or full-timeline clearance follows from these checks. Newly authored leaves unfold; full seasonal shedding and renewal of those leaves is not yet modeled. The larger crown is fuller but is still a draft. Do not turn on native Profile rendering based on the preview.

The existing [native tree contract](../../../../apps/native-profile-tree-v1.md) stays default-off. Autumn remains the intended free/default tree. Premium variant choice must be validated in the existing server-side, verified membership flow, with a fresh owner choice, no local entitlement override and no change to per-visitor Tree grants. Expired membership must not erase growth history or leak membership details to a visitor. Species selection and mobile integration are not shipped here.
