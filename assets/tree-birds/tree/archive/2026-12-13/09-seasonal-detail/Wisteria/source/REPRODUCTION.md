# Re-opening, rendering, and rerunning Shizuku

Use Blender **4.3.2**, with auto-run disabled. The plant plays without scripts
or external files. Frame 726 and camera 20 are the default. Only the optional
profile proof needs the matching Verge ground and Liberation Sans fonts. To
verify the delivery before doing any work run `sha256sum -c SHA256SUMS`.

The one-way continuation starts with the *exact* Wisteria-Kasane.blend in
GrapseeAgency/the-mystrious-chat-app at 13fe43e468a02f878b3b6c1e486ab0d1660fdeb8.
Paths below are relative to assets/tree-birds/tree/archive/2026-12-13:

* 08-natural-growth/Wisteria/Wisteria-Kasane.blend (required only for the edit).
* 08-natural-growth/Wisteria/{verified.json,primary-growth.csv} (for lineage).
* 04-grass-front/Anuxeve-Verge-Front.blend (only for the profile proof).

Work in a fresh copy, with blender, Python 3, NumPy, Pillow, ffmpeg with
libx264, and ffprobe on PATH. The example below expects a bash shell and an
absolute path in `ARCHIVE` to that earlier GitHub archive directory.

```bash
# From this package
export ORIGINAL="$ARCHIVE/08-natural-growth/Wisteria"
export GROUND="$ARCHIVE/04-grass-front/Anuxeve-Verge-Front.blend"
mkdir regeneration
cp -R source README.md regeneration/
cd regeneration
export TARGET="$PWD/Wisteria-Shizuku.blend"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
blender -t 2 -b --factory-startup --disable-autoexec "$ORIGINAL/Wisteria-Kasane.blend" --python-exit-code 1 -P source/shizuku.py
bash source/proofs.sh audit
python3 source/lineage.py "$ORIGINAL"
bash source/proofs.sh stills
bash source/proofs.sh profile
bash source/proofs.sh film
```

To review the supplied plant instead, copy the shipped .blend to the new
directory and skip the shizuku.py call. Do not run older embedded Noda/Fuji
scripts over this plant. Their texts are history. A separate save need not be
byte-identical. The checks measure animation and geometry, not serialisation.

## Verification

* audit.py samples the full 1,092-frame range, not just flowering. Its bounds
  refer to evaluated **viewport** control cages above ground. UI rectangle
  hits include leaves and petals in flight, even if a UI layer hides them.
  Absolute camera insets are fractions [left, top, right, bottom].
* gauge.py measures the 24-vertex core ring through frame 527. At that pose the
  root collar becomes joined. This is a radial measure near z = 84 mm, not a
  forestry diameter at breast height, nor total width including twining stems.
* attachment.py measures both pedicel bases against the moving centreline of
  their own raceme in twelve poses. It also checks that upper flowers begin
  before tip flowers. This is not a continuous collision or wind simulation.
* lineage.py compares inherited growth, key camera framing and active mesh
  counts by collection against the earlier report. New leaves on the renewal
  shoot and persistent loose standards are tracked separately.
* still.py uses the master lights, geometry, camera and materials with CPU
  Cycles and denoising. At 726 only, compact.py omits dormant meshes in the
  transient render process. context.py appends the unchanged, hash-checked
  grass and constructs the Blender phone-layout mockup only in memory. Set
  PROFILE_FONTS if Liberation Sans Regular/Bold are outside the default path.
* film.py renders original poses, not interpolated stills or a browser
  substitute. pacing.txt records lens:start:end:step:samples per shot. For
  smaller motion proofs the file uses CPU Cycles at 360 × 640, denoising and
  reduced bounce and sample counts. The cut toward the flowers at frame 708
  and back to the whole vine at 763 is intentional. The native default is 30
  fps over 1,092 frames; the review is a separate sampled time-lapse at 16 fps.
  encode.py verifies dimensions, all expected PNGs, uniqueness and full H.264
  playback. It does not claim device performance. FRAMES may point to an empty
  directory outside the package; reuse that directory only to resume a render
  from this same exact master. No temp frames are needed to play the movie.
