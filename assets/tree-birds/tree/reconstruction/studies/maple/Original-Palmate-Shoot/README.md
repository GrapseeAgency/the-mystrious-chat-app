# Maple R11: original palmate shoot at f160

This study isolates three connected sections of the original Japanese maple stem and two seven-lobed leaves from *Maple | Where the Wing Fell · origin*. It uses the authored frame 160, not a transition between the cotyledon and lower-fork studies.

The two original petioles meet the same live stem. The source audit found 10/7 and 8/6 contact edges (leaf → wood / wood → leaf); the decoded GLB independently preserves both contacts and the two stem joints. The extra leaf that contacted more than one stem is intentionally excluded.

| Scope | Verified |
|---|---|
| Geometry | 5 objects, 8,458 vertices, 15,056 triangles |
| Source leaf roles | 294 living-petiole, 6,624 lamina, 88 hair triangles per leaf |
| Leaf data | 11 original point attributes per leaf, carried with source names and type/hash provenance |
| GLB | 1,361,912 bytes; SHA-256 `e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7` |

## Reproduce

Use the [pinned R11 Blender master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend). It is 104,056,687 bytes, SHA-256 `9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1`; Git blob `dfd0836dffa50cb7ebb8ff1be839072fd83966c5`. Python with NumPy 2.3.5 and system `zstd` reads the serialized authored geometry without opening Blender. The independent decoder uses pygltflib 1.16.5.

```sh
python3 -B maple-f160-palmate-export.py pinned-R11.blend \
  > Maple-R11-f160-original-palmate-shoot.glb 2> author.receipt.json
python3 -B verify-f160-palmate.py < Maple-R11-f160-original-palmate-shoot.glb
```

Materials are neutral, not the native shaders. This is a discrete geometry study, not a whole tree, native render, ground-contact test, animation, or app asset. The separate f89 triangular blade-to-stalk contact remains on hold; nothing in this study resolves it.
