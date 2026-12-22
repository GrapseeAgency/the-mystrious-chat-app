# R10 Magnolia — Summer canopy, fixed Profile distance

This is an approximate 3D summer specimen for review, not the canonical summer
capture, an app release, a whole-tree animation, or the signed personal Living
Tree. It does not modify the specimen's Blender master or any app source.

- Canonical: f9721 Profile, SHA-256
  682611e7b9a6d717dd1f9ecd6dccfdc6999f8bd0ea67d9e8cf9a48e8738b1165.
  Every native actor matrix is retained across 34,044 rows, including 22,759
  living-calendar and 6,811 soft-terminal leaf actors. All 4,437,033 nonleaf
  triangles use original evaluated geometry and original normals.
- True leaf meshes, not sprites. Retain 17 distinct evaluated variants, source
  mesh indices 1027–1043, each with actual original point samples: 36 lamina,
  20 closed petiole, and 12 central vein ribbon triangles. The dominant
  varieties are 1030/Blade 05 (1,933), 1043/Blade 12 (1,918), and
  1028/Blade 00 (1,892); variant 1027 has one genuine actor. Original petiole
  cap endpoints 2719/2730 remain in each variant. The capture did not weld
  petiole to blade: we retain original seat/attachment positions, not a
  weld claim. Variant metrics and local endpoint vectors are in the receipt.
- The pale central midrib's source points and swatch role are retained; its
  segmented tube is replaced by a local ribbon. Secondary pale veins and
  hairs are omitted, not rendered, baked, or substituted. Reduced leaf
  topology uses per-triangle flat normals; independent specimen colors are
  neutral role swatches, not Blender shader/texture equivalence. Overlap,
  visible pixels, colors and thin-tissue occlusion are unverified.
- Original Grove ortho projection and camera rotation only. Letterbox source
  752×1482 to at most 168 CSS px high (~85.25 CSS px wide), device-pixel ratio
  at most 2. No zoom, pan, auto-fit, angle changes or higher-DPR override.
  Source position samples are exact; continuous shapes, leaf topology, and
  smaller details at that distance are approximated.
- Scope gate is at most 6.5M triangles, 0.23 px sampled silhouette support
  error over 32 directions at every actor transform, 0.35 px conservative
  vertex-to-nearest-proxy upper, and 0.10 px sampled seat-gap-change upper.
  The measurements are not rendered pixels or a continuous surface proof.
- Even below the limit, this is close to the renderer's hard safety ceiling.
  No native shader compile, phone speed/memory, fidelity or end-to-end
  runtime is established. If the data passes, keep this a separate candidate;
  the exact dormant pose is the preferred next integration.


## Reproduce locally (offline geometry only)

1. Use the canonical archive directory and commit listed in
   `source-and-output-pins.json`. Read back its pinned manifest and join script.
   In that directory, execute its `join_capture.py` with a new temporary output
   path, or use a previously rejoined canonical ZIP of the same exact hash.
2. Use the reference runtime versions listed in the pins (NumPy and SciPy in
   `requirements.txt`). The few numerical helpers are included in this folder
   so there is no dependency on any other project file or machine. Run:

   ```sh
   python build_candidate.py --source /your/scratch/canonical.meshzip --out /your/scratch/new-summer-candidate
   python verify_candidate.py --out /your/scratch/new-summer-candidate
   ```

   The destination must not exist. Do not run with `-O`. Reference compressed
   and decoded hashes are pinned before any candidate binary is emitted; a
   mismatch is a failed replay, not permission to alter the pins.
3. Recoverable outputs are working files, not source artifacts. The canonical
   source, 12.92 MB derived binary, and any app-specific data shards are
   intentionally not duplicated here. The recipe never invokes Blender,
   a renderer, a native app, a build, a push, or a release workflow.
