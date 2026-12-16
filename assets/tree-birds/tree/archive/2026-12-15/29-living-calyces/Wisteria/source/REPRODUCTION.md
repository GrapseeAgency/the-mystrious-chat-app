# Uke | The small living cup

Open the standalone `Wisteria-Uke.blend` in Blender 4.3.2 (build 32f5fdce0a0a). The same Japanese wisteria authored from the cutting to the trained vine remains at native frames 1–1092. The three linked scene strips in the inherited Hibiki review do not represent independent newly grown years.

The original flower cage, its seasonal keys, and the original pedicel and petal faces remain stored. Disable **Uke · live sepal skin** on a flower to see the original coarse sepals. The new surface is built between the exact existing pedicel inlet and the old five sepal guides. It follows the original shape keys rather than replacing the bloom or replaying an overlaid effect. The rounded lip follows the five old guide teeth with a small inward fold. The untouched flowers with different modifier stacks are intentionally retained.

## Provenance and reproduction

Input: [Fusa | The little stalk between](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1b2b3fc8b3fed79a8321b3bc587b742f9749857c/assets/tree-birds/tree/archive/2026-12-15/28-living-pedicels/Wisteria); exact Blender SHA-256 `9c094f5ba6e1f9d8b442a5d1abc7cd92dd98f13dcd68d16141dd253aebad098d`. This is a continuation, not a new plant from scratch. Use Python with NumPy, Pillow and zstandard; FFmpeg with libx264; and Blender CPU Cycles + OIDN. Mockups use Liberation Sans and the previously published [Verge foreground](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend). No local references are required when opening the editable.

```bash
export PREVIOUS=/path/to/sealed/Fusa/Wisteria SRC="$PWD/source"
export TARGET="$PWD/Wisteria-Uke.blend" FRAMES="$PWD/uke-frames"
export GROUND=/path/to/Anuxeve-Verge-Front.blend
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 THREADS=4
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

TARGET="$PWD/uke-native.blend" blender -b -t 4 --factory-startup --disable-autoexec   "$PREVIOUS/Wisteria-Fusa.blend" --python-exit-code 1 -P "$SRC/sepal.py"
python "$SRC/compress.py" uke-native.blend "$TARGET" pack-cache 520093696 far
mv Wisteria-Uke.json repack-check.json
python "$SRC/decoded-sanity.py" "$TARGET" repack-check.json

cp "$PREVIOUS/Fusa-Early-Flower.png" Fusa-Early-Flower-Control.png
cp "$PREVIOUS/Fusa-Open-Pedicel.png" Fusa-Open-Pedicel-Control.png
cp "$PREVIOUS/Fusa-Return-Seat.png" Fusa-Return-Seat-Control.png

for stage in anatomy calendar early small close-before close-after open return autumn profile; do
  bash "$SRC/proofs.sh" "$stage"
done
for part in '0 39' '39 78' '78 114' '114 135' '135 155'; do
  bash "$SRC/proofs.sh" inspect $part
done
python "$SRC/merge-profile-reads.py" "$PREVIOUS"
bash "$SRC/proofs.sh" gauge
for batch in '0 3' '3 1' '4 1' '5 1' '6 2' '8 1'; do
  bash "$SRC/proofs.sh" batch $batch
done
python "$SRC/encode.py" "$FRAMES" close
python "$SRC/compare.py" "$PREVIOUS"
```

A shared machine can set `NATIVE_LOCK` for serial Blender use. In the dense views after 685 and the macro film, a transient camera pass omits only the racemes outside a generously padded optical field to keep CPU rendering in memory. The native edit and whole-plant views retain the entire plant; the phone spring proof uses the same local calyx shape on a lighter tessellation only at phone scale. Numeric shape readback measures the native whole-specimen insets, selected floret surfaces and original joints, not collision freedom, independent new seasons, or an installed profile app.
