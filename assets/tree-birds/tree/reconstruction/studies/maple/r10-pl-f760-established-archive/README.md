# Maple R10 PL f760: original evaluated geometry, archival only

The original authored PL camera at frame 760 does **not** fit this tree to its 390 × 844 portrait. This packet preserves the same original evaluated wood and foliage anyway as editable-by-decoder source data. It is not a Profile stage asset, replacement optic, rendered image, or application integration.

One guarded offline Blender 4.3.2 run used the original Maple | Between the Lobes scene, Whole maple portrait layer, and exact evaluated PL f760 camera knot. The original is pinned [here](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/c18a4c6a02b887535bb15e695cc252eaa9f68a58/assets/tree-birds/tree/reconstruction/r10/maple/Master/Maple-Where-the-Toes-Hold-R10-Rebuilt.blend). No source modification, view crop, reframe, invented geometry, dependency pruning or rendering was made.

The archive has 2,189 admitted native occurrences: 840 direct meshes and 1,349 instances. It stores 880 geometry buffers (730,132 prototype vertices and 1,370,920 prototype triangles). Instances retain the same original prototype references, world transforms, owner IDs and persistent ID tuples rather than expanding copies. It retains per-face material indices, the 23 original effective slot labels and corner normals; no UV streams were present. Native shader graphs, background/soil, auxiliary non-admitted tissues, rendered pixels, and measured branch/contact or occlusion are not represented.

## Observed original camera result

Projected evaluated native triangle surfaces reach X −2.338571 to +2.024871 in normalized device coordinates, more than twice the allowed ±0.96 on each side. Y and depth fit. Removing only the explicitly named buried-tip group from the advisory metric changes neither X extremum. This is real geometry beyond the frame; the earlier AABB conservatism is not the cause of the verdict. No Profile framing pass is claimed.

## Exact segmented distribution

The full archive is **not** included as a duplicate file. Seventeen numbered binary parts under parts/ preserve all 19,823,495 original archive bytes without changing compression or geometry. The ordered archive-parts.json records each byte offset, count, SHA-256 and Git blob ID and pins the full archive identity. The independent rejoin proof records matching the exact original bytes and verifying all ZIP CRCs.

After obtaining every binary part unchanged in the same layout as this README, rebuild the archive into a separate, existing directory. The assembler refuses unexpected parts, incorrect order or digests, unexpected final bytes, and overwriting:

    python3 -I -B assemble_archive.py /existing/output/f760-R10-Established-Geometry-Not-Profile.meshzip

## Archive format

Open stage.json and actors.ndjson inside the meshzip to find the full original camera matrices plus reusable geometry streams, named actors, effective slots and row-major native world matrices. Binary streams are little-endian in native Blender metres, +Z up. The ZIP is 19,823,495 bytes with 78,755,797 expanded bytes; the attached receipt records exact source, member and result verification. No duplicate master or private diagnostic is included. A matching Linux host with the pinned Blender, NumPy and libseccomp can deliberately select archival-geometry via the pinned guard, using a fresh copy without previous logs or output:

    timeout --kill-after=4s 140s python3 -I -B guard_maple_r10_pl_f760_envelope.py --execute-once /absolute/path/to/pinned-master.blend archival-geometry

## Optional future custom preview

A separate renderer could keep the instanced model and retain the original PL camera as reference metadata, then explicitly create a new custom overview camera. Starting from the same view direction and measured source bounds, the current 3.055 m horizontal width would need to grow to at least about 6.944 m for a centered 2%-margin custom fit; reproject the full triangle envelope before accepting. This is an analytic starting point, not an authored camera, render recommendation accepted by the user, or an in-app implementation. Keep a custom preview explicitly labeled and never overwrite or quietly substitute it for PL.
