# Recovered tree authoring checkpoints · 2026-12-12

These are additive research archives for Anuxeve. They do not replace the existing authoring packages or change the app. They are recovered Library copies, not a complete snapshot of the original jobs.

| Study | Source pack | Native editable files |
| --- | --- | --- |
| Blossom (Sakura/Yoshino) | `source/blossom-yoshino-source.tar.gz` | Nine structural scenes and one autumn motion scene |
| Magnolia V46 | `source/magnolia-v46-source.tar.gz` | No V46 `.blend` was in the recovered handoff. The source archive contains motion, scene and Blender authoring scripts with sampled receipts. |
| Maple V40 | `source/maple-v40-source.tar.gz` | The V40 archive contains source and static-scene receipts, not native Blender scenes. |
| Maple V38 | `source/maple-editable-v38-source.tar.gz` | Exact editable scenes for 1688, 1700, 1777 and 1793. These are V38, not V40. |

Run `python3 restore_editable.py ./restored` from this directory to verify the stored payload and assemble the large Maple files into native `.blend` files. It requires only Python 3 and does not run Blender or execute archived source. Extract the relevant source archives from `restored/source/` into `restored/editable/` so the source and native scenes share their original relative paths. Every native scene here reopened in Blender 4.3.2 with script autorun disabled. Local-only weak-reference path strings were replaced with relative names in three Yoshino copies; scene, object and action counts and render properties were unchanged. Historical QA receipts still describe their original inputs; use the checkpoint manifest for published file hashes. This is not continuous collision, wind or production-device qualification. Failed Maple V41 candidates and unrecovered Wisteria work are excluded.
