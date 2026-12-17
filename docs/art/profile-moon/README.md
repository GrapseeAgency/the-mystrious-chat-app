# Profile moon · lunar relief
A native mobile art plate built from official Lunar Reconnaissance Orbiter near-side color and laser-altimeter topography. The crescent is real geometry and directional lighting, not the app's prior painted path or a pasted full moon.

**Runtime asset.** The Android resource is `apps/android/ui/src/main/res/drawable-nodpi/profile_moon_lunar.png`: a straight-alpha, 256 × 256 PNG; no sky, stars, or halo. Retain the existing moon center, foreground/cloud order, and scene opacity. The image is centered in a square 31 times the existing sky scale. The immersive panorama’s horizontal overscan is canceled around the moon alone to retain its shape. The physical half-angle is fixed to the app's left-lit crescent design; this is not a real-time lunar calendar, and the existing overnight arc is an illustration, not an astronomical ephemeris. The shadow side is artistically feathered to transparent for the actual app sky; it is not intended as a photometric whole-disk measurement.

**Tools.** Blender 4.3.2 Cycles CPU. The physical-radius mesh samples the measured relief bilinearly at 512 × 256, with meters represented by their normalized radius relative to 1737.4 km. North-up orthographic camera at the equator and central meridian; one 0.53° Sun at a 114° phase angle, tilted 15° toward the upper limb. Organic detail is from the NASA terrain and reflectance texture, not generated craters. Blender diffuse reflectance is an approximation; the surface is not a full lunar photometric model. Python 3, NumPy 2.3.5 and Pillow 13.0.0 perform tone mapping, premultiplied downsampling, a transparent shadow-side treatment and PNG encoding. The 16-bit Blender intermediates are Standard-view sRGB; finish reads them then linearizes RGB for grading and downsampling.

**Credit.** NASA Scientific Visualization Studio, CGI Moon Kit, Ernie Wright (visualization); Lunar Reconnaissance Orbiter Camera (LROC) and Lunar Orbiter Laser Altimeter (LOLA) teams, NASA/GSFC. NASA is not affiliated with or endorsing this app. Texture and DEM sourced from the official [CGI Moon Kit](https://science.nasa.gov/svs/cgi-moon-kit/); attribution and scope follow the official [NASA Images and Media Usage Guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/). No NASA logo or identifier is included in the artwork. Carry the credit in the app/repository credits when using the plate.

**Reproduce in an isolated copy.** Have Python with NumPy and Pillow and Blender 4.3.2 available. Run these from a scratch copy of this directory. Place the two files listed in `provenance.json` in `source/` after verifying their SHA-256. The recipe writes generated files beneath the scratch copy only. The reference PNG is in the repo at the Android resource path above; compare its SHA-256 to the generated output.
```
mkdir -p evidence
python3 -c 'from PIL import Image; import numpy as np; np.save("source/elevation-km.npy", np.array(Image.open("source/ldem_4.tif")))'
blender -b -P source/make_moon.py
python3 source/finish_moon.py
```
The render script creates an editable, texture-packed Blender scene. Maya, C4D, AE, Rive, Lottie, and ImageGen were not used. Independent render replay matched decompressed 16-bit IDAT and the final PNG byte-for-byte; the Blender intermediate container carries metadata that changes between runs. The editable master and the comparison board are private evidence, not app package members. No phone, APK, or running app was tested. The comparison board is a synthetic color backdrop test at 25/34/136 px, not a screenshot.

The corresponding reproducible Blender and finishing scripts are archived alongside the render provenance in this directory. Raw NASA assets are not bundled in the Android app.
