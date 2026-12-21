# Yoshino R11: original mature wood bark assignments

This sidecar records the original bark slots and stored source fields for the
1,503 parts in the [exact endpoint PLY](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/46bd11f602bcb2717f8701a71c013f18f5c17d5c/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints).
It duplicates no wood geometry. The producer admits a part only after matching
its original final KeyBlock XYZ bytes and every ordered polygon loop and
`source_part` ID against that published PLY.

The 1 trunk scar material, 214 warm-gray bark parts and 1,288 fine reddish
branchlets all resolve to original mesh slot zero, with no object overrides.
The original trunk stores explicit zero face indices; the other parts have
implicit zero faces. The two original cork vectors travel with all 1,503
parts. The sidecar also preserves nine `yd_union_reference` point fields,
one trunk `rest_bole` point field and ten original bark arc-length corner
fields. A missing field remains missing. Original material names are identity
labels, not invented replacement materials.

After gzip decompression, read eight bytes as an unsigned little-endian
header length, then that many UTF-8 JSON bytes, then the stored field payload.
Look up each part by the original zero-based face `source_part`. Point fields
follow original part-local vertex order; corner fields follow each part's
original polygon loops. Each field supplies its byte offset relative to the
start of the payload, float scalar count and exact SHA-256. Interpret
components and domains using the header's field table. Do not reorder or use
these data on a retopologized mesh without an authenticated correspondence.

All three original materials reference `Yoshino | cork lines`, whose saved
attribute inputs and procedural lenticel node identities appear in the
receipt. No shader was copied or run. In particular
`yd_union_wood_blend` is read by two original material groups but is not
stored on these meshes. Do not supply a default to claim shader parity.
This package provides source-space inputs for a later bark study, not
photographic color, visible lenticels, or an evaluated tree pose.
