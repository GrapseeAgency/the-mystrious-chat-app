# Reaction objects: Prism, Ember, Drift

The reaction not the background is the moving element. The reference renderer
is the Three.js convex break project. The original object and its fractured
pieces share geometry and physically based materials. The ConvexObjectBreaker
addon cuts the actual convex solids, while AnimationMixer samples the
choreography of those solids and RoomEnvironment lights their facets. No
Anime.js, character illustration, Unicode glyph, or pre-existing emoji asset.

Run Node 24 on Linux x64. Start a loopback server:
```sh
npm ci
python3 -m http.server 8775 --bind 127.0.0.1
```
In another terminal in this directory, run `node render.mjs` then
`python3 package-art.py ../../../apps/shared/message-effects` (requires
Pillow). The optional second argument to the Python program writes review
frames. Output is 72 transparent 160 px cells per object in row-major order,
12 columns by 6 rows at 60 fps, plus its rest pose. Atlas packaging checks
nonempty, uncropped frames, matching first/last poses and a changed mid-frame.
Only the PNGs and license notices enter the native bundle. The app presents a
static rest pose with reduced motion; no WebView or chat data enters Three.js.
