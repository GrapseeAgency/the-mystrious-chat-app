# Open and verify Aoba

Open **Wisteria-Aoba.blend** in Blender 4.3.2. Keep auto-run disabled. The scene uses ordinary meshes, shape keys, action curves and shader nodes. No Python handler, linked library or installation is required to play it. The portrait context is a separate, optional render.

## Cameras and controls

* **34**, **36**, **37**: inspect the young leaf, resting axil and returning growth at 4, 151 and 186. Use **43** to compare thickness at 93 and 527 without changing magnification. **55** follows a side shoot going from gold to bare at 570 and 624.
* **64**: watch the standard lift from the bud at 679–706. **61** looks into the ageing flower from the side at 741. **41** retains the casting study at 752 and 755. The upper leaf in that shot is a real foreground object.
* **66** follows an actual leaflet, chosen by projection into **41** at 755. Its **Pinna** and **Index** properties identify the object and zero-based member of the compound leaf. **69** looks closer along this same blade at 755. Subdivision is render-only; the original rachis and control points remain accessible.
* **67** follows **K • 000.06** through 747–787. In **05**, find its **Aoba · launch**. This is the last attached frame. In **21**, look for the same name under **Aoba · flower**. That object takes over at the half-frame and reaches the floor at **Aoba · landing**. It disappears by **Aoba · clears**. Its position and quaternion are editable in the Graph Editor. **68** observes the landing area. The older **11** collection of released standards is independent.
* **20**, **21** are the whole-vine and portrait cameras. The camera numbers and the collection numbers are different systems.

The first 527 core diameters are sampled 84 mm above the modelling origin. This is not a measurement of the outer braids. The 1,092 frames tell an authored, accelerated story, not a clock in a running app.

## Source and provenance

Check the original folder with `sha256sum -c SHA256SUMS`. Work in a separate, empty scratch directory with a copy of **source/**. Do not run a render in either published package. The prior package is [Kasaneiro on main, pinned revision 702d9c9](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/702d9c9511360e6ebb8a026b2d57c429ef5e9a83/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Wisteria). Use its entire folder: the comparison checks signatures, reports and photographs as well as the editable master.

The proof environment used official Blender 4.3.2 (32f5fdce0a0a), CPU Cycles, OpenImageDenoise, Bash, Python 3.11+, NumPy, zstandard, Pillow, FFmpeg with libx264, and ffprobe. Put Blender on PATH. Only the portrait needs Liberation Sans and the archived **Anuxeve-Verge-Front.blend**. The shell script checks the expected SHA-256 digests. Use absolute paths throughout:

```sh
export PREVIOUS=/path/to/17-close-up/Wisteria
export TARGET="$PWD/Wisteria-Aoba.blend"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export READBACK="$PWD/scratch/cages" FRAMES="$PWD/scratch/frames"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
```

To verify the released master, copy **Wisteria-Aoba.blend** and **repack-check.json** to that scratch directory and skip authoring. To author a separate copy from Kasaneiro, leave TARGET absent and run:

```sh
blender -t 1 -b --factory-startup --disable-autoexec \
 "$PREVIOUS/Wisteria-Kasaneiro.blend" --python-exit-code 1 -P source/aoba.py
python3 source/repack.py "$TARGET" 19
```

**aoba.py** checks the incoming file and refuses to overwrite an existing target. The source for this edit is also stored in Blender texts. A new save is not expected to have the same file hash. **repack.py** regroups adjacent seekable Zstandard blocks, then verifies the entire decompressed payload before replacing the new save. It never resamples or decimates the geometry. The released file used the level 19 pass only. **compact_blocks.py** is a separate, optional tighter packing pass for a newly authored local file if size matters. Do not run it against an archived master.

* **pinna.py** works in the frame of the central vein. Basal members hold more width near the base, the terminal group further along the blade. Lateral twist and a small droop vary independently. The central vein is stepped along its original segment lengths. The matching supporting rings move with it. The runner leaves in the earlier clearance study keep their meshes.
* **alare.py** raises the two sides of the standard, softens the central fold and cups the wing and keel panels. It keeps the original full banner on the eight flowers that already cast their standard separately. **crease.py** relaxes tightly folded cells across sampled poses. The pedicel arches as the flower opens. Its tip broadens where it meets the calyx, without moving the centre of the attachment to the spray. Loop creases around both ends keep the caps of the slender stalks seated when subdivided.
* **tissue.py** adds fading secondary veins, a lighter edge, small-scale relief, subtle changes of colour along the living raceme and a warmer interior to the keel. The same floret carries its individual tone into flight.
* **departure.py** follows the original swaying plant to each release, decomposes the world transform at the final attached frame and transfers it to a second object sharing the original mesh. The old pre-release shrink is removed on those flowers. The time of the next bud is kept but the hidden reset is held to stop a detached bloom folding back into a bud in mid-air. The calculation uses the changing centre of the petal group for the trajectory reference and the lowest contact point of the control mesh at rest. **view.py** adds the four close cameras. No flowers or leaves are moved aside for photographs.

## Independent checks and proofs

```sh
for phase in audit baseline detail adult profile close; do
  THREADS=4 bash source/proofs.sh "$phase"
done
python3 source/stillcheck.py
```

Use a fresh empty frame folder. **stillcheck.py** expects either the released repack receipt and its corresponding master or a new receipt for a new save.

1. **prior.py** and **check.py** open the archived master and the new master separately. **petalcheck.py** compares original bud and release schedules, the donor surfaces, unaltered flower cages and the individual camera sprays. It samples 13 times per opening, including some stored return keys beyond the playback range. Additional ageing samples are matched by flower, spring and index, even when the transform has changed owners.
2. **socket.py** measures the subdivided attachment between stalk and cup on both masters at eight dates. **cross.py** tests proper triangle crossings inside individual florets, using a fixed diagonal per control-grid cell. **margin.py** looks at three actual camera subjects with render-level subdivision enabled in a disposable graph. It keeps the lining distinct from the five sepal teeth. These checks are not exhaustive tests of every flower, touching surfaces, wind contacts or neighbouring foliage.
3. **pinna_readback.py** reads the actual shape-key blocks. It checks both diagonals of every stored blade quad, plus nine samples of the first unfolding on each edited mesh. **blade.py** checks the stalk starts, rachis sockets and centre veins. **runnercheck.py**, **checkbase.py**, **woodcheck.py**, **gauge.py** and **contact.py** repeat the runner, root, wood and juvenile checks. The final contact pass drops unrelated objects in memory only.
4. **attachment.py** rechecks original flower sockets and single released standards. **aircheck.py** tests each new trajectory against the linked shape keys on all whole frames, checks three phases against Blender's evaluated graph and tests the close camera on its tracked subject. Contact is with the studio plane at 18 mm before render smoothing, not with the separate grass asset.
5. **audit.py** samples the entire plant in the old cameras. **lineage.py** reports changes to visible counts and existing layout test rectangles. **sightlines.py** counts original flower sample rays intercepted by leaves. Neither is a pixel-level visibility guarantee.
6. **baseline** verifies and copies four prior stills. **still.py** repeats those same optics and records the new close views. The detail pass runs in three serial Blender batches (seasons, pinnae and airborne) to bound the memory used by the render and denoiser. **compact.py** removes hidden objects in memory for the two whole-plant stills at 726. **context.py** adds the separate foreground and profile layout in memory, not to the editable master.
7. **close.py** renders the visible plant in native Cycles. Each row of **close.txt** gives camera, first frame, last frame, step and samples. **encode.py** records every source frame hash, encodes the images chronologically and compares each decoded H.264 frame to its native frame. A separate Blender process handles the last seven returning-spring frames. The cut from the resting flower to the next spring skips a season; it is not a continuous real-time loop.
