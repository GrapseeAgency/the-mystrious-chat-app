# Anuxeve — Avifauna studies, v1

An original, independently reviewable bird art pack. Ten rare or range-restricted studies and one separate ordinary chaffinch. No species is mapped to a product tier or a person. Not a release, app integration, photographic record, or claim of mobile performance.

**To see the work** open `review/Anuxeve-Birds-Fieldplate.jpg` for individually framed Blender portraits. Profile → Birdwatching uses the detail rigs directly in Three.js. Each species has its own motion parameters in `source/movement.py`. Reduced motion starts in the neutral perch pose.

**Rebuild from this directory** with Python, NumPy, Pillow, SciPy and Blender 4.3.2. The Blender commands replace the editable scenes. Preserve any manual edits first.

```sh
python source/package.py
python source/validate.py
blender -b -t 4 --python-exit-code 1 -P source/native.py -- $(ls art)
blender -b -t 4 --python-exit-code 1 -P source/screening.py -- --samples $(ls art)
```

**To edit or integrate later:** open `art/<slug>/editable.blend` for the rig or import its already-packaged `detail.glb` / `canopy.glb`. The effect weight(s), unit frame, top-of-bark origin, seed rules, conditions for silence/removal and eligibility boundaries are in `docs/MOUNT-AND-MOTION.md` and `docs/manifest.json`. Authored profiles and code are included, so feather geometry, stance, coefficients and motion can be changed. The separate studio twig is never in either GLB.

**Evidence:** `docs/geometry-motion-checks.json` independently decodes 22 final GLBs and checks inverse binds, normalized weights, eight toes, sampled fit on a straight uniform circular gauge, fixed feet at rest, zero-position touchdown and lower-detail topology. `docs/FIELD-NOTES.md` links species and comparative biomechanics sources. `docs/render-receipt.json` records nine Cycles samples per rig, covering arrival, the first 2.5 seconds of idle and departure. This verification is about the files, not a live tree grant, contact on deformed wood, or a phone running the app. Those remain outside this art handoff.

Every portrait, material, texture, mesh and keyframe was originally authored for this study. No third-party photos, sounds, motion capture or purchased model packs.

