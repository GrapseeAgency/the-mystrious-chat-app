# Editing and checking Mizue

The shipped scene is standalone: open Wisteria-Mizue.blend in Blender 4.3.2.
No script or external texture is needed for playback. The source below is a
one-time **in-memory edit** of the previous Ibuki master, preserved separately.
The history texts already inside Ibuki are unchanged. The earlier design
history and the archived 3,103-object collection are not substitutes for the live plant.

## Reproduce the edit

Run in a working copy of this directory with Blender 4.3.2 on PATH and the
original GitHub archive available. FFmpeg including libx264, ffprobe, Bash,
Python 3, Pillow, NumPy and zstandard are used outside Blender. The exact source
file is checked by SHA-256. No Blender script execution is needed to open or
scrub the finished scene.

```sh
export PREVIOUS=/path/to/10-growth-continuity/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Mizue.blend"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
blender -t 2 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Ibuki.blend" --python-exit-code 1 -P source/mizue.py
python3 source/repack.py "$TARGET" 17
```

The optional repack step brings the Blender output below the single-file Git
limit. It recompresses each block without changing its size in memory, rewrites
the seek index and asserts the same SHA-256 over **all** uncompressed Blender
bytes. Checking the compressed file hash is valid for the shipped file, not an
expectation that a fresh save of an equivalent scene has identical metadata.

## Reopen, check, render

Run in a copy: these steps replace the named reports and pictures. For the
shipped file no TARGET override is needed.

```sh
bash source/proofs.sh audit
bash source/proofs.sh stills
bash source/proofs.sh adult
bash source/proofs.sh profile
export FRAMES="$PWD/new-frames"  # an empty directory
bash source/proofs.sh film
```

- `audit.py` reports frame-specific occupied bounds and possible UI crossings
  from evaluated control cages. `gauge.py` checks the main stem every integer
  frame through the established collar transition. `lineage.py` compares this
  against the supplied PREVIOUS folder. The measurement is of the central cane,
  not the width of the entire twining braid.
- `blade.py` checks leaflet/midrib centreline continuity on the edited keys.
  `attachment.py` probes both flowers of each visible paired carrier against the
  axis in twelve poses. `contact.py` unloads unrelated adult data **in memory**
  and checks moving juvenile contacts through frame 398, with separate ground
  checks from first touch to disappearance of the 44 carried leaves.
- Shape controls remain in the editable mesh. Some juvenile leaves have gentle
  render subdivision not included in centreline or viewport-bound calculations.
- The proof scripts remove hidden data in memory only. The profile script
  appends the previously approved Verge ground and builds the reference UI with
  Liberation Sans locally, or set PROFILE_FONTS to the containing font folder.
  No app, gameplay or device test is performed.
- The motion shot list has camera, first frame, last frame, stride and samples.
  The encoder checks for missing or duplicated frames, hashes the native Cycles
  PNGs before encoding and decodes the complete resulting H.264 file.

