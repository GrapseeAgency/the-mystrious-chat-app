# Yoshino R11: neutral wood and litter reference

Load [original wood endpoints](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/46bd11f602bcb2717f8701a71c013f18f5c17d5c/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints)
and [original scene-basis weathered litter](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/f40f0acf51191505e081a9287e2c94a68487a6db/assets/tree-birds/tree/reconstruction/studies/blossom/original-weathered-litter)
as two independent layers. Their exact source master and XYZ basis match:
the wood actor positions already use the original unparented identity basis;
the litter's static authored parent was already applied to its PLY. Use
identity placements for both, with Z up. Keep each removable or hidden by
itself. Neither layer should be independently centered, fitted or rescaled.

This directory contains only the reference manifest and local loader, not a
second copy of any geometry. Download the two inputs named for each enabled
layer in the manifest. Pass the folder containing each original pair:

```sh
python compose_neutral_reference.py --wood-dir WOOD --litter-dir LITTER
python compose_neutral_reference.py --wood-dir WOOD --litter-dir LITTER --format obj > neutral.obj
python compose_neutral_reference.py --litter-dir LITTER --layer litter --format obj > litter-only.obj
```

Default output is a verified JSON placement plan. Optional OBJ streams both
enabled named objects without materials, triangulation or an axis swap.
Wood `g wood_part_NNNN` maps to the original receipt's zero-based part
index. The exact native-basis PLYs and receipts remain canonical. This loader
requires Python 3.8+ standard library only and has no renderer or network
dependency. A manifest-aware consumer can use the original PLYs directly
without generating an OBJ.

The wood consists of saved local shape endpoints, not an evaluated shared
frame. The litter is static habitat, not evidence of floor height, ground
contact or native visibility. The original adult station atlas is referenced
only as separate unplaced data; no buds, flowers or living leaves are added.
This composition is not a complete tree, native preview, or app asset.
