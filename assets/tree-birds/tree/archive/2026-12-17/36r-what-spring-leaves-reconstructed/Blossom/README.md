# Yoshino · What Spring Leaves (Reconstructed)

This revision was authored again from the exact published [Yoshino · Leaf Yield](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/78c490aef4092113a7af781df1d9928ccc8189c5) Studio and Profile files. The earlier unpushed What Spring Leaves files did not survive a workspace interruption. This is a new revision, **not** their byte-identical recovery. The old checksums were not reused as outputs.

The retained native recipe changes only the three original groups of petals after their existing descent is complete. Local cover and elapsed time change how ground petals fade and warm in color, with a different arrangement in the next spring. The original bud placement, trajectories, landing locations, autumn leaf carry, terrain, same tree, age/season calendar, and cameras are not replaced. No new blossom or ground instance bank is added.

## Whole tree and verification

The same graft retains its original leading stem and permanent axes from its smallest existing stage to the established orchard crown, with bloom before the main leaf canopy, mature autumn loss, a bare crown, and flowering and leaf-out again. The wood/season measurements are made on the edited Studio itself. They measure permanent wood and foliage fields, not every individual leaf or the entire visible canopy. The profile master keeps the original 390 × 844 optics. It intentionally crops part of the mature crown and is a Blender view, not a live app.

Read `Audit/Retained-Benchmark-Comparison.json` for the comparison against the earlier diagnostics, including the same spring timing and source positions. The sealed `Audit` folder also has independent reopened-geometry checks for both exact files, the whole-tree readback, and the temporary image comparison receipts. The input and new-output hashes are in the build records, with file-integrity checks in `SHA256SUMS`.

For both exact editables the targeted diagnosis reproduces the earlier observed late-spring numbers:

| Frame | Leaf Yield near-ground instances | Reconstructed |
|---:|---:|---:|
| 1447 | 9,809 | 10,784 |
| 1453 | 4,595 | 5,759 |
| 1688 | 9,898 | 10,953 |
| 1694 | 4,639 | 6,023 |
| 1702 | 309 | 309 |

At frame 1688 the sheltered group goes from 8,824 to 10,007 and the open-radius group goes from 82 to 54. These are evaluated instance counts based on origin radius/height, not verified contacts or experimental decay rates. The modeled plant starts at a graft, not a germinating seed. Parts of the established calendar are compressed, close intersecting foliage/grass is not collision-solved, and the native samples are not exhaustive.

## Reproduce

Use Blender 4.3.2 with OpenImageDenoise for the temporary stills. Keep all exact inputs unchanged. With the corresponding Leaf Yield source open, run `Source/spring_litter.py -- save <new .blend> <build receipt .json>`; the authoring step rejects any differently hashed source and any existing destination. Then run `Source/audit.py -- exact <corresponding .blend> <new audit .json> <open|first|return>` in a separate process from the reconstructed body. `Source/whole_tree.py -- <new audit .json>` reads the reconstructed Studio's geometry and seasonal field changes without saving it. `Source/capture.py` uses a temporary matched lens for the ground review; no new permanent camera or native media is part of this release.
