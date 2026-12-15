# Fushi | Editable wood surfaces and proof

Open **Wisteria-Fushi.blend** in Blender 4.3.2. The active **Fushi • Japanese wisteria** scene is the original 1–1092 plant. The **Hibiki | Cutting and three turns** scene has three native Scene strips pointing to that same scene. Both remain editable. This does not create two independently simulated later years.

The original spur and whip meshes still store their old branch cages and their separate native buds. The **Fushi · living sheath at the native spur** modifier separates only the wood faces, tapers the basal ring against its original supporting wood and pins that fitted rim during subdivision, subdivides the wood and then rejoins the untouched bud islands. The **Fushi · Cinnamon over living wood** shader keeps the prior base response and varies the tiny cork texture most at the heel. Remove or mute the modifier to inspect the cage, not to change the historical archive.

**82** at 966, **83** at 991 and 1068 examine the same woody site before the old fruit falls, without foliage, and among new spring growth. **34** and **43** follow the cutting and early cane; **72** samples mature side wood. **64**, **81** and **77** cover flowers, autumn leaf and the retained seed fit. **21** is the same phone-like composition; its native temporary profile never runs in an app.

## Repeat the work

Use the [complete published Nodo directory](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3af1ef161bfc4861d2c0b581a1e665914477d507/assets/tree-birds/tree/archive/2026-12-15/25-fruiting-continuity/Wisteria). The exact input SHA-256 is `41ad44ccc679e07ebb8103f3991e6566eac8794df982b0c8b61804b1c7fe5776`. Blender 4.3.2 build 32f5fdce0a0a and stock CPU Cycles/OpenImageDenoise produce the proofs. Use Bash, Python 3.11+ with NumPy, zstandard and Pillow, and FFmpeg/ffprobe with libx264. Phone mockups need Liberation Sans and the [published native Verge scene](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend). Set `PROFILE_FONTS` only if your fonts are installed elsewhere.

```sh
export PREVIOUS=/path/to/25-fruiting-continuity/Wisteria
export SRC="$PWD/source" TARGET="$PWD/Wisteria-Fushi.blend"
export FRAMES="$PWD/wood-frames"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 THREADS=4
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)

# The included seat-plan.json already records the measured selection.
# To derive it again from the same input, run the first two commands.
blender -b -t 4 --factory-startup --disable-autoexec "$PREVIOUS/Wisteria-Nodo.blend" \
  --python-exit-code 1 -P "$SRC/anchor-probe.py"
python3 "$SRC/seat-plan.py" anchor-probe.json "$SRC/seat-plan.json"
TARGET="$PWD/direct-save.blend" AUTHOR_RECORD="$PWD/fushi-author.json" \
 blender -b -t 4 --factory-startup --disable-autoexec "$PREVIOUS/Wisteria-Nodo.blend" \
  --python-exit-code 1 -P "$SRC/fushi.py"
python3 "$SRC/compress.py" direct-save.blend "$TARGET" block-cache 520093696 far
mv Wisteria-Fushi.json repack-check.json
python3 "$SRC/decoded-sanity.py" "$TARGET" repack-check.json

for check in tissues calendar macro early season profile compare;do
 bash "$SRC/proofs.sh" "$check"
done
for batch in '0 3' '3 1' '4 1' '5 1' '6 2' '8 1' '9 1';do
 bash "$SRC/proofs.sh" batch $batch
done
python3 "$SRC/encode.py" "$FRAMES" close
python3 "$SRC/compare.py" "$PREVIOUS"
```

The anatomy check compares each selected root area to its correctly named original woody support at the measured dates. Sign comes from the nearest support face, not a universal solid-inside test. Actor transforms and bud/fruit clocks are inherited. The surface reviewer can distinguish an old modeled remnant and a new stem without treating them as the same tissue. The H.264 film samples the existing native animation without interpolation; neither it nor the editable installs a profile into the app.
