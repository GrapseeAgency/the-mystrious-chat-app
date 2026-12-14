# How to see the flower and verify its motion

Open **Wisteria-Kasaneiro.blend** with Blender 4.3.2. Leave automatic script execution off. No plug-ins, texture downloads or Python handlers are needed. The native 1,092-frame timeline is not retimed in the file.

* **60** and **61** preserve the two close views from Fuji. Look at frames 689, 696, 706 and 741. At the last date, a leaf grows across 60, so use 61.
* **64** follows the change in depth as the flower turns out of its bud. **65** is a closer side view. The original copies of 60 and 61 remain available for comparison.
* **41** is the flowering neighbour with the falling standard. **20** and **21** are the whole vine and portrait composition.
* To inspect one flower, select **K • 000.06**. The original **In bud** key controls time. **Fuji • unfurling turn** rotates the banner on an arc. **Fuji • tired silk** now also carries a little movement from the hanging stem before the flower ages. The lining and the five petal surfaces are in the same mesh. Render-only subdivision does not replace its 157 editable points.

## Files and reproduction

Verify the untouched package with `sha256sum --check SHA256SUMS`. Run any reproduction in a separate empty directory with a copy of **source/**, not inside either archive. The **previous package** is [Fuji at 6495b69](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/6495b69ea1eca2b23af58dd238332d406f18d16e/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Wisteria). Its scene digest is `2d534348312d1efce375a54907426a453fbae97088604925e5ebb41cb0591225`. Use the entire folder so the measurements and four matched pictures can be checked.

The source uses Bash, official Blender 4.3.2 (build 32f5fdce0a0a), CPU OpenImageDenoise 2.3, Python 3.11+, NumPy, zstandard, Pillow, FFmpeg with libx264, and ffprobe. Only the optional portrait render requires the archived Front Verge scene and Liberation Sans. Use absolute paths and put Blender on PATH.

```sh
export PREVIOUS=/path/to/16-restored-proof/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Kasaneiro.blend"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export READBACK="$PWD/scratch/cages" FRAMES="$PWD/scratch/frames"
```

To **inspect the delivered file**, copy the supplied .blend and repack-check.json into this scratch directory. Skip authoring. To **make a new copy from Fuji**, use an empty destination instead, then:

```sh
blender -t 1 -b --factory-startup --disable-autoexec \
 "$PREVIOUS/Wisteria-Fuji.blend" --python-exit-code 1 -P source/kasaneiro.py
python3 source/repack.py "$TARGET" 18
```

The editor checks the input SHA-256 and refuses to overwrite any existing destination. It retains Fuji's meshes, calendars and cameras and stores its own source in Blender texts. **pleat.py** uses each flower's own span and local frame to layer five existing petal nets and shape the rim. **crease.py** relaxes local twist while locking the full surfaces that will detach. **give.py** samples the parent raceme's existing trailing breeze with a short lag. Its result is a set of ordinary editable keys, not live physics. **satin.py** uses the existing Lamina mapping, a lighter inner cup and a custom age value on each of 296 non-cast blooms. **lens.py** animates optical focus from the moving surface without removing the leaves in front of it.

**repack.py** recompresses Blender's seekable Zstd blocks without changing any uncompressed byte. It compares the two uncompressed SHA-256 values before replacing anything. Re-saving Blender scenes changes the binary digest even for equivalent scenes. The supplied repack receipt only applies to the distributed file.

## Independent checks and rendering

```sh
for phase in audit baseline detail adult profile close; do
  THREADS=4 bash source/proofs.sh "$phase"
done
python3 source/stillcheck.py
```

Use an empty frame folder for a fresh encode. The stamp checker expects the supplied repack receipt or a fresh one for your own save. None of these checks calls the model authoring script. Independent one-thread petal measurements and four-thread rendering can also run separately.

1. **petalcheck.py** opens both native projects in sequence. It verifies 6,306 parent identities and socket coordinates, the bud and release schedules, the 156 full casting surfaces, and the eight detailed sprays. It evaluates the stored F-curves at thirteen points per opening in both springs. These are stored opening curves; a few second-spring keys may extend beyond the 1,092-frame playback range. The readback separately reports how many opening samples lie beyond it. The tip/heel ratio divides the halfway chord by the mean of the two endpoint chords. This is not a length measured along the curved surface. The separate opposing-diagonal test checks orientation of both triangulations of the 5 × 5 control grids.
2. **cross.py** compares those same openings and extra ageing poses. It checks triangle interiors on the five small calyx teeth against the five petal grids, and each grid against the other four, within each flower. It uses a fixed diagonal, excludes tangencies and coplanar contact and does not test neighbouring blooms, the centre lining, subframe continuity, or final subdivisions. It also measures each petal heel against the mean radius of its own five-sided cup. A heel inside that radius is not proof of a watertight join.
3. **runnercheck.py**, **checkbase.py**, **woodcheck.py**, **gauge.py**, **blade.py** and **contact.py** revisit the established leaves, roots, wood and cutting. **attachment.py** compares the original 179 raceme centrelines, flower sockets and falling standards. **audit.py** measures above-ground control geometry in the original composition, and **lineage.py** compares the results with Fuji. **sightlines.py** tests thirteen sample rays per flower against intervening compound leaves. These are geometry samples, not a pixel-occlusion guarantee. **margin.py** separately checks the actual three camera subjects with their Subdivision Surface modifiers temporarily enabled at render levels. It tags faces in memory to distinguish the lining, teeth and five panels. The check records strict triangle crossings and sampled distances to the cup, including its lining and teeth. Panels meeting the cup are expected. This is not the final render tessellation and does not measure every blossom.
4. The **baseline** step copies four original native photographs from the matching verified package after checking them against its SHA256SUMS. **still.py** uses the very same four optical setups, then the two focus-tracked views and the whole plant. **compact.py** prunes only dormant objects in a transient copy for frame 726. **context.py** adds the original Front Verge and layout in memory; the saved vine and ground are never merged.
5. **close.py** keeps the full visible canopy in the movie. Each row of **close.txt** is camera, native first and last frame, frame step and samples. **encode.py** encodes the source PNGs chronologically, then decodes all H.264 frames and checks each against its source. Timing is compressed and includes an edit to the next spring. The stills and film are native Blender evidence, not a live app or a claim of physical-device performance.

