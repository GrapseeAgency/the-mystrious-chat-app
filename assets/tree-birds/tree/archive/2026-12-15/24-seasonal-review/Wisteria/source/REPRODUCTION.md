# Hibiki | The plant and its review calendar

Open **Wisteria-Hibiki.blend** in Blender 4.3.2. The active scene, **Hibiki • Japanese wisteria**, is the editable plant with the original 1,092-frame calendar. The six arms, flower sprays, root measures and placement of the whole plant stayed the same. Edit the living objects here. The texture additions remain native nodes labeled **Hibiki ·**.

Choose **Hibiki | Cutting and three turns** with the scene picker, then open the Video Sequencer. It contains three **Scene** strips, each pointing to the single existing editable plant and its established whole-specimen camera. The review begins from frame 1, follows the miniature cutting and later trained vine, and then revisits the live adult scene range beginning around full bloom. It has 1,815 addressable frames at 30 fps. Adjust a trim or the timeline markers without touching the plant.

The two spring joins are editorial match cuts. Replaying an adult interval does not create more years of wood growth, a genealogy of new seeds, or persistent accumulated litter. The authored plant from cutting through its original return spring remains in the main scene. The reviews are not video files embedded in the editable and do not need external media or Python auto-run.

## Cameras

* **34** at 4: the first small cutting. **43** at 93: the same forming cane. **72** at 620: older wood from a side.
* **81** at 820 and 902: the same green compound leaf and the older blade at autumn, on the same camera path. **64** at 706 opens the flower tissue; **75** at 1050 shows the next spring; **76** at 951 shows the retained pod as it releases a seed.
* **20** is the fixed whole-specimen frame used in the native linked calendar. **21** is the phone-like orientation. The grass and labels are staged only for the temporary profile proofs. Those are offline Blender mockups, not genuine app screens.

## Reproduction

Use a new work directory containing this `source/` folder. Verify the archived folder with `sha256sum -c SHA256SUMS`. The authoring input is the [complete published Clasp folder](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3b4da809796da1c7e155734aaeae08d10cba4a00/assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Wisteria). Its exact editable hash is `c31d468afcd42dbfe55fc70ba56ba14fbe9a19e8fab102890eb8c56e60a2299a`. If you already have the distributed Hibiki editable, copy it and skip authoring.

Use Blender 4.3.2 build 32f5fdce0a0a, CPU Cycles with OpenImageDenoise; Bash; Python 3.11+ with NumPy, zstandard and Pillow; plus FFmpeg with libx264 and ffprobe. The optional portrait needs Liberation Sans Regular and Bold, and the [published Verge foreground](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend) SHA-256 `741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476`. Set `PROFILE_FONTS` if the fonts are installed in a different directory.

```sh
export PREVIOUS=/path/to/23-living-surfaces/Wisteria
export SRC="$PWD/source"
export TARGET="$PWD/Wisteria-Hibiki.blend"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export REVIEW_FRAMES="$PWD/review-frames"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 THREADS=5
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

TARGET="$PWD/direct-save.blend" blender -b -t 5 --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Clasp.blend" --python-exit-code 1 -P "$SRC/hibiki.py"
python3 "$SRC/compress.py" direct-save.blend "$TARGET" block-cache 132120576 far
mv Wisteria-Hibiki.json repack-check.json
```

A separate Blender save may use different encoded pointers or byte counts. The packaged compression record compares the direct and packed streams of this release, both of which decode identically. Never revise historical folders to make a new scene.

```sh
for phase in read early late petals profile bridges reference; do
  bash "$SRC/proofs.sh" "$phase"
done
for part in '0 0 6' '0 6 6' '1 0 8' '1 8 8' '2 0 6' '2 6 5' '3 0 6' '3 6 5'; do
  bash "$SRC/proofs.sh" replay $part
done
python3 "$SRC/encode.py" "$REVIEW_FRAMES"
python3 "$SRC/compare.py" "$PREVIOUS"
```

The proof scripts read only from the two masters and never save over either. The 50 animation proof PNGs are actual sampled renders of the linked review. The H.264 wrapper pads one neutral row at the bottom without cropping the image, then independently decodes and compares the 50 frames. `review.py` selects the requested scene **before** setting the frame: invoking a background render on a non-active scene can inherit the other scene’s current frame. For shared workstations, set `NATIVE_LOCK` to the common lock file, or run the source scripts serially.
