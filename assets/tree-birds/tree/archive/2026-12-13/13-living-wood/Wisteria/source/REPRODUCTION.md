# Reopening and reproducing Kioku

The shipped file opens and plays in official Blender **4.3.2**. Keep
automatic Python execution **off**. A normal open requires no network,
add-on, linked library or external texture. The older embedded text blocks
record earlier versions, not startup code. The external README and reports
here refer to this release.

## Regenerate from an untouched source

In a fresh scratch copy of this directory, set **PREVIOUS** to a verified
checkout of the preceding Kasumi folder. Keep the supplied original and new
files elsewhere. The editor verifies the input SHA-256. No old file is edited.
Use Bash with Blender on PATH, Python 3.11 or newer, NumPy, Pillow, zstandard,
FFmpeg with libx264 and ffprobe.

```sh
export PREVIOUS=/path/to/12-botanical-continuity/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Kioku.blend"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Kasumi.blend" --python-exit-code 1 -P source/kioku.py
python3 source/repack.py "$TARGET" 18
```

The final optional compression pass fits the scene within the repository
per-file limit. `repack.py` preserves the seek table structure and verifies
the decoded hash of all blocks before replacing the **new** output only.
`repack-check.json` records the byte-for-byte result for the supplied master.
A separate save on another machine may contain different metadata.

The central shoot and its original 24-sided measuring station remain
unchanged. `grain.py` adds rest coordinates, surface exposure and formation
time on the wood. `cambium.py` maps new inner faces to ring pairs in the
growing wood while retaining all old shape clocks and centre axes.
`collars.py` edits the dormant stub on each of eight temporary shoots, then
forms a wound at that shoot's original angle and insertion. `optics.py`
adds seven independent study cameras without touching the profile lens.

## Read back and render

Use these commands only in a working copy. Scripts write proof files to
the package directory. Use a new, empty FRAMES directory each time.
For the profile proof alone provide the approved original verge file and
Liberation Sans; PROFILE_FONTS may point to the local font directory.
The original soil/grass master never gets edited.

```sh
bash source/proofs.sh audit
bash source/proofs.sh baseline
bash source/proofs.sh detail
bash source/proofs.sh adult
bash source/proofs.sh profile
export FRAMES="$PWD/fresh-frames"
bash source/proofs.sh film
```

- `woodcheck.py`: evaluated growth keys of the ridges and collars, radial
  position of buried sections, and change in exposed cut radius.
  The previous-gap statistic counts stored ring pairs, not visual pixels,
  different stems, or separate visible events. The long ridges preserve
  the same linear clock as their hosts; short central ribs are sampled at
  their own shape poses. There is no collision guarantee.
- `audit.py`, `gauge.py` and `lineage.py`: compare framing, dates of the
  six arms and the 527 retained primary diameter samples. The measurement
  is 84 mm up the core, not total girth of the older braid. Geometry
  reports apply to controls before render smoothing.
- `blade.py`, `attachment.py` and `contact.py`: replay leaflet, flower,
  wound-independent bud and juvenile trajectory checks from the same
  reopened scene. Contact tests prune unrelated geometry only in memory.
- `baseline` renders **only the comparison still** from the verified old
  Kasumi, at F401 using camera 26. The matching Kioku image has the same
  camera, frame, resolution and sample count. Other views are Kioku.
- `pacing.txt` gives camera:first:last:stride:samples. The movie is a
  native Cycles time-lapse, not interpolated frames. `encode.py` validates
  ordered PNG hashes and decodes the H.264 file from start to finish.

Compare published files using `sha256sum --check SHA256SUMS` from the
original package before running any reproduction scripts. Reproduction
does not require frame-for-frame pixel equivalence across different GPUs,
CPUs or Blender versions.

For a standalone wood readback without rerunning the older geometry
checks use the already repacked target (from the package directory):

```sh
blender -t 1 -b --factory-startup --disable-autoexec \
  "$TARGET" --python-exit-code 1 -P source/woodcheck.py
```
