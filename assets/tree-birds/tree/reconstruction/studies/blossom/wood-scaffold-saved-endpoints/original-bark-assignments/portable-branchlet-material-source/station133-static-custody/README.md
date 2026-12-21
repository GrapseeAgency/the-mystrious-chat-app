# Station 133 static custody (Yoshino B01.1)

This read-only auditor checks a supplied derivative, its author receipt, and
three pinned portable inputs: the original branchlet shader descriptor, the
wood endpoint PLY, and the bark field sidecar. It uses Python and
`zstandard`, not Blender or an original master.

```text
python audit_station133.py DERIVATIVE.blend AUTHOR_RECEIPT.json PORTABLE_GRAPH.json.gz WOOD.ply.gz BARK.ydfields.gz
```

The geometry checks cover the exact stored 48 vertices, 44 ordered polygons,
original part ID, local identity transform, two original POINT fields, and
slot-zero material. The original cork socket saved default
(`2.298076868057251`, float32 bytes `b1131340`) is tested independently of the
original frame-1 Action key (`0.375`, bytes `0000c03e`). A candidate that
matches only the key still fails the saved-default gate. Matching either
number does not establish evaluated appearance or explain how it was saved.

This source has not been run against the held attached specimen. The held
binary is not included. No receipt, geometry result, or release permission is
implied by this source-only addition.
