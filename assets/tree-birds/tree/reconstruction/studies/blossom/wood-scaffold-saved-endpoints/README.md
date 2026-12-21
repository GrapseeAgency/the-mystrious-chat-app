# Yoshino R11: original wood scaffold at saved growth endpoints

This neutral PLY preserves the exact final absolute shape-key coordinates of
all 1,503 objects in the original `01 Woody organs` collection: the trunk
and its stored wood scaffold, 116,419 points and 108,157 original polygons.
The mesh is expressed in the original XYZ basis without centering, rotation,
scaling, joining, or branch generation. Face `source_part` indices refer to
the original object order in the receipt; importing software may ignore that
optional property without changing the geometry.

The ordinary stored meshes of the eight primary limbs collapse to their saved
graft points. The exporter uses the original final tissue-growth KeyBlock for
each object instead, verifying the unmodified local absolute shape-key action
ends at that saved key. The latest recorded endpoint keyframe among these
local actions is 1320. The export is **not** a measured evaluated scene at
1320 or a new timeline: crown adjustments, wind/lattice and other modifiers,
physical seats, visibility and appearance remain outside this source study.

Other collections, including fan actors, root-detail extras, blossoms, leaves,
birds and soil, are not included. This is not the complete adult tree, a
seasonal render, or an app asset.

Reproduce from the exact R11 Profile master at commit c1730ce0712c385bc1778e29a13493690ae19f9a
and the pinned `audit_first_leader.py` from the original first-leader study:
```sh
python export_stored_wood_endpoints.py /path/to/R11-Profile.blend /path/to/audit_first_leader.py EXISTING_EMPTY_FOLDER
```

## Download format

The PLY and full object-index receipt are stored as standard lossless gzip
files (`gzip -n -9`, no filename or timestamp header). Decompress each once:

```sh
gzip -dk Yoshino-R11-wood-scaffold-saved-endpoints.ply.gz
gzip -dk wood-scaffold-saved-endpoints.receipt.json.gz
```

Original PLY SHA-256: `45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4`.
Original receipt SHA-256: `dd34181bc60eb8f4b68cec39bbd74205138e844b8419e0fd6c7bcc4d9e13152f`.
