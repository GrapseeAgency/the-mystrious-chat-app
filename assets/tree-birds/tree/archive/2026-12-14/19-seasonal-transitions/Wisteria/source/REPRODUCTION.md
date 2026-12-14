# Working with Fuyume

Open **Wisteria-Fuyume.blend** in Blender 4.3.2 with auto-run disabled. It contains the 1,092-frame animation, editable actions, meshes, native shaders and the four new lenses. **00 • Fuyume | winter buds** in the Text Editor points to the objects. No Python handler, add-on or network connection is needed to play it.

## Two leaves and their seats

* In collection **17**, find **Bud retained • Leaf • young lateral 01.03**. Its original compound leaf stays attached through frame 119. Use camera **70** from 113 to 125. The pad recedes from three separate low marks while the stalk departs. Compare 151 and 179 for scale movement, then switch to **71** at 185. The earlier, wider cameras **36** and **37** are still there at 151 and 186.
* In **20**, find **Axillary bud • 13.02** and its original leaf **Unfurling pinna • 13.02**. Camera **55** shows this lower cane. Use **72** across 579–582 and at 620 and 672. **73** looks at the same joint from the other side. Try the next rest and restart at 978, 1030 and 1044.
* The camera and collection numbers are independent. **34** gives the early cutting detail, **43** gives the same view of the wood at 93 and 527, **64** follows flowering, **20** looks at the full plant and **21** is the portrait camera.
* Every edited axil lists its own leaf, shedding dates and spring starts. **Winter • vacated leaf seat** is the native basis. **Petiole • old cushion** covers the bundle marks while the stalk is present. **Spring • scales part** parts the thin outside scales and lifts the folded centre. The object colour channels drive surface age and individual tone. Use Cycles for the burst of green inside, grain relief, rounded bark and smooth scales. The viewport shows the control surfaces.

## Source

Verify the frozen directory with `sha256sum -c SHA256SUMS` and work in a separate empty directory containing a copy of **source/**. Use the complete [Aoba folder, pinned on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/25f4c805a55eb91128056c23f053dd308011ed6d/assets/tree-birds/tree/archive/2026-12-14/18-living-detail/Wisteria) as the previous package, not just its master. The checks also use previous measurements and four original PNGs. Only the profile render needs the earlier Verge Front ground and Liberation Sans. Keep all archived packages read-only.

The offline proof used official Blender 4.3.2 (32f5fdce0a0a) with CPU Cycles, OpenImageDenoise, Bash, Python 3.11+, NumPy, Pillow, zstandard, ffprobe and FFmpeg with libx264. Put Blender on your PATH. Use absolute paths.

```sh
export PREVIOUS=/path/to/18-living-detail/Wisteria
export TARGET="$PWD/Wisteria-Fuyume.blend"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export FRAMES="$PWD/frames"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
```

To verify this specific file, copy the released master and **repack-check.json** into that working directory. Skip authoring and continue with the checks below. To make another editable copy instead, start with TARGET absent:

```sh
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Aoba.blend" --python-exit-code 1 -P source/fuyume.py
python3 source/repack.py "$TARGET" 19
# Optional second packing step used on this release:
python3 source/compact_blocks.py "$TARGET"
```

**fuyume.py** refuses the wrong input hash or an existing target. It also stores the five editing scripts in the Blender Text Editor. **sheath.py** defines four folded forms. Each has a broad heel and an oval face, a separate retreating pad, three small bundle surfaces, a green fold and three overlapping scales. **node.py** takes timing and direction from the individual leaf, fits each branch shoulder to the underlying wood instead of leaving a long cut peg, uses native keys to change its original bud and computes local fibre deflection around the cane's own insertion points. **periderm.py** builds the thin skin and grain on top of inherited age-dependent shading. **optics.py** evaluates the layer of original controls at the branch and tracks two particular joints from two angles each.

**repack.py** groups adjacent seekable Zstandard blocks. It reads and hashes every decompressed byte twice, replacing the working file only when the native contents compare equal. **compact_blocks.py** optionally coalesces selected neighbouring groups for a tighter single-file limit. No mesh reduction or animation baking is involved. A new Blender save will not share the distributed binary hash; the master-specific checks below should use the matching released file and receipt, or a new local repack receipt for your own file.

## Verifying and rendering

Run serially in your working copy. Use a new empty temporary **FRAMES** directory. The PNG and video hashes in the release identify that run, not a promise of bit-identical Cycles noise on another host.

```sh
for phase in audit baseline detail close; do
  THREADS=4 bash source/proofs.sh "$phase"
done
python3 source/stillcheck.py
```

1. **identity.py** signs the previous and new object names, parentage, mesh coordinates, loop indices, stored shape poses and animation data. For the 101 edited nodes it deliberately checks only names, location and visibility curves. **seatcheck.py** independently loads each saved scene, leaves only the relevant organs in memory, uses render subdivision levels and tests physical branch/bud triangle intersections at sampled times. Its close-lens rays test a mark against its own surface, not all possible screens of leaves. For nursery poses without a recorded crossing, **inside.py** checks how well the wood surrounds individual surfaces using 64 directions at one vertex per connected group and the pivot. This distinguishes strong coverage by the wood from a visible gap, but is not a closed-volume proof.
2. **traces.py** checks each bud's clocks against its actual leaf and evaluates its two shape-key weights on all visible integer dates. Equal weight pairs within a node are tested once for quad orientation. Exposed depth is relative to the pad in the unscaled local frame, not distance to the eye. It also measures shader-coordinate variation rather than attributing it to displaced wood. **contact.py** checks all 398 early whole frames, including the 24 main-axis positions outside the branch triangle test. **runnercheck.py** checks the four later runners in control geometry.
3. **pinna_readback.py** and **blade.py** check blade shape and socket continuity. **attachment.py** and **aircheck.py** check floret attachment, the handoff into flight and studio touchdown, not a collision with live grass. **checkbase.py**, **woodcheck.py** and **gauge.py** revisit the roots, wood and primary diameter. **audit.py** repeats the whole plant and profile layout tests. **lineage.py** compares those results with Aoba. Contact checks are sampled, not a guarantee against all intersections.
4. **baseline** checks and copies the four Aoba photographs from the old manifest. **still.py** renders the corresponding Fuyume views and the new close studies. **compact.py** removes dormant objects in memory only for the whole-vine photos on frame 726. **context.py** brings the unchanged Verge into a disposable profile scene. The editable master has neither the layout nor the extra foreground.
5. **close.py** renders the native camera schedule in **close.txt**, each line giving camera, first frame, last frame, step and samples. Three serial Blender sessions limit memory. **encode.py** verifies source stamps and uniqueness, makes one chronological H.264 file, and decodes it to compare each frame with its actual source. Cuts and accelerated time are intentional. No optical-flow frames, retouching or simulated device capture.
