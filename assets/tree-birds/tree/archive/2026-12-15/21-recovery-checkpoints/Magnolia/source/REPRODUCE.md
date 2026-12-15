# Reproducing Silk

The editable project is [Magnolia-Silk.blend](../Magnolia-Silk.blend). Opening it in Blender does not depend on Python autorun, extra plug-ins, this workbench or external textures. Scene **01** is the field tree. **03** contains the reusable botanical source meshes. **04** is the trained portrait study. There is one timeline; the first part is the mature seasonal study, and the part beginning at 1145 is the year-by-year calendar.

## Source and boundaries

The parent is the [Unfurl folder at 4f372f8914c75181a2326bf12fa5aa86d859424a](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/4f372f8914c75181a2326bf12fa5aa86d859424a/assets/tree-birds/tree/archive/2026-12-14/19-seasonal-transitions/Magnolia). Use the complete folder, not only its Blender binary. Other trees, the app and the old archive are not edited.

Use separate directories for input, output and scratch. Below, `SRC` is the checked-out Silk release and `OLD` is the complete parent folder. Use ordinary Linux paths, Blender 4.3.2 with Cycles CPU + Open Image Denoise, a C++17 compiler, Python 3.11+ with NumPy, SciPy, zstandard and Pillow, Node with Sharp, Inter and Cormorant Garamond, FFmpeg and FFprobe. Run processes sequentially; a single render can take several GiB. Proof scripts run against a saved project. Rebuilding the study is a separate, optional step. Compression and internal IDs can differ between saves. Re-run the readbacks for any fresh master.

```bash
set -eu
: "${SRC:?Silk release directory}" "${OLD:?Unfurl directory}"
B=${B:-blender}
: "${D:?Choose a fresh output path}" "${W:?Choose a fresh working path}"
test ! -e "$D" && test ! -e "$W" || exit 2
mkdir "$D" "$W"
mkdir "$D/renders" "$D/baseline" "$D/optics" "$W/movie"
cp -R "$SRC/source" "$D/source"
cp "$OLD/unfurl.json" "$D"
cp "$OLD/output-blades.json" "$D/input-blades.json"
cp "$OLD/renders/Verge-Front.png" "$D/renders/"
P="$OLD/Magnolia-Unfurl.blend"
M="$D/Magnolia-Silk.blend"
S="$D/source"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 OIDN_NUM_THREADS=4 VIPS_CONCURRENCY=1 MALLOC_ARENA_MAX=2
run() {
  f=$1; scr=$2; shift 2
  "$B" -b -t 4 --disable-autoexec "$f" --python-exit-code 1 -P "$S/$scr.py" -- "$@"
}
(cd "$OLD"; sha256sum --quiet -c SHA256SUMS.txt)
echo '5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312  '"$P" |sha256sum -c -
g++ -std=c++17 -fPIC -shared -O3 "$S/pairs.cpp" -o "$W/pairs.so"
```

### 1 · Choose one master

To test the supplied master, use:

```bash
cp "$SRC"/{pitch.json,silk.json,Magnolia-Silk.blend} "$D/"
```

To reconstruct it instead, start with the same empty setup and run **only** the block below. The checked-in pitch register can be copied in place of running the first two commands. The solver is optional at playback.

```bash
run "$P" orient "$W/reference" 9693 9721 9738 9795 9826 9830 9850
python3 "$S/solve.py" "$W" "$D"
run "$P" silk "$D"
```

- `silk.py` inserts a live group between the existing upper-surface fit and the lower-surface copy. A source vertex indexes its two adjacent axial rings, original ribbon base and progress along the ribbon. The updated surfaces respond to the donor's current fold before instancing. The original edge anchor indices and lower-fibre roots are unchanged. A shorter variant of edge fibre 848 missed the surface on seven samples during development; this fibre retains the whole original profile on every donor. A proximity channel guides the material's colour delay; it does not change the release dates.
- `orient.py` exports two original carrier point arrays and the deformed blade skins, just before instancing. At midsummer on the new tree it also compares actual emitted instance matrices to the per-point calculation. No probe is saved to the file.
- `solve.py` uses seven mature field dates, not the presentation camera, for the angle search. The test leaf keeps its unmodified pose. The two original obstructions turn first; there is then a bounded search on other active outer stations of the same donor. Poses that introduce a new neighbour crossing at any of those seven dates are rejected. The supplemental rotation follows the living leaf and relaxes in flight. Nothing is deleted or scaled smaller to achieve clearance.
- `pairs.cpp` builds triangle hierarchies from the observed surfaces and performs double-precision segment/triangle tests. Touching edges, nearly coplanar triangles and numerical tolerances can affect counts. The separate post-save pass repeats the measurement on the new exported points and seven extra dates that were never used in the fit.
- `survey.py` and `trial.py` are optional inspection tools. Neither is needed to reproduce the release. The latter creates low-sample photos to help choose the lenses, not the final studio files.

### 2 · Reopen and measure

```bash
run "$P" lineage "$D"
python3 "$S/cages.py" "$P"
frames='9685 9693 9711 9721 9738 9754 9795 9810 9826 9829 9830 9833 9842 9850'
run "$P" orient "$W/reference" $frames
run "$M" orient "$W/after" $frames
python3 "$S/angles.py" "$W" "$D" $frames
run "$P" review "$D" before veins
run "$M" review "$D" veins fibres check journey
run "$M" blades "$D" output path
run "$M" review "$D" internodes refine unions profilemeter
run "$M" review "$D" verify flowerproof abscission
python3 "$S/compare.py"
```

`lineage.py` re-opens the child from the parent process to check raw annual station data, branch ancestry and packed resources. `cages.py` independently parses the original zstd Blender blocks without loading the modifier stack. Neither claims the modifiers or materials remained unchanged. The blade audit is of nursery skin against woody triangles. The crown audit instead counts intersections **between** attached blade skins in the field tree. Do not add these counts. The vein tests use actual evaluated surface contact. They do not assert watertight joins or sap flow.

### 3 · Recreate the optical pairs and plates

```bash
run "$P" reference "$D"
for group in crown join spring vein loupe air bud wood tip field phone; do
  run "$M" studio "$D/renders" "$group"
done
node "$S/profile.cjs"
node "$S/plates.cjs"
```

The first five comparison photos are unmodified PNGs from the parent release. The new Bower and Ripple comparisons open the parent tree and append just two fixed cameras in memory, using no geometry from the new tree. `reference.py` records those optics and never saves the parent scene. `playback.py` checks all seven pairs against their image sources, frame, resolution, camera, focus and sample count. The raw portraits end in `-Trained.png`. The separate composited phone examples use the prior grass plate, background, labels and a foreground backing. They are proof of a framing choice, not app integration.

### 4 · Film and checks

```bash
run "$M" movie "$W/movie"
cp "$W/movie/shots.json" "$D"
node "$S/film.cjs" "$W/movie"
ffmpeg -nostdin -v error -framerate 12 -i "$W/movie/labelled/%03d.png" \
  -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart "$D/Magnolia-Silk.mp4"
python3 "$S/evidence.py"
python3 "$S/playback.py" "$W/movie"
```

The movie is a time study with held poses, not real-time device playback. A shot already present at larger resolution is resized from that native photograph. All other poses use a direct Cycles render. Only the caption strip sits outside the picture. The decoder compares the full image above each caption with its native source, once for every held frame. The temporary frames are reproducible and not duplicated inside the release. Use fresh output and frame directories if changing any shot.

