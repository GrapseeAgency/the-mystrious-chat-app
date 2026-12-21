# Yoshino R11: adult stored organ station atlas

A spatial input table for the same original R11 master as the [saved wood
scaffold](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/46bd11f602bcb2717f8701a71c013f18f5c17d5c/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints).
It preserves 19,824 bud-bank rows, 19,824 flower-bank rows and 35,521 leaf-bank
rows. All saved adult bud and bloom rows share the same stored point positions,
parent scalars, roll and other captured columns; their template collections
remain distinct. Shared columns are stored only once if byte-identical.
This is not a bag of scene instances, a placement transform, a seasonal
schedule or a render. Other foliage banks are not included.

After standard gzip decompression, read an unsigned little-endian 64-bit
header length, that many UTF-8 JSON bytes, then the binary columns. Each
column entry gives its offset relative to the first payload byte, shape,
little-endian scalar type and SHA-256. The matching original adult wood
catalog is referenced by source and count; the numeric parent column is not
an independently validated one-to-one join to catalog order.

Do not use raw station points as terminal geometry placement. The missing
evidence is a native per-row occurrence selection and final world-transform
census through the original Geometry Nodes and lattice. This atlas contains
no visible-count, attachment, photography, or app claim.
