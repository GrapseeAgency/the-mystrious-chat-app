# Wisteria | High standard

**To play or edit:** open the separately supplied `Wisteria-High-Standard.blend` in Blender 4.3.2. Neither the earlier scene nor any Python setup is needed to use it. See GUIDE.md for the timeline, controls and camera choices.

**To reproduce the portrait study:** extract this companion archive next to that .blend in a fresh working directory. Run these commands there in Bash with the official Blender 4.3.2 and FFmpeg (x264) on your PATH. They write the reports, proof PNGs, rendered animation frames and video in this directory.

    bash audit
    bash phone
    bash motion motion-frames 1 804 3
    bash encode

The three stills are Cycles renders at frame 438 (16 samples and denoising). The PDF overlays header, action and side reserves on copies of those stills. Its compile step is optional: use Python with ReportLab to run sheet.py, adjusting the local Playfair Display and Open Sans font paths if needed. The PDF is included as rendered.

The MP4 is an accelerated motion study, not a full-quality still render. The editable film has 804 frames at 30 fps. This preview renders 268 poses (frames 1, 4, …, 802), played at 18 fps for about 14.9 seconds. Each image comes from a Cycles render of the actual animated geometry in Blender with a fixed viewpoint and square pixels. For speed the preview temporarily uses four samples and simplified diffuse wrap lighting with no cast shadows. It does not interpolate stills or alter the saved scene.

**To rebuild the new .blend itself:** in a separate empty working copy of this folder use `bash go /path/to/Wisteria-Floribunda.blend`. This step requires the unmodified prior Floribunda master, not the new High Standard file. It verifies the prior SHA-256 before editing in memory and writes Wisteria-High-Standard.blend, replacing any file of that name in the working directory. Original V10 organ identities are retained, alongside the original hidden geometry in collection 90. Use the supplied High Standard .blend to inspect and change the animation directly.

## Notes on the fit check

The mean height of a real plant is not a calibration target. The staged model grows from 0.395 m above the sweep to 5.59 m at first full flower. Six joint groups train the existing arms on a new spiral extension, with gravity compensation on pendant organs. Development, wind and shedding are authored, not time-accurate forecasts or a physics simulation.

verified.json records evaluated above-grade geometry for 39 timeline samples across three equivalent portrait cameras. Insets are fractions of each frame in left/top/right/bottom order. It checks sampled bounds, hierarchy, retained identities and fixed camera scale, not all continuous contacts between organs. The portrait bands are design assumptions for a full-profile composition, not the current in-app card. No Android/iOS device run, app integration or GPU performance validation is implied.

Input SHA-256: cab75bab6ad6625c5ef256fd608e8fe8cc569609d8557b6ba1c8d3718d4f74d1  
Delivered .blend SHA-256: 972ae06ad7cc8d996b1c4dde89ba35ca8f7578f98ed3f0430ec5a6bfcc207085

To check the preview after encoding, run `python3 clip_check.py` with Pillow and NumPy installed. It validates the frame list, probes and decodes the MP4, and estimates pixel margins against the plain studio background of every input PNG. These are approximate raster checks; use verified.json for camera-space geometry bounds.
