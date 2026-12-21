# Yoshino R11: Where the first leader meets the trunk

A source study of the original editable wood junction, not a new tree or render. The small living-cortex collar bridges the trunk and the growing shoot above it. In the stored geometry, it is a single closed 176-vertex shell with eight courses of 22 vertices.

| Original wood surface | Collar edges crossing it | Distinct wood faces |
| --- | ---: | ---: |
| `TRUNK` | 37 | 11 |
| `Scion \| extending apical tip` | 39 | 7 |

Counts are strict interior edge-to-face intersections in the stored cages, before modifiers. Each counted edge intersects the same donor face under both quad diagonals. N-gon cap intersections, diagonal contacts, and edge endpoints do not earn credit. This verifies overlap with both actual wood pieces, not a closed union between three meshes.

The original collar modifier has separate 14 mm raycasts against those same named objects. The saved graph uses the hit results and the collar's course field and ramps its effect over frames 1–6. The original scion modifier also narrows only the first eleven heel vertices toward their own ring center. This is evidence of how the junction was authored; it does not measure the finished evaluated contact at f52 or at any later pose. There is no lighting, still, motion continuity, whole-tree, or app proof in this study.

## Reproduce

Use the exact [published R11 Profile master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/c1730ce0712c385bc1778e29a13493690ae19f9a/assets/tree-birds/tree/reconstruction/r11/blossom/Master/Yoshino-R11-Optional-Profile-AgeFit-NoRenderedGizmo.blend) (89,299,148 bytes, SHA-256 `ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053`). Run Python 3.11+ with NumPy and zstandard, without `-O`. The script reads the master as binary data and writes only JSON to stdout. It does not open Blender, evaluate the scene, or edit any asset.

```sh
python audit_first_leader.py /path/to/Yoshino-R11-Optional-Profile-AgeFit-NoRenderedGizmo.blend
```

- Reproducer SHA-256: `6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235`
- Receipt SHA-256: `82546213d42af4b78cd82da1f142522db89b227da76a5b4a5a82183a44df361e`
