# Yoshino R11: original stored wood growth anchors

Four neutral meshes show the original woody scaffold changing from one narrow
stem to developed branching. All use the same authored XYZ basis, Z up, and
original scale. Load them as separate shapes and compare one at a time without
per-shape centering, rescaling, or framing. These are source geometry ages at
authored clock coordinates, not biological years, rendered silhouettes, or
any evaluated scene pose.

| Original clock frame | Exported original wood cages | Vertices | Polygons | Top of stored wood (scene units) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1 | 374 | 376 | 0.552 |
| 49 | 1 | 374 | 376 | 1.646 |
| 454 | 5 | 597 | 556 | 5.366 |
| 859.2738037109375 | 331 | 16,269 | 14,905 | 7.572 |

The producer checks all 1,503 original `01 Woody organs` actors at each
anchor. It copies an original noncollapsed absolute KeyBlock only when its
actual scalar clock selects that saved position exactly, using the stock
[Blender 4.3.2 absolute mesh-key rule](https://github.com/blender/blender/blob/v4.3.2/source/blender/blenkernel/intern/key.cc#L1392-L1416)
and original linear KeyBlocks. Every non-exported actor is accounted for:
either it selects one single-point key, or every possible adjoining stored
key is the same single point bit-for-bit. No off-key wood surface, rounded
subframe, inferred hidden geometry, new branch or moved seat is substituted.
This says nothing about original visibility, contact or branch deformation
after modifiers. Source-clock frame 874 was not selected: Blender's float32
divide-by-100 does not select the exact trunk key there.

Decompress each file once as standard gzip. PLY is binary little-endian
float32 XYZ with original polygon loops and a per-face `source_part` index.
The zero-based index matches the [published adult wood endpoint
catalog](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/46bd11f602bcb2717f8701a71c013f18f5c17d5c/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints).
The receipt includes original part keys, complete exclusion ranges, and
compressed and raw PLY hashes. Reproduce with the exact R11 Profile master
and the [pinned original source reader](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/blossom/first-leader-cortex/audit_first_leader.py):

```sh
python export_original_wood_age_anchors.py EXACT.blend audit_first_leader.py EMPTY_DIR
```

No nursery/fan/root extras, leaves, flowers, birds, soil, shading or app
behavior are implied. Later-age wood is still a partial collection of the
original tree, not a whole-plant delivery.
