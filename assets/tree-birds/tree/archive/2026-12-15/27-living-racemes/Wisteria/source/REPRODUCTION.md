# Musubi | The small connection under a raceme

Open **Wisteria-Musubi.blend** in Blender 4.3.2. The active **Musubi • Japanese wisteria** scene is the editable 1–1092 authored plant. The **Hibiki | Cutting and three turns** scene still uses the same plant via three native Scene strips. The edits do not create independently aged new years.

Select one of the original raceme objects. The **Musubi · original raceme at its wood seat** modifier reads a local displacement for three old basal rings. The older wood, old fruit remnant, stages, distal flower geometry and hanging actions are not replaced. **Musubi · living peduncle skin** fades a mild tissue response into the original green. Toggle the modifier to inspect the original cage.

**84** follows the same site through the earlier swelling and bloom. **83** at 1068 is the prior Fushi close lens and date; **64** at 706 sees its larger group of flowers. **34** and **43** show the original early cutting and cane, **72** examines older wood, **81** covers autumn, **77** shows the fitted seed in the valve, and **21** is the original profile-like camera.

## Reproduce

Use the [complete published Fushi folder](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1dcacee75dd9a7fb67bf5aaa13dfaf9b77f7e6d2/assets/tree-birds/tree/archive/2026-12-15/26-living-spurs/Wisteria), master SHA-256 `53346a2e9086add610a6493340f6eb020f14b1bbcaab4e668bbebd8ee18ace92`. Use Blender 4.3.2 build 32f5fdce0a0a, CPU Cycles/OpenImageDenoise, Bash, Python with NumPy/zstandard/Pillow, and FFmpeg/ffprobe. The optional native profile needs Liberation Sans and the already published [Verge ground](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend). These are offline mockups, not screenshots from a live device.

```sh
export PREVIOUS=/path/to/26-living-spurs/Wisteria
export SRC="$PWD/source" TARGET="$PWD/Wisteria-Musubi.blend"
export FRAMES="$PWD/flower-frames"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 THREADS=4
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

# To regenerate the included collar plan, run these two commands.
blender -b -t 4 --factory-startup --disable-autoexec "$PREVIOUS/Wisteria-Fushi.blend" \
  --python-exit-code 1 -P "$SRC/trace-seats.py"
python3 "$SRC/fit-seats.py" flower-probe.json "$SRC/collar-plan.json"
AUTHOR_RECORD="$PWD/musubi-author.json" TARGET="$PWD/direct-save.blend" \
  blender -b -t 4 --factory-startup --disable-autoexec "$PREVIOUS/Wisteria-Fushi.blend" \
    --python-exit-code 1 -P "$SRC/musubi.py"
python3 "$SRC/compress.py" direct-save.blend "$TARGET" block-cache 520093696 far
mv Wisteria-Musubi.json repack-check.json
python3 "$SRC/decoded-sanity.py" "$TARGET" repack-check.json

cp "$PREVIOUS/Fushi-Return-Seat.png" Fushi-Return-Seat-Control.png
cp "$PREVIOUS/Fushi-Flowering.png" Fushi-Flowering-Control.png
for check in geometry calendar early connect return later profile; do
  bash "$SRC/proofs.sh" "$check"
done
for batch in '0 3' '3 1' '4 1' '5 1' '6 2' '8 1'; do
  bash "$SRC/proofs.sh" batch $batch
done
python3 "$SRC/encode.py" "$FRAMES" close
python3 "$SRC/compare.py" "$PREVIOUS"
```

Set `NATIVE_LOCK` to the common lock file if several projects share the runner. The fit uses local reference planes as proposals and the separate native reader checks the resulting ring geometry, including the signed side of the actual woody support and actual sleeve. A negative sample is on the inner side of the nearest face; this isn't a blanket collision certificate. The film uses distinct native rendered poses, without motion interpolation.
