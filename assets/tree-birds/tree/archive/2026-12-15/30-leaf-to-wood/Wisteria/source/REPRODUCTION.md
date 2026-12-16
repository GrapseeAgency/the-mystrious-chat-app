# Sawa | When a leaf brushes wood

The exact starting editable is [Uke · The small living cup](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/0d67a3be2b1fef6be7ee6067b0ff53ecc2f4cf58/assets/tree-birds/tree/archive/2026-12-15/29-living-calyces/Wisteria), Blender SHA-256 `c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc`. Open the standalone `Wisteria-Sawa.blend` in Blender 4.3.2, build 32f5fdce0a0a. Both original scenes, the 1–1092 source dates, 1815-frame linked review, old lens framing and all previous editable cages remain. The review's repeating linked ranges are not independent new years of growth.

## Edit the living leaflet

Each selected compound leaf wears a removable **Sawa · brush relief** modifier. It turns only that leaflet about the current center of its own short stalk. The three inlet points, every other leaflet and the leaf's actual central stalk remain fixed. All prior shape keys and visible actions still drive the plant; the added narrow angle track lives on its own small control in the **Sawa · Leaflet contact curves** collection. Disable that modifier for a live comparison at the identical date. The angle follows a bounded, shaped correction through measured old-cane encounters; it does not replace original wind motion or claim a solved physical interaction beyond the native samples.

## Reproduce the essential evidence

The original Uke release is required for exact comparison. Use its verified files; the following steps do not modify that editable. Install NumPy and zstandard for Python; use CPU Cycles with OIDN for optional images. The optional comparison clips and pictures are separate from the source archive.

```bash
export PREVIOUS=/path/to/published/Uke/Wisteria
export SRC="$PWD/source" TARGET="$PWD/Wisteria-Sawa.blend"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
# Archived contacts-plan.json is the accepted subset. The survey and
# fitted alternatives remain executable sources, not a new plant generator.
TARGET="$PWD/sawa-direct.blend" blender -b -t 4 --factory-startup --disable-autoexec   "$PREVIOUS/Wisteria-Uke.blend" --python-exit-code 1 -P "$SRC/sawa.py"
python "$SRC/compress.py" sawa-direct.blend "$TARGET" pack-cache 520093696 far
mv Wisteria-Sawa.json repack-check.json
python "$SRC/decoded-sanity.py" "$TARGET" repack-check.json
for phase in lineage framing contact-readback; do
  blender -b -t 4 --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$phase.py"
done
python "$SRC/compare.py" "$PREVIOUS"
```

On a shared renderer, take the common native lock before starting a Blender read. **Contact readback** recomputes indexed blade geometry from the saved editable with only the added relief temporarily toggled, then compares actual panel intersections and independent triangle-edge probes. **Framing readback** conservatively combines the exact prior whole-vine projection with the actual new leaf positions on all 155 native study dates. The intent is to improve the selected visible contacts without making unsupported promises about every surface, render-thickened tissues, physical simulation, or installable profile behavior.
