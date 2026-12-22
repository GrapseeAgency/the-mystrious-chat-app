# Maple R10 f760: exact source batching, not an app renderer

This source companion reads the [sealed original f760 archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5ea358ea4032cbf1ee4624eb4f0b4992099045dc/assets/tree-birds/tree/reconstruction/studies/maple/r10-pl-f760-established-archive). Both camera views are of the same pose. The original author PL optic is unchanged and still crops. The separately labeled wider preview camera is analytically derived; it is not PL, a changed plant age, or an in-app component.

The packet joins 746 individually addressable one-used-slot Cortex meshes into **three** 16-bit-index batches. Per-vertex actor tags select the exact original float32 actor matrix. It preserves all original ordered triangle position/normal values inside their exact material-slot draws. The 1,349 genuine instances remain instanced. The independent packet decoder recovered 2,189 actors, all 4,163 original actor/slot combinations and 5,775,518 occurrence triangles. Native material labels and DATA/OBJECT slot links survive; appearance and world scenery do not.

| Structural draw plan | Draw records |
| --- | ---: |
| Ordinary GLB, once per actor and material slot | 4,163 |
| Combine same-prototype instances only | 1,292 |
| Same-prototype instances plus the three Cortex batches | 549 |

These are draw descriptors, not measured device frame rates or GPU calls. Annual wood 4 and 3 are the largest exact resident buffers, 10,441,488 and 4,923,552 bytes before headers/gzip. Each was already one draw, so batching cannot erase their geometry cost. The generated packet was 31,842,605 bytes raw and 11,787,749 bytes with gzip level 6. A same-geometry ordinary GLB was 32,362,408 bytes raw and 11,250,185 with that same codec. No decimation, transforms baked to a different coordinate grid, fake zoom-growth, or retained large binary.

## Reproduce or consume locally

Rejoin the original archive first with its published segment assembler. Keep f760-review-cameras.json beside this packer. Both inputs are hard-pinned. Python 3.13 with NumPy 2.2.4 was used for the independent source-only check; full packet output is bounded at 40 MiB.

    python3 -I -B pack_maple_f760_lossless_batches.py f760-R10-Established-Geometry-Not-Profile.meshzip verify
    python3 -I -B pack_maple_f760_lossless_batches.py f760-R10-Established-Geometry-Not-Profile.meshzip emit local-review.bin.gz

A future reader can use the 16-byte little-endian header (AXMPGPU1, JSON byte count, buffer byte count) and verify stream hashes/offsets and the declared source bounds. It needs 16-bit actor tags, the declared 16-/32-bit indices, exact column-major float32 matrices, and true instancing. An illustrative WebGL2 matrix texture layout is 256 × 35 RGBA32F, using four texels per actor without assuming a 2,189-row texture. Bind the original or derived camera explicitly and keep their provenance labels. This is a new Maple source handoff, not compatible with an existing species-specific app asset loader. No viewer, native execution, render, app/device integration or performance result is included.
