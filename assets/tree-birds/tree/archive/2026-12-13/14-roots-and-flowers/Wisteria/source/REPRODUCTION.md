# Opening, reproducing and checking Nebari

Open the shipped **Wisteria-Nebari.blend** in Blender 4.3.2 with automatic
Python execution off. No plug-ins, external textures or linked libraries
are needed to play the saved plant. The text blocks are notes and source,
not startup code. The first README inside the scene is the viewing guide
as it stood before the checks and proofs were added to this folder.

Use `sha256sum --check SHA256SUMS` from the delivered folder **before**
reproducing anything. The following commands write new files. Work in
a separate scratch copy, not in either original archive.

## Authoring from the exact parent

Use Bash, official Blender 4.3.2 on PATH, Python 3.11+, Pillow, NumPy,
zstandard, FFmpeg with libx264, and ffprobe. PREVIOUS is the complete
[Kioku folder on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/bec5b7954ffe028c2d19cb42e8898fa9a64292eb/assets/tree-birds/tree/archive/2026-12-13/13-living-wood/Wisteria),
including verified.json and primary-growth.csv. GROUND is required only
for the separate profile demonstration. From the root of the scratch
copy, with a writable destination and `source/` alongside `README.md`:

```sh
export PREVIOUS=/path/to/13-living-wood/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Nebari.blend"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Kioku.blend" --python-exit-code 1 -P source/nebari.py
python3 source/repack.py "$TARGET" 18
```

The editor checks Kioku's archive SHA-256 and refuses the source path as
a destination. The optional compression pass only repacks seekable Zstd
blocks in the **new** file. It compares SHA-256 hashes of every decoded
byte before substituting the compressed copy. The recorded check is
`repack-check.json`. Metadata, including the embedded pre-proof README,
can differ on a fresh save. A separately saved master need not have the
same compressed bytes as the delivered one.

- `soil.py` takes the four old roots and the stem below the original
  measuring station into the soil. A distance field changes only their
  vertical coordinates near the ground, leaving the upper plant alone.
  The eight short winding ribs are seated again at their own poses. The
  welded mature collar inherits its grain, age and tone from the closest
  pre-weld source triangles; the five later shoulders follow their former
  growth dates but now develop around buried ends.
- `laterals.py` gives the cutting four local roots. Twenty more grow from
  existing primary sections. Each carries two finer branches. Their
  shapes are local samples around this base, not the whole root system.
- `heel.py` fits the original young heel to the changing stem, with
  four local roots and a soft undercut over the basal face.
- `lenses.py` introduces cameras 49–54. Existing cameras, the studio
  plane, seasonal clocks and the layout are not repositioned in the file.

## Reopening and proof

To use the delivered master instead of regenerating it, set the same
environment variables, skip the authoring block and use the following
commands in a working copy. Supply a **new, empty** frames folder and
Liberation Sans for the profile mock-up (PROFILE_FONTS can specify the
font directory). These commands write receipts, stills and a short film.

```sh
THREADS=1 bash source/proofs.sh audit
bash source/proofs.sh baseline
bash source/proofs.sh detail
bash source/proofs.sh adult
bash source/proofs.sh profile
export FRAMES="$PWD/fresh-frames"
bash source/proofs.sh film
```

1. `checkbase.py` compares terminal-ring heights with the unaltered
   18 mm studio datum. It reads the control shapes and evaluated curve
   weights through frame 527, not final subdivided pixels. The two
   `*-stations.json` files distinguish entire rings above the floor
   (minimum vertex height positive) from rings entirely below it
   (maximum height negative). A ring checked on many different frames
   counts repeatedly. Side-root sockets and fork centres are compared
   to their moving parents, through each local growth interval. The
   heel check compares 11 points at each end of the small swelling
   with the corresponding radii on the actual animated stem.
2. `woodcheck.py` rechecks the original long ridges, short ribs and
   pruning scars. Its historical pre-Kioku separation fields are not
   a measure of what changed in Nebari. `audit.py`, `gauge.py` and
   `lineage.py` compare profile framing, arm births and core diameter
   against the parent. The core station is at Z = 84 mm, not the
   girth of the whole mature braid. `blade.py`, `attachment.py` and
   `contact.py` repeat the inherited leaf and flower checks. These
   are selected measurements, not a guarantee of no collisions.
3. `baseline` reopens **Kioku** only for the old station record and
   matching camera 26 at frame 219 and camera 43 at frame 357. The
   corresponding Nebari proofs match lens, pose, samples and resolution.
   `Nebari-Before` and `Nebari-After` are consecutive **Nebari** poses
   526 and 527 on camera 53, not an old versus new pair.
4. Cameras 50–52 temporarily lower the neutral Sweep object to −0.39 m
   to reveal what is buried. This does **not** move the vine. All other
   shots retain the original ground height. The profile is a studio
   mock-up of the mobile composition with the earlier verge loaded
   transiently, not an app screenshot. Rendering never saves over a
   master. Dormant objects may be pruned in the working scene only.
5. `pacing.txt` lists camera:first:last:step:samples for the native
   Cycles time-lapse, not interpolation. Its first three shots are
   below-grade studies; the last returns to the normal soil line.
   `encode.py` compares every decoded RGB frame with its corresponding
   native PNG and records both hashes in `movie-check.json`. GPU, CPU
   and library differences can change exact render hashes.

The film cuts from the cutting to the first winter at frames 94 → 163.
That avoids showing a carpet of leaves resting on an invisible datum
during a below-grade shot. The original shedding and landing keys remain
in the scene; examine 123–162 with the floor at its normal height instead.

The station reports also compare every welded vertex with the nearest
separate control triangle at 526 and 527. At 527 the old controls are
hidden but retained. Their interpolated grain coordinates, establishment
date and tone are compared with the welded attributes. This is a one-way
numerical comparison, not a measure of visual smoothness: adjacent
triangles can tie at the seam, and a small number of outliers is expected.
