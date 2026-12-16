# Hirari | Carry the last drift

Start from the exact [Sawa editable](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2cb6814346d4fa33e7ba0433417a009819a4a22a/assets/tree-birds/tree/archive/2026-12-15/30-leaf-to-wood/Wisteria), SHA-256 `0073adb300135603a6650c880cd1eae89317bc802410f1e38221ac01169a21ed`. Open the final standalone `Wisteria-Hirari.blend` in Blender 4.3.2 build 32f5fdce0a0a.

The existing Aoba release mechanism already uses the same folded floret in its attached and airborne views. That surface stays intact. At retrospectively measured fast releases, an additive `delta_location` borrows more of the last two attached-petal movements and gently gives that offset back to the exact old path after nine native frames. All 296 original actions, visibility switches, release and landing times, plant tissues, the existing dedicated floret camera and old lens framing remain. To inspect the change, compare each selected flier with its three Hirari delta-location drivers temporarily muted and the corresponding offset reset to zero. Do not remove or retime the original action. The separate small **Hirari · departure momentum** controls are editable native curve sources.

## Reproduce

Use Python with NumPy and zstandard. Optional optical comparisons use FFmpeg and CPU Cycles with OIDN. Pictures and movie are deliberately outside the repository archive; source and numerical proof are retained.

```bash
export PREVIOUS=/path/to/published/Sawa/Wisteria
export SRC="$PWD/source" TARGET="$PWD/Wisteria-Hirari.blend"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

# The measured roster and accepted takeoff-plan are retained. In a scratch
# folder you can rederive them on the parent with roster.py and takeoff-plan.py.
TARGET="$PWD/hirari-direct.blend" blender -b -t 4 --factory-startup --disable-autoexec   "$PREVIOUS/Wisteria-Sawa.blend" --python-exit-code 1 -P "$SRC/hirari-takeoff.py"
python "$SRC/compress.py" hirari-direct.blend "$TARGET" pack-cache 520093696 far
mv Wisteria-Hirari.json repack-check.json
python "$SRC/decoded-sanity.py" "$TARGET" repack-check.json
for phase in lineage takeoff-readback; do
  blender -b -t 4 --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$phase.py"
done
python "$SRC/compare.py" "$PREVIOUS"
```

On the shared renderer, hold the common native lock for every Blender pass. Distances are scene millimetres along the existing motion paths. A conservatively combined proof retains the original full-vine camera envelopes and checks the actual adjusted flower positions. The study is not a live app test, an independent new growing year, or a claim about the biological mode of wisteria flower abscission, drag or continuous collision avoidance.
