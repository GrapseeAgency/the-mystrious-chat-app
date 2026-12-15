# Cinder Seal

Original Anuxeve motion art: a brief copper-and-ash impact ring followed by a quieter ember afterglow. The readable emoji or text, input validation, touch targets, sound, and foreground response are live parts of the existing Android and iOS clients. Neither plate contains any real message, username, emoji, or captured device screen.

## Provenance and packaging

Blender 4.3.2 authored and rendered all 50 transparent 288 × 192 frames at 24 fps, using editable ribbon meshes, point geometry, optical alpha materials and keyed poses. The saved blend has the camera, both light sources, named materials, geometry, and separate impact (1–20) and afterglow (21–50) bands. It is not a screenshot or stock asset. Blender's CPU render ran with one thread.

FFmpeg 7.1.6 encoded the VP9+alpha WebM masters from Blender RGBA frames. Both native encodings are derived from those masters using FFmpeg's alpha-aware libvpx decoder. WebM is a pipeline master, not a claim that AVFoundation or Android can display native VP9 alpha uniformly. No Adobe After Effects, Cinema 4D, Rive or Lottie tool was used for this art. No new third-party mobile dependency.

- Android packages animated WebP from the UI module's assets. Android 28+ uses ImageDecoder and AnimatedImageDrawable, older platforms use the still. Its controls, tap orbit, drag, progress and audio do not depend on the WebP decoder.
- iOS packages APNG via the native application resources and uses ImageIO for the frame deck. An unavailable or incompatible plate falls back to the still. The still is a real Blender frame shared by both apps.
- PNG/APNG/WebP and WebM files preserve transparency. The WebM frame counts are 20 impact, 30 afterglow; both native encodings also decode to 20 and 30 distinct frames respectively. The first impact frame is intentionally clear.
- Gentle and reduced motion, higher contrast, or leaving the foreground suppress the added animated plates. The native content and controls remain. Plates have no hit target or accessibility narration. The renderer does not bind to any microphone or recording path.

## Live attachment points

- An explicit tap on the sender's or recipient's explosive emoji starts the impact. Native foreground streaks use the current activation, independent of the plate; Android also places the impact around the real touch position when available. Existing sending and confirmed message payloads are unchanged.
- Opening Explosive Letters launches the plate behind the actual flying glyphs. The tray warms when a live dragged glyph is over its drop target. The moving glyph reflects its own travel, and accepting a letter remains a real native gesture and an accessible tap.
- Magic Gesture reflects the live cover aperture progress. The plate cannot reveal anything by itself: swipe, shake, explicitly armed local microphone and the accessible tap still use the prior reveal rules.
- SoundWord afterglow appears only when the player reports a current cue; reflective accent rotation follows the actual word index. Audio files and playback logic are unchanged.

## Reproduce

From this directory:

    blender -b --factory-startup -t 1 -noaudio --python-exit-code 3 --python create-cinder-seal.py -- /path/to/scratch
    blender -b /path/to/scratch/Cinder-Seal.blend -t 1 -noaudio -o /path/to/frames/cinder- -F PNG -s 1 -e 50 -a
    bash encode-cinder.sh /path/to/frames /path/to/export

These are native art assets, not physical-device evidence. No app builds, tests or releases accompanied this round.
