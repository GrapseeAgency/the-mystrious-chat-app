# Reopen the vine

The animation runs in Blender 4.3.2 without scripting or external data. Disable automatic script execution. Open **Wisteria-Fuji.blend**, set camera **60** and scrub from frames 677 to 741. Switch to **41** around frames 748–758 to see the first dropped standards on the neighbouring spray. For a full-height specimen or profile, use 20 or 21. Even though the camera 60 constraint follows the bloom, the flower itself moves.

Run `sha256sum --check SHA256SUMS` before touching the package. For experiments use a **copy** of this folder; several commands produce files with the delivered names. The earlier [published Hikari folder](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/4e186d75ae7327ac1c7a1d013cf41e698f67aff8/assets/tree-birds/tree/archive/2026-12-13/15-seasonal-continuity/Wisteria) must stay intact, including its JSON receipts and CSV. On the restored machine the SHA-256 of its SHA256SUMS is `a4d0c49780669d2ece31eccf0134502b0de60835d600f17936bc16d3155b79d1`.

## Native authoring

Bash, official Blender 4.3.2 build 32f5fdce0a0a on PATH, Python 3.11+, NumPy, Pillow and zstandard. To encode the film: FFmpeg with libx264 and ffprobe. The optional temporary profile adds the archived Verge and Liberation Sans.

```sh
export PREVIOUS=/path/to/15-seasonal-continuity/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Fuji.blend"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Hikari.blend" --python-exit-code 1 -P source/fuji.py
python3 source/repack.py "$TARGET" 18
```

**fuji.py** checks the input digest, rejects the input as a destination, opens no external asset, and stores all five authoring scripts as editable Blender texts. **corolla.py** and **crease.py** work on the original vertices; no new crown or shadow tree. **tissue.py** layers the pigment on the shared Lamina coordinates. **lenses.py** adds lenses 60–63. The file saved by Blender is recompressed block for block by **repack.py**. The decoded stream SHA-256 must match before a replacement is allowed. The released scene, readbacks and renders use that repacked file. A fresh save can change binary metadata even where the scene is equivalent.

## Independent readback and Cycles

Use a scratch copy of the delivered package to check the **delivered** master. Skip the authoring commands above, supply the same PREVIOUS and GROUND variables, unset TARGET to use the master in this folder, and keep the frame folder empty on the first pass.

```sh
unset TARGET
export FRAMES=/path/to/empty-folder
THREADS=4 bash source/proofs.sh audit
for section in baseline detail adult profile close; do
  THREADS=4 bash source/proofs.sh "$section"
done
python3 source/stillcheck.py
```

For the delivered run the two petal reads used one thread; the remaining verification and final Cycles proofs used four.

The audit process never executes **fuji.py**. It reads independently evaluated data from disk.

- **petalcheck.py** runs twice, on the older and newer file. It hashes all flower/parent names, bud and release key times and values, the first four points of every stalk in both forms, and the 156 full donor surfaces. The seating test projects the tip-ring centre onto the line between the first two calyx ring centres. A negative value means the stalk stops short of the first centre plane; that does not prove the meshes never touch. At the temporal midpoint of each unfurling, the reach test measures the chord from control 29 to 49, divided by the mean chord of the closed and open forms. This is pose continuity in the local cage, not petal length along a curved surface. Both diagonals of every cell on five separate petal grids are tested for opposing triangle normals at thirteen evenly spaced opening times. A flagged cell is not proof of a visible fold or a physical penetration.
- **runnercheck.py** retests Hikari's four runners and 24 compound leaves at nine poses against the wood. **checkbase.py**, **woodcheck.py**, **gauge.py**, **blade.py** and **contact.py** check root stations, wood, diameters, blades and the young cutting. The last of these prunes unrelated objects in memory. **attachment.py** checks all flower clocks, sampled stalk contacts and 156 release events. **audit.py** checks the four framing lenses at selected poses, including control vertices over text regions. **lineage.py** compares those records with the published Hikari package.
- **still.py** adds only lens 60 in memory on the prior master. For 20 and 21, **compact.py** removes dormant mesh objects at frame 726 and limits light bounces. **context.py** brings Verge and reference UI geometry into memory only. No proof saves either scene.

- **sightlines.py** checks thirteen aimed rays per flower and time against the compound leaf control meshes. It's a camera-selection aid, not an intersection certificate or final visibility mask.
- **close.py** retains the whole visible crown in the movie. It removes only the legacy collection that never renders and uses two light bounces. In **close.txt**, each row is camera, first and last native frame, step and samples. **encode.py** encodes the PNGs in chronological order and verifies their decoded pixels against the corresponding originals. The selected ranges skip time at edits, including the final jump to next spring. At that cut you return to the original spray on lens 60. No optical flow, retiming by frame duplication, generated photographs, image warping or painted repairs.
- **stillcheck.py** compares Blender's native frame stamps, camera and sample count to **proofs.sh**, checks the comparison dimensions and records the source file digests. The repack receipt describes the delivered copy only; a new master needs a new receipt, not the old digest.
