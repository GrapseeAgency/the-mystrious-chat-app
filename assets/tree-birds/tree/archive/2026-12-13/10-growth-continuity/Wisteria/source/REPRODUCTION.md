# Ibuki: native Blender checks and renders

Ibuki is an in-place **data edit** of the Shizuku scene loaded in memory, written
to a different file. Use the ready .blend for normal editing or playback. No
background scripts are needed. Only the optional reproducibility path below
needs the source .blend from the previous checkpoint.

Run from the Ibuki folder with Blender **4.3.2** on PATH. The toolchain for the
proof movie also uses Bash, FFmpeg (libx264 and ffprobe), Python 3, Pillow and
NumPy. For a fresh replay of the edit:

```sh
export PREVIOUS=/path/to/09-seasonal-detail/Wisteria
export TARGET="$PWD/Ibuki-replay.blend"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
blender -t 2 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Shizuku.blend" --python-exit-code 1 -P source/ibuki.py
```

The script checks the SHA-256 of its input and refuses to save over the parent.
Blender metadata, compression and rendering can vary by machine. Validation
checks numeric contacts, visibility, camera framing and inherited growth, not
binary equality across separate saves.

For readback or fresh proofs run in a copy: these commands replace the named
reports and renders. Unset TARGET to read the shipped master. In order:

```sh
unset TARGET
bash source/proofs.sh audit
bash source/proofs.sh stills
bash source/proofs.sh adult
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
bash source/proofs.sh profile
export FRAMES="$PWD/new-frames"  # use an empty directory
bash source/proofs.sh film
```

- The contact pass removes unrelated objects transiently, then samples all 398
  integer poses of the cutting and its heading cuts. Attachment at release is
  included; falling leaves are no longer meant to be attached. For comparison,
  the adult audit reuses Shizuku's 12-pose pedicel test. No test assumes a whole
  branch is collision-free from just one ring.
- Camera 25 follows the plant to stay legible on a narrow screen. Use 20 to
  judge height at a **fixed** scale. Camera 21 is for the reference profile only.
- The film is a native Cycles time-lapse with denoising. Each row of pacing.txt
  records camera, first frame, last frame, step, samples per pixel. The native
  sequence is sampled more densely across the first autumn. PNG hashes, the
  timebase and a full H.264 decode check are recorded in movie-check.json.
- The still and movie scripts unload only inactive geometry from transient
  render copies. The master retains its archive. The optional context pass
  adds the previously approved grass verge and profile in memory. No UI, app
  code, deployed behaviour or device-performance claim is part of this asset.
