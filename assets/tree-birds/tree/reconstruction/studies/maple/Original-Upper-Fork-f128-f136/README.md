# Maple: upper fork finds its leader

Two discrete original stored wood poses, f128 and f136, from the young origin scene. This study fills the missing age step between the earlier lower-fork study and the later f160 palmate shoot. It is not an extension after f160: the seven inspected original shaft positions at the f160 and f168 shape-key endpoints are identical.

Four actual wood actors are preserved per pose. The branch above `69992…` is `21eb…`; it carries the lateral `2a5d…` at Along 0.737 and the upper leader `2e31…` at Along 1. From f128 to f136 the leader's highest point rises **26.865 mm**, while the lateral rises only **0.0115 mm**. This is the authored continuation of a shoot past its lateral, not whole-tree scaling. Each pose uses an original shape key at exactly 1.0, and neither pose is repositioned, re-centered, or interpolated for the export.

Original mesh edge/surface intersections across the three declared joints pass on both poses. Strict child-to-parent hits are 10/16/10 at f128 and 10/16/7 at f136. The lateral also has 5/3 reciprocal hits; the other two pairs do not. Nonhost controls inside this specimen are zero in both directions. These are **stored source contacts before modifiers**, not a native evaluated weld, tree-floor connection, or leaf-seat proof. Do not infer that the complete study crown had only these actors, or that the unexported leaves and transient modifiers were reconstructed.

The GLB has two separate scene entries, each 768 vertices and 1,520 triangles with neutral wood material. There is no animation, foliage, render, final native visual claim, or app integration. Canonical originals are untouched.

Input: [R11 source master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend), 104,056,687 bytes, SHA-256 `9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1`. Use Python 3.12, NumPy 2.3.5 and zstd with long-window support. The producer reads the archive locally and writes output only to stdout/stderr:

```sh
python3 -I -B make_upper_fork_pair.py ORIGINAL_R11.blend > Maple-Upper-Fork-f128-f136.glb 2> receipt.json
```
