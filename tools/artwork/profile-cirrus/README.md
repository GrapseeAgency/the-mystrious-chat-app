# Local-time profile light

Wind Feather is the original transparent optical-depth cirrus plate used by both native profile covers. It replaces two wide banks with separated, wind-sheared ice-cloud feathers: denser tapered heads, torn lower fallstreaks, quieter upper wisps, and gaps of clear sky. Six differently placed cloud banks are authored as a three-dimensional density field; an orthographic ray samples 21 possible depths. A transmittance curve and transparent perimeter leave the color and drift to the app. It is an illustration, not a forecast, geographic sky map or astronomical model.

Reproduce with Blender 4.3.2:

    blender -b --factory-startup -t 1 -P tools/artwork/profile-cirrus/render_wind_feather.py -- /tmp/profile-cirrus.png

The Android drawable and iOS image-set PNG are byte-identical 768 × 192, 8-bit grayscale+alpha, 19,521 bytes:

    ec3e76d5348166947476efc88434fa2e3ae7c2b9a0d719ebcf192373ab434a12

The retained original source, render.py, reproduces the older 24,112-byte two-bank plate (SHA-256 e5e97a62eeaa57067dcd8d2e39da7ebed2bc9d0e95ff93e821c094f79d7d0ca9). Wind Feather uses no stock texture, brand/media asset, downloaded weather or user input. No Blender, Python, location permission, motion decoder or new runtime dependency ships in the app.

Under the existing native compositor, the plate maintains its 4:1 projection and original data interface. Dawn/day/dusk/night receive the existing palette and opacity. At a matched 390 × 176 rest projection, average 8-bit cloud alpha drops from 14.01 to 4.24 by day and from 7.93 to 2.39 by night, leaving the light and stars readable while the tapered crests retain visible contrast. The comparison is an offline artwork readback with native positioning and tint, not a phone capture.

The renderer still supplies the opening and idle drift, pauses animations offscreen, respects reduced motion, and omits extra optics at raised contrast. Uploaded cover photos take the existing protected path and bypass the live scene. No renderer, profile eligibility, cover audience, motion control or time behavior changes here. The viewing device's live clock still selects Morning from 05:00, Daylight from 10:00, Dusk from 17:00 and Night from 21:00; 20:00 is dusk. This artwork does not interpolate palettes, animate separate physical weather layers, or change the moon path.
