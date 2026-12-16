# Fusa | Bent stalks with both original seats

The existing **Fusa • Japanese wisteria** scene is the same native editable from 1 through 1092. The existing **Hibiki | Cutting and three turns** scene still has three native Scene strips pointing to that single original plant. These are re-takes of its authored intervals, not additional independent years.

On a selected original floret, **Fusa · bending the original flower stalk** isolates the eight original stem faces, then makes a tapered circular tube from their three live ring centres. It rolls the bend along its original stem direction instead of making a flat flange at the turn. The two actual end outlines are copied from the existing flower and common axis; all original calyx and petal faces rejoin untouched. The actual flower forms, material slots, geometry at the calyx and original animation keys stay stored. Disable the particular modifier to see that object's exact cage.

**84** is the existing Musubi close lens. Frames 668 and 696 let you compare a swelling and an opening on their original plant. **83** at 1068 sees the return near the same earlier scar. **34**, **43** and **72** show cutting, young cane and older wood; **81** and **77** show turning leaves and the mature valve. **21** is the profile mockup; none of these images comes from a running app.

## Reproduce

Use the supplied **sealed Musubi** source folder or exact editable, master SHA-256 `bbcf1b26f9d49a11f4a0aeac9ba9fb5b95ae613bf4a44c7b26ae806c8f3be0c6`. The prior working source is required; this is a dependent chapter, not a from-scratch reconstruction. It is possible to open the distributed Fusa editable standalone. Use Blender 4.3.2 build 32f5fdce0a0a, CPU Cycles with OpenImageDenoise, Python with NumPy/Pillow/zstandard, Bash and FFmpeg with libx264. The temporary portrait requires Liberation Sans and the [published native Verge foreground](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend).

```sh
export PREVIOUS=/path/to/sealed/Musubi/Wisteria
export SRC="$PWD/source" TARGET="$PWD/Wisteria-Fusa.blend"
export FRAMES="$PWD/fusa-frames"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 THREADS=4
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

# Reproduce the included audited selection before authoring, if desired.
blender -b -t 4 --factory-startup --disable-autoexec "$PREVIOUS/Wisteria-Musubi.blend" \
  --python-exit-code 1 -P "$SRC/inventory.py"
python3 "$SRC/plan.py" pedicel-inventory.json "$SRC/pedicel-plan.json"
TARGET="$PWD/direct-save.blend" blender -b -t 4 --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Musubi.blend" --python-exit-code 1 -P "$SRC/fusa.py"
python3 "$SRC/compress.py" direct-save.blend "$TARGET" block-cache 520093696 far
mv Wisteria-Fusa.json repack-check.json
python3 "$SRC/decoded-sanity.py" "$TARGET" repack-check.json

for item in Musubi-Swelling Musubi-Spring-Seat Musubi-Return-Seat; do
  cp "$PREVIOUS/$item.png" "$item-Control.png"
done
for phase in anatomy calendar early small open return autumn profile; do
  bash "$SRC/proofs.sh" "$phase"
done
for band in '0 39' '39 78' '78 114' '114 135' '135 155'; do
  bash "$SRC/proofs.sh" inspect $band
done
python3 "$SRC/merge-profile-reads.py" "$PREVIOUS"
bash "$SRC/proofs.sh" gauge
for batch in '0 3' '3 1' '4 1' '5 1' '6 2' '8 1'; do
  bash "$SRC/proofs.sh" batch $batch
done
python3 "$SRC/encode.py" "$FRAMES" close
python3 "$SRC/compare.py" "$PREVIOUS"
```

For a shared renderer set `NATIVE_LOCK` to the common lock file. The chunks are read-only Blender evaluations. The film includes only distinct native poses and uses no generated intermediate frames. The numerical end-ring, section radius and curve checks do not measure every possible interaction with nearby leaves or test live app performance.
