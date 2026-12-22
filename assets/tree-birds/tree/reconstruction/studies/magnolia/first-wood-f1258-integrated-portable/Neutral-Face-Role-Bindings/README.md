# Magnolia f1258: exact original face roles as neutral renderer slots

The [exact integrated f1258 GLB](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/528b91526d6265b83c6dd6088de0d1c797ad52d2/assets/tree-birds/tree/reconstruction/studies/magnolia/first-wood-f1258-integrated-portable/) already preserves the original per-face role buffers. This optional recipe makes them usable as **standard glTF primitive-to-material bindings**, rather than private mesh extras a renderer would not normally read. The canonical geometry file is unchanged and is not duplicated here.

The two stipule meshes each get four primitives in original archived slot order. Every source triangle retains its source winding and receives its original face's slot; only display indices are grouped by role. The three fibre roles are original source labels, not guesses from RGB. The stem carries its one explicit archived wood role. The floor stays unbound, since the integrated portable source provides no authored floor slot label. Each material uses the same uniform neutral gray placeholder; no original shader, color, UV or lighting is invented or reproduced.

| Stipule half | Tawny stipule | Honey | Silver | Dusk |
| --- | ---: | ---: | ---: | ---: |
| A, original polygon counts | 2,664 | 1,884 | 1,758 | 900 |
| B, original polygon counts | 2,664 | 1,914 | 1,820 | 920 |

The actual in-memory serialized readback confirmed no new vertices or binary buffer bytes, unchanged positions, archival topology/role buffers, component world transforms, camera and scene membership. Total renderer primitive counts are **1 stem, 4 half A, 4 half B, 1 unbound grade**. No Blender, viewer, renderer or app was run.

Run the optional converter with the exact published integrated GLB:

```sh
python bind_f1258_neutral_face_slots.py Orchard-f1258-First-Wood-Stipule-and-Grade.glb \
  --new-neutral-role-glb NEW_NEUTRAL_ROLE_VARIANT.glb
```

Omit the output option for only the verified receipt. The converter uses only Python's standard library and never overwrites an existing file.
