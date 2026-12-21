# Wisteria · Retained after local leaf fall (f978)

One mature Japanese wisteria pod, observed on its original locally leafless shoot. The two split valves still hang from the bare shoot. A thicker foreground branch crosses the middle of the pod; the connection and both tips remain visible. Seeds are present in the source geometry but are not clearly readable in this still.

This is a study of **one selected original pose**, rendered at 560 × 690 RGB. It is not the original full-scene render or original shader appearance. The lighting, background, and display shading are new. It does not show the full canopy, quantify a species-level season, or establish continuous seed release, app integration, or performance. This retained n2 pod is a different shoot from the n6 bloom study.

## Files and provenance

- `Wisteria-R20-Retained-After-Leaf-Fall-f978.png`: original RGB PNG, no editorial or crop changes.
- `f978-adaptive-retained-pod.geometry.json`: exact selected evaluated geometry with original material-slot IDs/indexing, smoothing, and the actual point-domain `Grain · rest` and `Grain · season` attributes. This pinned 1,333,197-byte input is sufficient to build the study without loading the original master.
- `retained_r10_f978_adaptive_composition.CANDIDATE.py`: exact read-only extraction and optical scout; provenance only, not needed for the portable build. Source: [pinned R10 Blender master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/132e22928a3ee7e3981af66b7e35f8f9a3cb076b/assets/tree-birds/tree/reconstruction/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend). Prior independent identity: [native R12 fruit-spur receipt](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/main/assets/tree-birds/tree/reconstruction/r12/wisteria/Audit/Wisteria-R12-Native-Fruit-Spur.receipt.json).
- `render_f978_retained_pod.py`, `pod_f978_shared.py`, and `cold_verify_f978_retained_pod.py`: selected-scene author and independently executed cold-file verifier. The exact rendered editable has been checked but is not in this public staging set; see `f978-public-receipt.json` for its original verification hash.
- `SHA256SUMS`: verify all payload files with `sha256sum -c SHA256SUMS`.

## Verification

The immutable source records a 153.613 mm original retained pod, seven original leaves absent on this local shoot, and 70 proximal pod-to-original-host polygon intersections. This is a geometry contact test, not a force or load-bearing claim. The selected 0.205 m orthographic portrait uses the admitted near-contact view, with a 12.8% minimum full-pod margin and 232 / 131 / 466 sampled first hits on pod / host / upstream wood. A separate cold Blender process checked all seven selected original meshes (9,398 vertices), original material-face indexing/smoothing including the unused null slot, and both original 7,272-value point attributes. The PNG was fully decoded and visually inspected.

## Reproduce the selected study

Use the pinned signed Debian Blender 4.3.2 executable SHA-256 `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`. The scripts require the exact supplied geometry bytes. Use a fresh empty scratch directory; the original master is not needed, opened, or edited by either step.

```sh
mkdir -p /path/to/fresh-empty-out
OUT=/path/to/fresh-empty-out
INPUT="$PWD/f978-adaptive-retained-pod.geometry.json"
blender --background --factory-startup --disable-autoexec --threads 2 \
  --python-exit-code 17 --python render_f978_retained_pod.py -- "$INPUT" "$OUT"
blender --background --factory-startup --disable-autoexec \
  "$OUT/Wisteria-R20-Retained-After-Leaf-Fall-f978.blend" \
  --threads 2 --python-exit-code 17 --python cold_verify_f978_retained_pod.py -- \
  "$INPUT" "$OUT/construction.generated.json" "$OUT/cold-verification.generated.json"
```

The study uses Cycles CPU at 64 samples with no denoiser. Use the geometry/attribute readback to verify a rebuild; file timestamps or platform-specific serialization can change rebuilt file hashes.
