# Maple R10: original PO seedling at frame 74

The archive is a native Blender 4.3.2 viewport evaluation at the authored **Cotyledons in the light** marker. The pinned [Maple R10 editable master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/c18a4c6a02b887535bb15e695cc252eaa9f68a58/assets/tree-birds/tree/reconstruction/r10/maple/Master/Maple-Where-the-Toes-Hold-R10-Rebuilt.blend) is not duplicated or modified.

The original packed author guide and witness ledger identify the PO camera, the origin scene, the Whole origin portrait layer, and 390 × 844 pixels. This run selected that author-provided route in memory only. The OA landscape and the later PL established-tree route are different. No camera refit, crop, geometry edit, timeline replacement or background reduction was made in Blender.

There are 12 direct actors and 12 geometry buffers: inherited shaft, both cotyledons, actual plumule, primary root and seven side roots. The above-grade plant reaches about 88.9 mm above source zero and its full evaluated mesh bounding boxes pass the original PO camera gate. The eight subgrade meshes are archived separately from that framing claim. Soil, background, seed husk and detached litter are not exported. The archive retains four original material slot labels and actual per-face assignments, not procedural shaders or lighting.

## Format and reproducibility

The ZIP holds stage.json (camera, coordinate system, material and geometry tables), actors.ndjson (original object identities, native row-major world matrices and effective slots), and little-endian mesh streams for position, corner normals/UVs, loop triangles and face material indices. Native XYZ is in metres, +Z up. See receipt.json for exact pins, limits and offline readback.

Run only on a compatible managed Linux host with the exact pinned Blender binary, libseccomp and procfs. A fresh working copy must not contain the finished output or a prior log. Keep the pinned master unchanged. For the guarded single frame:

    timeout --kill-after=4s 140s python3 -I -B guard_maple_r10_po_f074.py --execute-once /absolute/path/to/pinned-master.blend

This is a source geometry archive, not a render, .blend, glTF or app asset drop. No pixel occlusion, soil contact, mesh attachment intersections, growth sequence, material appearance parity, device performance or app integration was verified.
