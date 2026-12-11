# Editable Wisteria mesh handoff

The original browser/JS sketch remains unchanged. This additive adapter creates a **real editable polygon mesh** from that exact model and read-only extraction of state edits, rather than rendering a static image. It uses only Node.js built-ins.

```sh
node export-obj.cjs ./wisteria-first-bloom 4.8 145
node export-obj.cjs ./wisteria-established-bloom 8.6 138
node export-obj.cjs ./wisteria-established-summer 8.6 206
node export-obj.cjs ./wisteria-established-senescence 8.6 290
node export-obj.cjs ./wisteria-established-winter 8.6 347
node verify-obj.cjs
```

Output directory must not exist. Keep all three files together:

- `wisteria.obj`: polygon objects, each with an unambiguous editable name. Wood is tapered with locally transported ring orientation. Racemes have their own taper and separate individual flowers; each flower has simplified editable banner/wing/keel surfaces. Compound leaves have separate leaflet surfaces and veins.
- `wisteria.mtl`: material swatches, no referenced texture files.
- `wisteria-organ-index.json`: exact JS stable IDs, OBJ names, owner IDs, stage, vertex and face ranges. Object names replace a source slash with two underscores.

In Blender, import the OBJ with **Forward Y**, **Up Z**, **Split by Object** enabled and **Split by Group** disabled. OBJ/MTL provides editable sampled geometry, not an animation rig. Save as a .blend after import if needed. Age and seasonal behavior are regenerated from source instead of baked into the mesh. For an edited browser scene, pass the Preview's exported JSON as the final argument after output directory, age and day. Its bounded `edits` are reapplied to the specified scene; only objects in that age/phase appear.

`verification-obj.txt` records six Node-generated pose checks and one actual Blender 4.3.2 import of age 4.8/day 145 verifying all 357 part names and 21 assigned materials. The 8.6 spring sample is a heavy authoring scene (3,509 separate objects, 313,937 vertices), not a mobile in-app mesh. Tube parent joints remain separate overlapping parts by design; artwork, collisions, animation, normals through branch joins, UVs, simplification and native renderer integration are not signed off.
