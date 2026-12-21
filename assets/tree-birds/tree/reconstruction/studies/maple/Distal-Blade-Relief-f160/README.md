# Maple f160: two blade tips settle differently

Optional artist variation for the two exact seven-lobed palmate leaves already in the [original f160 shoot study](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/91fa3a12d62130d1ac85a4501bd77c1508c82182/assets/tree-birds/tree/reconstruction/studies/maple/Original-Palmate-Shoot). Rather than pitch the opposite leaves together, a gentle, asymmetric relief builds toward each distal blade in its authored local axes. This is an authored alternative to review, not a claim of improved appearance in a render.

The original leaf 04 (variant 18) moves by up to 3.0634 mm; original leaf 05 (variant 02) by up to 2.28077 mm. The full petiole, vein hairs, proximal blade guard, original placement, triangles, and source field bytes are unchanged. No new seating or stem/leaf contact check was performed. Source and alternate are separate; this does not replace any original geometry. No tween, full progression, season animation, render, visual acceptance, phone test, or app integration.

## Reproduce and apply for future review

- Input is the original 1,361,912-byte GLB at commit `91fa3a12d62130d1ac85a4501bd77c1508c82182`, SHA-256 `e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7`; nothing else is accepted. Use Python 3.12 / NumPy 2.3.5.
- `python3 -I -B make_distal_relief.py ORIGINAL.glb > distal-relief.bin 2> receipt.json`
- Sidecar: 8-byte signature `MRLZ01\0\0`, 32 raw SHA-256 bytes of source GLB, two little-endian uint32 values (actor count=2, vertices per actor=3965), then two contiguous little-endian float32 arrays of local prototype Z offsets in exact original POSITION accessor order. Order: leaf 04 accessor 9 then leaf 05 accessor 25. Zero values retain the exact original float32 positions.
- For each nonzero scalar, multiply by column 3 (zero-based index 2) of the recorded authored matrix's 3×3 linear block and map Blender world (x,y,z) to glTF (x,z,-y) before adding to source POSITION. Apply only on a review copy. If shading a derivative, recompute normals from unchanged source triangles; do not use stock normals for altered portions or assume native shader parity.
- Receipt measures changes only on existing lamina vertices, exact protection of the remainder, same index buffers, area ratios bounded within 0.88–1.12 and no reversed face (minimum normal dot >0.97). These are geometry checks, not visual QA.
