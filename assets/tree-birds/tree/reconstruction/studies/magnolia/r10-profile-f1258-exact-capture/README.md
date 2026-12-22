# R10 Magnolia Profile f1258 — exact sapling stage

The first-wood sapling at original frame 1258 in **04 • Anuxeve | Light-trained form**, evaluated in the unchanged pinned R10 file. This is not the separate Orchard f1258 study. The [f6250 capture](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/8edb1578aaafd81307c5b563ef94f032fca29319/assets/tree-birds/tree/reconstruction/studies/magnolia/r10-profile-f6250-exact-capture) uses the same specimen reference and an exactly equal source trunk world matrix. Both captures preserve their independently authored Grove camera projection; their scale and composition should not be treated as equal or interpolated.

Rebuild the exact archive from the eight adjacent content-addressed parts:

```sh
python3 join_capture.py f1258-R10-Profile.meshzip
```

The full capture is 8,990,156 bytes, SHA256 `91311af17204b834faeabeacb8c3aab7edffeeda3d6c15541b33285ef8a4fc34`. It preserves 1,037 direct source meshes and 18 native instance rows via 1,043 unique evaluated geometric buffers. Original effective material roles, available UVs and corner normals, original matrices and stable source ownership are retained. The 1,016 native wood owner slots include collapsed or tiny early cages; they do not imply 1,016 visible sapling branches. The one captured native trunk's geometry is 0.359255 m tall by world Z, all its vertices project within the original camera’s horizontal and vertical frame. Total full expanded triangle count is 516,748; no camera or anatomy substitution or presentation simplification was needed to reach this count.

This is original viewport geometry and material-slot metadata, not render-level material/lighting, authored pixels, a phone performance result, a personalized Profile tree or a timed transition.
