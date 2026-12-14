# Velvet · native scene and reproduction

Velvet continues the published [Circlet master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c75744472b97fbc2785132b5da1ce300d39b78d3/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Magnolia) as a **separate** file. The dormant sheath shape, the stem markings, the live shoulders, some surface materials and the study cameras change. The original shape-key cages of both trees, blades and flowers are read from Circlet, not recreated.

* Input: `Magnolia-Circlet.blend` · SHA-256 `e658cf400605f18546de90fc144ef4a512cf9b5317e5294588203b9b1eb7e734`
* Input manifest: `SHA256SUMS.txt` · SHA-256 `393cb9eb95e4b11c471dade9c7bcf03662239dfdce90c43f03c41196ebf36a92`
* Software: Blender 4.3.2 (official Linux x64 build 32f5fdce0a0a), native CPU Cycles with Open Image Denoise. There are no playback scripts or external handlers required for the saved tree. To rebuild or verify, use Python 3.11+ with zstandard, NumPy, SciPy and Pillow, Node with sharp, Inter and Cormorant Garamond, FFmpeg and FFprobe.

## Recreate in a new folder

Use a separate empty working folder containing only a copy of `source/`. Set `BASE_DIR` to the absolute path of the Circlet folder. **Do not** save over any released file. The authoring program checks the input hash and refuses to overwrite an existing master. Compression, IDs and render device may change file hashes, even from equivalent geometry.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1 OIDN_NUM_THREADS=1 MALLOC_ARENA_MAX=2
base=$BASE_DIR/Magnolia-Circlet.blend
master=Magnolia-Velvet.blend
(cd "$BASE_DIR"; sha256sum --quiet -c SHA256SUMS.txt)
mkdir -p renders baseline scratch
cp "$BASE_DIR"/renders/Verge-Front.png renders/
for f in WinterNode Twig Blade Fork14; do
  cp "$BASE_DIR"/renders/"$f".png baseline/
done
readback() {
  input="$1"
  script="$2"
  shift 2
  blender -b -t 1 --disable-autoexec "$input" --python-exit-code 1 -P "source/$script.py" -- "$@"
}
readback "$base" baseline .
readback "$base" blades scratch input cache
cp scratch/input-blades.json .
# source/openings.json already contains the selected growth offsets.
# To repeat the angle search without overwriting that register:
cp source/angles.py scratch/
python3 scratch/angles.py scratch
cmp scratch/openings.json source/openings.json
readback "$base" velvet .
python3 source/cages.py "$base"
readback "$base" review . lineage check
readback "$master" blades . output
python3 source/contacts.py scratch
readback "$master" review . internodes refine unions profilemeter
readback "$master" review . verify flowerproof abscission
~~~

The prior input folder must include its original evidence file and renders. The two longer validation calls can be split by passing one name at a time after the dot. Run `refine` only after `internodes`. For an independent check of the published binary without saving, omit the authoring line. Use a copy of the released files with the two original masters in their respective locations.

## What the checks mean

* **baseline.py** verifies the four original PNG files byte for byte and measures the four evaluated lenses in a fresh open of Circlet. **playback.py** compares each against its new frame, full transform matrix, focal length, lens stop and focus distance.
* **cages.py** independently reads little-endian Blender 4.3 shape-key blocks from the two native files. Every zstd stream must end cleanly. It compares raw elements per named mesh object and key block in native order, including repeated use of shared meshes, not the visual result.
* **lineage.py** opens both files with script execution disabled. It compares age keys, positions and supports on the 1,016 wood axes of each form, secondary seasonal carrier cages and bud histories, the 16 blade donors, six large bud donors, 16 original cups, 176 part donors, seven packed maps and the fixed Mirror framing. It does not assert that every modifier, material or animation is identical.
* **blades.py** makes a read-only copy of the moving points before instancing, samples origins and reads the actual Blender triangles at nine dates in each form. It tests lamina faces against the trunk and primary nursery laterals, excluding the petiole, which is supposed to meet the wood. **angles.py** ranks small local turns of the involved blades, preferring the shortest unimpeded result in a discrete set. Its tolerance and unfolded surface are approximations. **contacts.py** measures the saved result against the original at the same dates rather than treating predictions as proof. All observed blade instances are included in the totals; the separate split at an input first-axis length of 0.10 uses the same scale criterion as the angle search. This is a comparison to the donor mesh, not a biological age cutoff. It is not a collision solver for every organ.
* **check.py** reads the two sampled sheaths and their complete closed folded skins, including every fibre root and the preserved first row. It matches the two halves by distinct mesh sizes and checks their paired origins through the seasonal animation. The crossing report uses actual Blender loop triangles in millimetres and counts a strand once when it meets any part of the folded shell. The nominal 0.041 mm root inset is measured relative to the authored panel diagonal, not necessarily the closest mesh triangle. Hair lengths and shell dimensions are **donor** values, scaled down on a juvenile shoot. The strands are tapered open ribbons, not solid cylinders.
* **internodes.py** compares the live surfaces, optical centres and active petioles. It deducts Flax and Fawn’s vertical focal offset. **refine.py** retests all sampled bark points on dates with a broad estimate above 0.0001 mm. A nearest-vertex radius bounds a box; triangles meeting the box are evaluated in float64. The reported contact errors are numeric upper bounds, not physical measurement accuracy.
* **unions.py** measures ten branch collars over their active ages. The crease narrows only the previous local rise, not the underlying branch cage. The check independently recomputes that change from the live branch radius, original swelling and local pressure fraction. The reported diameter is the first control ring, not the oblique silhouette.
* **verify.py, flowerproof.py, abscission.py** read the annual sequence, tepal release and leaf flight. The 24 annual cycles are frames 1145–9904: add day 1–365 to `1144 + 365 × (year − 2)`. The separate mature survey is not a continuation of this range. Cups include spent flowers and are not an open-bloom count.
* **profilemeter.py** tracks the root relative to the fixed Mirror view. **profile.cjs** records opacity over reserved rectangles separately from coverage under an illustrative opaque backing. The foreground grass is the prior Verge image. This is not a live UI.

## Native stills and film

~~~sh
export OMP_NUM_THREADS=4 OIDN_NUM_THREADS=4
shoot() {
  blender -b -t 4 --disable-autoexec "$master" --python-exit-code 1 -P source/studio.py -- renders "$1"
}
for group in node shoot wood floral field phone; do shoot "$group"; done
blender -b -t 4 --disable-autoexec "$master" --python-exit-code 1 -P source/movie.py -- scratch/movie
bash source/finish.sh scratch/movie
~~~

The existing PNGs and the movie scratch directory should be empty for a new proof. The renderer skips completed source PNGs for resuming the same run. The four files in `baseline/` are exact Circlet originals, not Velvet renders. The corresponding Velvet views use the same camera, date, pixel dimensions and sample count; no preview mesh or image generator is used. The tracked Amber camera moves with the scar as intended, so the ordinary WinterNode frame and movie include that movement. For a literal matched comparison the node batch takes one additional exposure, FixedWinter. At that exposure only, it releases the camera constraint in memory and sets the position from the Circlet frame; the original focus, aperture and rotation are kept. This is the last node exposure, and the scene is never saved. Plates use downsampled PNGs and captions in the margins. Native motion uses selected full-size stills plus additional 376 × 376 Cycles frames, with holds at 12 fps. The 50-pixel caption below each image is excluded from the decoded comparison. **evidence.py** checks dimensions, master identity, stream length and source counts. **playback.py** checks the matched images, annual age order, tepal count labels and every decoded frame against its declared native source after scaling.

