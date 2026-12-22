# Magnolia Profile: three original evaluated cambium anchors

Three independent samples of the same trunk and first bough in the original R10 **04 • Anuxeve | Light-trained form**. This does not flatten the complete tree or provide continuous animation. The original Profile camera at each capture was recorded separately, not forced to match. The [preserved pre-modifier cambium source](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c615a0c6901223646081ae890f409d2c554ff9b4/assets/tree-birds/tree/reconstruction/studies/magnolia/r10-profile-cambium-clock-source/) is separate.

| Native frame | Both live shape clocks | Triangles (trunk + first bough) | Positive native heel vertices | Strict heel crossings | Nearest sampled heel vertex to stem |
|---|---:|---:|---:|---:|---:|
| 3430 | 50 | 11,392 | 257 | 0 | 1.100016 mm |
| 3473 | 55.000003814697266 | 11,392 | 257 | 0 | 0.287390 mm |
| 3516 | 60.000003814697266 | 11,392 | 257 | 0 | 1.871188 mm |

The intersection query considered evaluated bough triangles incident to a vertex with a positive original `The heel` POINT value. It returned zero triangle candidates in that scoped query at all three frames, and no strict transverse crossing. The last column is an unsigned nearest-surface query **at sampled positive vertices**, not the global surface clearance. The outcome is **inconclusive for seating**, not evidence of detachment, a welded join, a zero gap, or a physical load path.

The original stem remains 5,154 vertices / 5,152 polygons / 10,304 triangles, with the object-level Imprint living-bark role. The bough remains 546 vertices / 544 polygons / 1,088 triangles, with its mesh-level living-bark role. Between these three samples, edge/corner maps, original polygon order, face roles, and triangle-to-face indices are byte-identical per owner. The evaluated triangle-to-corner indices are **not** interchangeable: 18 then 32 stem polygons, and 63 then 251 bough polygons, change triangulation on successive captures. Positions and normals also change. Retain each original triangle stream and do not interpolate these archives or infer stable native topology between samples.

`cambium-native-anchors-f3430-f3473-f3516.meshzip` contains 64 members / 2,620,249 decoded bytes. `anchors.json` binds original owners, actual clocks, world transforms, authored cameras, per-frame mesh/role streams and the exact scope of the seat query. Each stream is length- and SHA-pinned. Source geometry is from Blender 4.3.2's native **VIEWPORT** evaluation with the original modifier stacks enabled. This is not a render-level parity guarantee, original shader/color reproduction, full-crown or soil capture, mobile asset, or delivery of a seamless joint. No duplicate master is included.

The extractor accepts only the immutable R10 master and the pre-modifier archive above. Run a fresh pinned Blender 4.3.2 factory process offline, no auto-execution, only after runtime authorization. Retain the original without saving, with a hard process deadline and memory/output guard. The extractor is provided for reproducibility, not invoked automatically by this package.
