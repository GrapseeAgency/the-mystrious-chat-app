# Nodo | Native editing and proofs

Open **Wisteria-Nodo.blend** in Blender 4.3.2. The active **Nodo • Japanese wisteria** scene is the editable plant with its original 1–1092 calendar. The same central cane, six arms and flower, leaf and bud axes remain. Existing seed objects have revised shape and movement curves. **06 / Nodo · Fruit stalk scars** contains 68 parented remnants; each names its donor fruit and original floral axis. The existing **Hibiki | Cutting and three turns** scene still links three Scene strips to this one source, not to a second plant or to baked media.

* Cameras **34**, **43** and **72**: the small cutting (frame 4), young cane (93) and older wood (620).
* **64** at 706: fresh hanging flowers. **81** at 902: autumn leaflet. **77** at 947: the fitted kernels inside a moving valve. **78** at 956 and **79** at 978: free flight and the floor.
* **82** and **83** watch the same older fruit stalk before and after shell transfer. Compare the next spring from the same woody site. **75** retains the existing close spring leaves and racemes.
* **21** is the fixed profile view. The foreground and profile labels are staged only for the temporary native mockups. There is no app or device capture in this archive.

## Reproduce

The input is the [complete published Hibiki folder](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/74bc5f5fab435c88480c44bfe48b255caff90a27/assets/tree-birds/tree/archive/2026-12-15/24-seasonal-review/Wisteria). Its editable SHA-256 is `73b523db7446843929f5d027df9a4362681004899a0131e3ae9dfff839672c1b`. Use Blender 4.3.2 (build 32f5fdce0a0a) with CPU Cycles and OpenImageDenoise, Bash, Python 3.11+ with NumPy, zstandard and Pillow, and FFmpeg with libx264 plus ffprobe. The optional portrait needs Liberation Sans and the [published Verge foreground](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend). Set `PROFILE_FONTS` if your fonts are in a different directory.

Copy this `source/` folder into a new work directory before running anything. The authoring script refuses a wrong input or an existing target. If you already have the exact published Nodo editable you can skip the author and packing steps.

```sh
export PREVIOUS=/path/to/24-seasonal-review/Wisteria
export SRC="$PWD/source"
export TARGET="$PWD/Wisteria-Nodo.blend"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export FRAMES="$PWD/close-frames"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 THREADS=5
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

FIT_RECORD="$PWD/fit-authoring.json" TARGET="$PWD/direct-save.blend" \
  blender -b -t 5 --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Hibiki.blend" --python-exit-code 1 -P "$SRC/nodo.py"
python3 "$SRC/compress.py" direct-save.blend "$TARGET" block-cache 520093696 far
mv Wisteria-Nodo.json repack-check.json
python3 "$SRC/decoded-sanity.py" "$TARGET" repack-check.json
```

A separately built Blender file may differ byte-for-byte; the packaged lossless verification binds the final editable to its actual unmodified direct Blender save, including exact uncompressed bytes. For a shared machine set `NATIVE_LOCK` to the shared lock file so only one rendering or validation process is in memory at once.

```sh
for phase in calendar early soft seed seat profile compare; do
  bash "$SRC/proofs.sh" "$phase"
done
for reader in kernel_readback markcheck; do
  blender -b -t 5 --factory-startup --disable-autoexec "$TARGET" \
    --python-exit-code 1 -P "$SRC/$reader.py"
done
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
blender -b -t 5 --factory-startup --disable-autoexec "$PREVIOUS/Wisteria-Hibiki.blend" \
  --python-exit-code 1 -P "$SRC/kernel_readback.py"
mkdir -p "$FRAMES"
for batch in '0 3' '3 3' '6 1' '7 1' '8 1' '9 2' '11 1' '12 2' '14 1'; do
  bash "$SRC/proofs.sh" batch $batch
done
python3 "$SRC/encode.py" "$FRAMES" close
python3 "$SRC/compare.py" "$PREVIOUS"
```

The seed fit checks positions along the skin and lining at explicitly sampled instants near the switch. It models flat seeds filling in place and releasing with the original editable action, not a real-time collision solver. The scar audit compares the original pedicel base against the remnant in their actual parent frame; the modeled wound and its coloration are not histological measurements.
