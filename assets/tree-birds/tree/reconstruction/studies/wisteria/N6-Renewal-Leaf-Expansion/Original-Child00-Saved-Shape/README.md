# Wisteria Renewal 00: saved native leaflet and fold sources

This is a read-only extract from the unchanged [R10 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/132e22928a3ee7e3981af66b7e35f8f9a3cb076b/assets/tree-birds/tree/reconstruction/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend). It follows the saved Object `Renewal · arm0.side0.shoot0 · 00` to its original Whip parent and actual mesh. The [numeric receipt](saved-child00-cage.receipt.json) contains counts, motion magnitudes and hashes, not raw coordinate arrays or a rendered image.

- **Saved topology:** 1,102 vertices, 878 polygons, 3,480 corners; 17 separately connected lamina groups, 17 smaller midrib groups and one larger central rib group.
- **Authored shapes:** `Full form`, `Folded primordium`, and `Air · distal flex` are native keys. Comparing the first two saved arrays moves 991 vertices, up to 106.06 mm. The stored mesh positions equal `Full form`. The object has a modifier list and the key datablock has animation data; stored values are not a sample of evaluated f1016.
- **Field bounds:** `Awase · compressed unfolding vector` is stored as four packed bytes per point. No vector, colour transformation or meaning is inferred. Native left/right pairing, local anatomical bases, and Wisteria/Whip surface contacts are not proven by this extraction.

The optional [authored cup algorithm](../fold_native_lamina.py) is a separate creative source experiment, not the original animation and not validated against these saved cages. The exact previously authored shape deserves priority in any subsequent evaluation. Nothing here renders, saves or alters original Blender data.

To reproduce the [receipt](saved-child00-cage.receipt.json), use ordinary Python with `zstandard`, the byte-pinned original (104,719,949 bytes, SHA-256 `89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5`) and the [already-published SDNA helper](../../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py). The helper SHA-256 is checked before importing. From this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python read_child00_saved_leaf.py "$MASTER" \
  ../../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py |
  cmp - saved-child00-cage.receipt.json
```

That reads the saved data only. Do not supply this saved cage as an evaluated f1016 witness.
