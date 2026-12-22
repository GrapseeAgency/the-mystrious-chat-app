# Maple R11 f160: branching shoot review

Open the compact GLB with a standard glTF 2.0 viewer and select camera 0, **Derived separate f160 shoot review, not original PO**. The transparent PNG is a 390 × 844 neutral raster of exactly that geometry and camera, not a native Blender render. This is an independent, pre-modifier shoot: no roots, terrain, whole canopy, all-visible-actor claim, animated growth, or application fallback.

The [R11 original palmate shoot](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/91fa3a12d62130d1ac85a4501bd77c1508c82182/assets/tree-birds/tree/reconstruction/studies/maple/Original-Palmate-Shoot) and the [original seven-shaft f160 study](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/edd1f97ecfed4359f4a9a4da6c2f768628395076/assets/tree-birds/tree/reconstruction/studies/maple/Original-f160-Wood-Framework) share a source master, exact origin-stage clock and coordinate contract. The lower three shafts' positions and triangle ordering match byte for byte, so they are represented only once. The visible endpoint comes from all seven stored original wood actors plus leaves 04/05, each already shown to intersect the same native host petiole-to-stem. This does not newly verify all tissue attachment or collision between the additional branches and foliage. Nothing was welded, resized, bent, translated or grafted.

All 39 typed POSITION, NORMAL and original index draw-stream associations in the assembled GLB were independently read back against the two pinned inputs. It has 9 meshes, 13 draws, 9,226 vertices and 16,576 triangles. The diagnostic neutral material labels are retained, not their source shaders; the eleven original custom point fields on each leaf remain in the published source GLB (omitted here to reduce draw-only transfer). The selected analytical review optic fits all displayed surfaces. Its transparent final image contains 18,078 pixels at at least half alpha (5.49% of the viewport); actual image bounds are [60,52,331,792), top-left origin. This coverage is not an apples-to-apples comparison with f760 because this is a separate scope and optic.

For a genuine **next whole Profile stage**, the missing item is one original evaluated capture at a single authored time containing the complete rooted plant, all admitted branch wood and true mounted foliage, with matching instance lineage and transforms, actual attachments, complete above-grade camera fit and the original visible-layer/camera data. This R11 opening study must not be inserted into the R10 f74/f760 timeline or promoted as a finished tree.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I -B assemble_f160.py ORIGINAL_PALMATE.glb ORIGINAL_FRAMEWORK.glb EXISTING_EMPTY_OUTPUT_DIR
```

The two source inputs are hash-pinned and read-only, and no Blender evaluation is performed. The separate `receipt.json` records exact camera values and image/mesh hashes.
