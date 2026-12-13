# Reopen and verify Hikari

Use **Blender 4.3.2** with automatic Python execution disabled. This is a
self-contained animated project, not a script that has to run at playback.
The authoring sources embedded as Hikari text blocks are kept for editing.
All checks and proof scripts below are separate files.

Verify the delivered files first with `sha256sum --check SHA256SUMS`. Run
experiments **in a scratch copy**. These commands write new files. Keep
both originals untouched and point PREVIOUS at the full
[Nebari folder at its published commit](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/58fbd51bb2f007d809ec47a752c727cdb176626c/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Wisteria),
including its CSV and JSON. The optional profile check needs the adjacent
project's 04-grass-front scene too.

## Authoring

Use Bash, official Blender 4.3.2 on PATH, Python 3.11+, NumPy, Pillow and
zstandard. The film also requires FFmpeg with libx264 and ffprobe. Work
from the root of a separate copy, with the source/ directory beneath it.

```sh
export PREVIOUS=/path/to/14-roots-and-flowers/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Hikari.blend"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Nebari.blend" --python-exit-code 1 -P source/hikari.py
python3 source/repack.py "$TARGET" 18
```

The author checks the input SHA-256 and forbids saving to the input path.
The repacker preserves every seekable Zstandard block boundary, compares
the complete decoded byte stream before and after recompression, then
substitutes the smaller file. The delivered master is the repacked one.
Newly saved Blender files may differ in binary metadata. Do not assume a
fresh binary digest will match the delivered digest.

- **axis.py** holds offsets, projection-independent angles and local
  reference frames extracted from the original compound leaves. Each
  uses its own rachis and blade winding. Growth lifts young leaves and
  lets them open outward. Their breeze timing is related but not in lockstep.
- **runner.py** retains the four original rest axes and their key times,
  bending their paths into light and resampling every growing shoot by
  the fraction previously reached. The grain follows the cane. Node
  swellings and three scales form a small bud at each leaf axil.
- **flush.py** keys the 24 original leaf objects at their corresponding
  joint centres as the parent reaches forward. The previous visibility
  and spring sequence remain. A fully developed compound leaf detaches
  twice across the study. Its trajectory is authored in world space and
  transformed back to the moving parent. The lowest vertex of the
  original morphing mesh, not the object origin, controls touchdown.
- **lenses.py** adds five perspectives, cameras 55–59. Existing camera
  transforms, profile layout and planting datum stay untouched.

## Readback and proofs

To verify the shipped master, use the exports above and omit both
authoring commands. The profile demonstration uses Liberation Sans
(PROFILE_FONTS can specify the font directory). Start with a fresh
empty frames folder. Existing motion frames are not overwritten.

```sh
THREADS=1 bash source/proofs.sh audit
bash source/proofs.sh baseline
bash source/proofs.sh detail
bash source/proofs.sh seasons
bash source/proofs.sh adult
bash source/proofs.sh profile
export FRAMES="$PWD/fresh-frames"
bash source/proofs.sh film
bash source/proofs.sh close
```

1. **runnercheck.py** independently reads both projects. Its triangle
   overlap test compares the 24 compound leaves with visible architecture
   in collections 01, 09, 10, 13 and 18. It uses Blender's evaluated
   viewport mesh, not a screen-space estimate or a nearest-vertex test.
   Counts are reported by leaf, frame and overlapping triangle pair; an
   overlapping triangle pair is not the same as a unique defect. Mesh
   containment without crossed surfaces is not detected. The Hikari
   record also follows each visible attachment on integer frames, as
   well as the 48 short flights and each landing. It samples native
   F-curves and mesh keys independently, without loading authoring code.
2. **checkbase.py**, **woodcheck.py**, **gauge.py** and **blade.py**
   reopen the original root, wood, trunk and leaflet tests. **audit.py**
   evaluates visible control vertices against the four existing framing
   lenses at selected times, with the studio surface as the lower bound.
   It also checks selected text zones of the reference UI. A vertex hit
   is not the same as a visible text obstruction. **attachment.py** checks
   the paired spring flower clocks, selected floral poses, their sockets
   and 156 falling corollas. **contact.py** runs last and temporarily
   removes unrelated geometry to follow the old cutting on frames 1–398.
3. **lineage.py** uses the baseline receipts to check the original
   diameter curve, crown sequence, primary root signatures, inherited UI
   hits and visible counts. After the baseline run it additionally compares
   the four pivots, shoot key times, wind curves, leaf shape digests and
   visibility tracks. The comparison lens is created only in memory on the
   older file; neither plant is moved. No proof script saves a Blender file.
4. **still.py** renders directly from the reopened master. For the two
   large single-frame views, **compact.py** prunes hidden objects at
   frame 726 and limits bounces. The profile appends a verified copy of
   the separate Verge and rebuilds the reference UI in memory. It is
   not an app screenshot or a universal layout test.
5. **film.py** renders the planting-line study natively from camera 55.
   Only in this transient close shot, the ceiling of flowers, pods and
   cast corollas is omitted to keep the render practical. This can affect
   distant shadows. All compound leaves, roots and climbing wood remain.
   **pacing.txt** lists camera, first and last source frame, stride and
   samples. **encode.py** checks every source frame stamp, encodes the
   PNGs in order, decodes every output frame and compares it to its
   actual source. No motion interpolation or generated stills are used.
6. **close.py** adds an independent macro sequence. At 384 × 512, it uses
   the now familiar cutting and arm, bark and opening sprays of this same
   saved Hikari project. Unlike the ground film, it keeps the flowers,
   pods and released petals. Only the hidden archival collection is
   pruned in memory. It uses the explicit native intervals in **close.txt**
   and the same decoder check. Cuts jump forward in time; the movie is
   not an unbroken record of every pose in the 1,092-frame master.
