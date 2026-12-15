# Clasp | Reopen the same vine

The starting editable is the published [Grain archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/16368b9f502a13efe02846356c69d614e1578f05/assets/tree-birds/tree/archive/2026-12-15/22-native-continuity/Wisteria). Its SHA-256 is `bd7b08f4c2648afdd4a71cb6226a8d8e893d3162859243cbcb4b5511216d4c09`. To inspect the distributed scene, open it in Blender 4.3.2 with auto-run disabled. It uses no add-on, linked file, live app or solver. Native state is self-contained. Earlier text blocks remain in place; **00 · Clasp | Between the valves** is the current page.

## Look and edit

* The same cutting, cane and grown vine are in **34**, **43** and **20**. **21** is the established portrait frame. **72** watches an older runner near 620; **64** watches the opening flowers around 706; **75** follows new tissue as it emerges in the next spring.
* **81** is a tracking lens on one retained compound leaf at 820 and 902. Find its donor in the camera's custom field. Increase the plant camera field rather than scaling the leaf if checking the whole plant.
* On the selected unsmoothed leaf objects, the **Clasp · Veins held, lamina rounded** render modifier separates blade material from the existing stalk. The root row and central vein centres are protected with vertex crease; neighbouring blade cells are subdivided once. Stalk geometry goes through unchanged. Toggle the monitor to inspect a particular leaf interactively; do not enable all 566 at once on memory-limited hardware. Prior hair and shape controls remain.
* Follow **76** at 942 or 951 for the full shell, **77** at 945 to 949 to see the attached kernels swing, and **78** after the lowest kernel has left. The two halves are still the original native Grain valve tables. The new local seed motion reads the concave lining at the same three existing stations, then moves to a world-space pose without a jump. **79** looks across the coat where it stops on the studio surface.
* The cane's new surface turns on the same pith and tissue-age fields. The bark relief is shallow and does not displace the cage. The previous growth GIFs or app profile are not inputs to this scene.

## Separately reproduce

Freeze the release with `sha256sum -c SHA256SUMS`. Work in a new directory, with a copy of the source. Keep the previous archive untouched. Use Blender 4.3.2 build 32f5fdce0a0a, CPU Cycles and OpenImageDenoise; Bash, Python 3.11+ with NumPy, Pillow and zstandard; and FFmpeg/ffprobe with libx264.

```sh
export PREVIOUS=/path/to/22-native-continuity/Wisteria
export SRC="$PWD/source"
export TARGET="$PWD/Wisteria-Clasp.blend"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export FRAMES="$PWD/frames"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 OIDN_NUM_THREADS=6
export PYTHONDONTWRITEBYTECODE=1

(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
TARGET="$PWD/direct-save.blend" blender -b -t 6 --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Grain.blend" --python-exit-code 1 -P "$SRC/clasp.py"
python3 "$SRC/compress.py" direct-save.blend "$TARGET" block-cache 132120576 far
mv Wisteria-Clasp.json repack-check.json
```

A newly saved Blender session can differ in pointer bytes and final compressed size. The comparison is between two decoded streams of a **single** native save, never between the pixels of two different renderer runs. Use the precise compression parameters in `repack-check.json` when reproducing the release. Compression does not modify datablocks. Reopen the packed editable before publishing.

```sh
for job in identity audit gauge leafcheck recoilcheck; do
  blender -b -t 6 --factory-startup --disable-autoexec "$TARGET" \
    --python-exit-code 1 -P "$SRC/$job.py"
done
python3 "$SRC/finalcheck.py" "$PREVIOUS"
for phase in first spring pod portrait dates branch control; do
    bash "$SRC/views.sh" "$phase"
done
mapfile -t cuts < "$SRC/close.txt"
for start in 0 4 8 12; do
    bash "$SRC/views.sh" short "${cuts[@]:$start:4}"
done
python3 "$SRC/encode.py" "$FRAMES" close
```

**audit** precedes **gauge**; both read the saved timeline. **leafcheck** and **recoilcheck** temporarily discard unrelated objects, do not save, and sample their own relevant geometry. For the portrait only, use the [pinned grass foreground](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend) (SHA-256 `741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476`) and Liberation Sans Regular and Bold fonts. Set PROFILE_FONTS to the directory if installed somewhere else. No capture from a real app or phone was taken. Keep separate native jobs serialized if sharing a low-memory workstation. Optional `NATIVE_LOCK` points at the common lock file. 
