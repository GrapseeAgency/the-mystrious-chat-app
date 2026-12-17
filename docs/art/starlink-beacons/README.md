# Aster Relay · shared Starlink artwork

Original material and native interaction for cross-author Story links. The amber lens is the current Story; the blue lenses represent only the **approved, still-live links returned to this viewer**. Select a blue lens to use the existing signed Open flow for that exact Story. Pending offers and candidates never become visible stars, and connected lines do not change either Story's audience. The plain row list remains usable, including on a narrow screen and with assistive input.

## Editable original

`source/aster-relay.blend` contains the original orthographic set, five modeled optical parts, ten retained materials for the two editions, and three physical area lights. The two clear-alpha plates were rendered with **Blender 4.3.2 Cycles CPU**, 192 samples, at 192 × 192 × 16 bit. The apparent engraving is a shallow noise bump of the authored material, not a photo, borrowed texture, or generated illustration. FFmpeg 7.1.6 decodes the linearized input from the 16-bit render; NumPy and Pillow layer a tapered premultiplied glow and resample it to 128 × 128 straight RGBA. No external imagery, fonts, logos, Rive/Lottie file, licensed soundtrack, or stock input is part of either plate. These are navigational glass beacons, not photos of celestial objects.

To recreate in a writable isolated copy, use the saved editable scene or reconstruct the paired color renders from the two source scripts:
```
blender -b -t 3 -P make_beacons.py
python3 finish_beacons.py
```
A fresh same-environment rerender differed by at most 1 of 255 in two amber pixels and four blue pixels, not a byte-for-byte renderer promise. The exact checked-in Android and iOS PNGs are byte-identical per color. The editable file is not packaged into either mobile app.

Both apps draw the signed graph at runtime using a local stable layout. Opacity and curves are native; artwork is a resource, not a static image of the chart. Buttons open actual eligible Stories through the pre-existing pair, account and expiry checks. No automatic motion or sound is introduced. This is editable authoring/source evidence, not a running app or proof of deployed cross-author Story capability.
