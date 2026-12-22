# Wisteria shared renderer inputs

Three separate Wisteria stages with their own fixed original cameras. These are not continuous growth or seasonal playback. The `ANXMGPU1` transport uses legacy schema `anuxeve.magnolia.specimen.gpu.v1` for decoder compatibility; the asset and source species explicitly identify `wisteria`. Original native archives are not duplicated.

| Stage | Scope |
| --- | --- |
| f217 nursery | Eight original actors, 8,432 triangles from GLB scene 0. Exact positions, indices and placements, derived display normals, no optional grade. The original same matched-front camera was witnessed at f217 and f420; the small off-centre composition is intentional. |
| f420 early cedar | Lossless captured studio render buffers: 477 placements, 30 role batches, 521,724 triangles, exact matched-front optics. Eight immediate native fibre provenance pairs each occupy just one exact draw placement. No studio sweep or field soil drawn. |
| f832 mature green canopy | Fixed-view original-triangle subset, 219,604 / 2,605,443 original triangles, 33 draws, exact protected cedar, braid, root, fieldstone and tether geometry. Same authored camera, identical locally observed RGB pixels as the full preview at 768×1366, 94×168 and 188×336. No arbitrary view or device parity. Do not orbit it. |

[stages.json](stages.json) lists exact source commits/studies, authored camera clip fingerprints, and every encoded/decoded artifact hash. Gzip parts are consecutive ranges, not separate compressed streams. Verify or rejoin with standard Python:

```sh
python3 -I -B verify_and_rejoin.py 217
python3 -I -B verify_and_rejoin.py 420 --write-gzip Wisteria-f420.meshbin.gz
python3 -I -B verify_and_rejoin.py 832 --write-gzip Wisteria-f832.meshbin.gz
```

[One Hanging Spray, f726](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/16342b1557e9889cea848302c08be44157b3f828/assets/tree-birds/tree/reconstruction/studies/wisteria/One-Hanging-Spray) is one genuine attached raceme in its own close-up; it is not a whole flowering stage or merged into the mature green canopy. No app, device, field ground, seasonal simulation or growth validation.
