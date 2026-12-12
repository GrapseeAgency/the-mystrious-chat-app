# Anuxeve — Avifauna studies, v1

An original, independently reviewable bird art pack. Ten rare or range-restricted studies and one separate ordinary chaffinch. No species is mapped to a product tier or a person. The profile presents ten of the studies and includes palila as a bonus.

**To see the work** open `review/Anuxeve-Birds-Fieldplate.jpg` for individually framed Blender portraits. Profile → Birdwatching uses the detail rigs directly in Three.js. Each species has its own motion parameters in `source/movement.py`. Reduced motion starts in the neutral perch pose.

The [55-second preview](../review/Anuxeve-Birds-Motion.mp4) samples the Three.js scene at 30 fps. Each five-second cut shows an approach, a short close-up with a simulated call and a departure. Zoom and audio are cued for the reel. In the app the user controls both. The four habitat backgrounds are shallow-focus Blender renders.

The phrases in `src/components/profile/birds/voices.ts` use synthetic pitch sweeps, harmonics, breath noise and reflections. They illustrate contrasting call qualities. For identification, listen to a field recording. Each species has a recording search and a species account under Field notes. The audio plays only on request and stops when the viewer leaves the screen.

**Rebuild from this directory** with Python, NumPy, Pillow, SciPy and Blender 4.3.2. The Blender commands replace the editable scenes. Preserve any manual edits first.

```sh
python source/package.py
python source/validate.py
blender -b -t 4 --python-exit-code 1 -P source/native.py -- $(ls art)
blender -b -t 4 --python-exit-code 1 -P source/screening.py -- --samples $(ls art)
blender -b -t 4 --python-exit-code 1 -P source/habitat.py
python source/fieldplate.py
```

The fieldplate script uses DejaVu Sans and Serif from the Linux system fonts directory. It refreshes the manifest from the per-species metadata. The habitat renders go to `temp/plates`. Convert them to WebP using Sharp with a 7 px blur, saturation 0.76 and quality 86 for `public/birds/habitats`. The fallback images in `public/birds` are transparent 800 × 500 renders of the viewer in reduced motion at WebP quality 94.

**To edit the birds** open `art/<slug>/editable.blend` for the rig or import its already-packaged `detail.glb` / `canopy.glb`. The effect weight(s), unit frame, top-of-bark origin, seed rules, conditions for silence/removal and eligibility boundaries are in `docs/MOUNT-AND-MOTION.md` and `docs/manifest.json`. Authored profiles and code are included, so feather geometry, stance, coefficients and motion can be changed. The separate studio twig is never in either GLB.

**Evidence:** `docs/geometry-motion-checks.json` independently decodes 22 final GLBs and checks inverse binds, normalized weights, eight toes, sampled fit on a straight uniform circular gauge, fixed feet at rest, zero-position touchdown and lower-detail topology. `docs/FIELD-NOTES.md` links species and comparative biomechanics sources. `docs/render-receipt.json` records nine Cycles samples per rig, covering arrival, the first 2.5 seconds of idle and departure. This verification is about the files, not a live tree grant, contact on deformed wood, or a phone running the app. Those remain outside this art handoff.

Every portrait, material, texture, mesh and keyframe was originally authored for this study. No third-party photos, sounds, motion capture or purchased model packs.

