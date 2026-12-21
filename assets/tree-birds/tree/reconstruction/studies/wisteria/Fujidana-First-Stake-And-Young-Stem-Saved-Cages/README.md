# Fujidana: the first split stake and young vine

[Open the standalone neutral GLB](nursery/Wisteria-First-Stake-and-Young-Stem-Saved-Cages.glb) to inspect the original young stem and its first cedar stake at full object scale, in their independently stored original scene placement. The stem reaches **2.331 m** above the scene origin and the stake **2.160 m**. This is distinct from the [mature cedar and central braid cages](../Fujidana-Mature-Cedar-And-Braid-Saved-Cages/README.md). The two studies are not co-registered for overlay or animated growth.

The vine is the original 1,464-vertex `A · stem` mesh, using the exact saved `Year 4.00` shape payload, not its later `Full form` basis. The source shape action has its single full-weight key at **f210.84774780273438**; all 63 other saved relative shape weights are zero there. Both actors have matching authored viewport/render visibility at that time. The original 8-vertex `Fujidana · first split stake` cage keeps its native saved unparented position and rotation. Both share the original authored metre basis; glTF uses a proper Z-up to Y-up axis conversion. All 1,472 original position indices and 1,448 source polygons are represented in 2,936 deterministic portable triangles with two original material-role assignments and neutral display colors.

These are **saved source shapes**, not a Blender evaluation at f210.85 and not the separately evaluated f217 nursery study. The original stake modifier, loose loop curves, roots, foliage, soil, studio support, and original shaders are excluded. The stem and stake are shown together but no seating, ties, physical support, or below-origin ground are certified. No viewer or renderer was run.

The [receipt](nursery/first-stake-vine.receipt.json) records the exact cage hashes, roles, authored transforms, visibility and bounds. The [producer](assemble_first_stake_vine_cages.py) uses the [immutable R10 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/132e22928a3ee7e3981af66b7e35f8f9a3cb076b/assets/tree-birds/tree/reconstruction/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend), the published [SDNA reader](../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py), and the [existing neutral mesh exporter](../N6-Renewal-Leaf-Expansion/Original-Child00-Saved-Shape/Portable-Study/export_saved_child00_glb.py), SHA-pinned in source. Run with ordinary Python and the reader's Python zstandard dependency; the producer reads its GLB accessor bytes back before writing in a new folder. No original asset is modified.

```sh
PYTHONDONTWRITEBYTECODE=1 python assemble_first_stake_vine_cages.py \
  "$MASTER" "$SDNA_READER" "$NEUTRAL_EXPORTER" "$NEW_OUTPUT_FOLDER"
sha256sum -c SHA256SUMS
```
