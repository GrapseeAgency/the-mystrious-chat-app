# Cinder Seal

The later direct-touch pass removes the Cinder plate from the primary explosive emoji and letter views. This directory preserves the original source and its earlier attachment history. It must not be read as current native effect playback or phone proof.


Original Anuxeve motion art: a brief copper-and-ash impact ring followed by a quieter ember afterglow. The readable emoji or text, input validation, touch targets, sound, and foreground response are live parts of the existing Android and iOS clients. Neither plate contains any real message, username, emoji, or captured device screen.

## Provenance and packaging

Blender 4.3.2 authored and rendered all 50 transparent 288 × 192 frames at 24 fps, using editable ribbon meshes, point geometry, optical alpha materials and keyed poses. The saved blend has the camera, both light sources, named materials, geometry, and separate impact (1–20) and afterglow (21–50) bands. It is not a screenshot or stock asset. Blender's CPU render ran with one thread.

FFmpeg 7.1.6 encoded the VP9+alpha WebM masters from Blender RGBA frames. Both native encodings are derived from those masters using FFmpeg's alpha-aware libvpx decoder. WebM is a pipeline master, not a claim that AVFoundation or Android can display native VP9 alpha uniformly. No Adobe After Effects, Cinema 4D, Rive or Lottie tool was used for this art. No new third-party mobile dependency.

- Android packages animated WebP from the UI module's assets. Android 28+ uses ImageDecoder and AnimatedImageDrawable, older platforms use the still. Its controls, tap orbit, drag, progress and audio do not depend on the WebP decoder.
- iOS packages APNG via the native application resources and uses ImageIO for the frame deck. An unavailable or incompatible plate falls back to the still. The still is a real Blender frame shared by both apps.
- PNG/APNG/WebP and WebM files preserve transparency. The WebM frame counts are 20 impact, 30 afterglow; both native encodings also decode to 20 and 30 distinct frames respectively. The first impact frame is intentionally clear.
- Gentle and reduced motion, higher contrast, or leaving the foreground suppress the added animated plates. The native content and controls remain. Plates have no hit target or accessibility narration. The renderer does not bind to any microphone or recording path.

## Live attachment points

- The faceted explosive emoji family uses the impact as optional background art. The actual message emoji, hold-and-release charge, particle shapes and accessible still print are native. Android uses the actual touch position when available; iOS uses its native button center.
- Opening Explosive Letters launches the impact behind the true flying glyphs. The current tray and moving grip are independent native artwork; the tray's caret is attached to the live drop position, not a recorded pointer or baked letter.
- The initial Cinder study also used an afterglow/reflection for Magic Gesture and SoundWord. Their current visible treatments are distinct: a local gesture-driven glass iris and a waveform derived from the bundled audio samples, driven by the actual player. The afterglow masters and editable Blender bands are retained as project source; they are not a claim of current Magic or SoundWord playback.

## Reproduce

From this directory:

    blender -b --factory-startup -t 1 -noaudio --python-exit-code 3 --python create-cinder-seal.py -- /path/to/scratch
    blender -b /path/to/scratch/Cinder-Seal.blend -t 1 -noaudio -o /path/to/frames/cinder- -F PNG -s 1 -e 50 -a
    bash encode-cinder.sh /path/to/frames /path/to/export

These are native art assets, not physical-device evidence. No app builds, tests or releases accompanied this round.
