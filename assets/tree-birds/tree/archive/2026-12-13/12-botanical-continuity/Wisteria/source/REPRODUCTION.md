# Reproducing Kasumi

The finished master opens as a standard Blender 4.3.2 file. Scrub the
timeline without enabling script execution; none of these scripts are
required for playback. The earlier text blocks and hidden archive collection in
the file preserve the edit history. For the latest release, check the external
README and receipts supplied alongside this exact scene.

The creation script checks the SHA-256 of an untouched Mizue file. Run in a
scratch copy of this package. Paths below are examples, not external runtime
dependencies. Requirements: official Blender 4.3.2, Bash, Python 3 with
Pillow, NumPy and zstandard, and FFmpeg/ffprobe with libx264. For the optional
profile, the helper uses Liberation Sans (set PROFILE_FONTS to the directory if
needed) plus the checked clean ground master from this archive.

```sh
export PREVIOUS=/path/to/11-living-tree/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Kasumi.blend"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Mizue.blend" --python-exit-code 1 -P source/kasumi.py
python3 source/repack.py "$TARGET" 18
```

Kasumi retains the two 152-vertex floral islands of each of the 3,153
old paired objects as independent objects: no replacement clone of the vine,
no flattened visual impostor. Each calyx gets five extra vertices at its
rim. Only the new flower control surfaces use a local drawing grid (under
one micrometre per coordinate of rounding before scaling). Socket centres
stay unrounded. The optional repack runs *after* Blender saves, and verifies
the SHA-256 of **every uncompressed byte** before replacing its temporary
encoding. Regenerated Blender metadata may produce different file hashes.

```sh
bash source/proofs.sh audit
bash source/proofs.sh detail
bash source/proofs.sh adult
bash source/proofs.sh profile
export FRAMES="$PWD/new-frames"  # empty folder
bash source/proofs.sh film
```

- `attachment.py` checks the actual reopened controls, both spring opening
  sequences, 20 poses of socket contact and the surface and release of each
  of the 156 tracked loose petals. The donor's 25 vertices are compared with
  those of the incoming petal in world space at the last full pose. The
  visibility handoff is halfway between frames. One frame later the original
  sheet has gone, and in the next bloom each has recovered.
- `audit.py` and `lineage.py` check 155 poses of framing, the relationship
  to the original profile and all pre-existing age gates. `gauge.py`
  measures the original central cane at 84 mm over 527 frames. This is not
  the diameter of the whole braid. `contact.py` and `blade.py` repeat the
  juvenile socket, litter and leaf checks on the current master.
- Render scripts prune dormant data only in memory. Render subdivision, wind,
  native materials, perspective and depth of field stay in the file.
  Results are offline Blender mockups, not app screenshots.
- The film shot list is camera:first:last:stride:samples. The encoder checks
  the ordered source frames for missing or duplicated images, writes their
  individual hashes and decodes the full H.264 result. Frame hashes document
  this run and are not a claim of cross-machine pixel equivalence.

