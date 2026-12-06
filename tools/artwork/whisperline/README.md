# Whisperline: Nacre Etching

Original Anuxeve artwork, authored in Three.js r185. An engraved thread bends through nine nacre layers and three registration cuts. One narrow moving highlight writes the layers in, then exits, leaving exactly the final etched plate. No imported gallery art, fonts or icons. Three.js is an MIT-licensed authoring dependency only; the apps consume the exported bitmaps without HTML, WebGL or scripting.

- Atlas: `apps/shared/message-effects/whisperline-nacre.webp`, 1440×144, 8×4 row-major, 32 cells of 180×36. Straight-alpha, lossless WebP. Intended to play once over 1.24 s.
- Still: `apps/shared/message-effects/whisperline-nacre-still.webp`, 180×36, identical to the final atlas cell. Use for Reduce Motion and settled state.

From this folder, install the pinned authoring packages using `npm ci` and have Python 3 with Pillow and WebP enabled. Use `npx playwright-core install chromium` or set `WHISPERLINE_CHROMIUM` to a compatible Chromium executable. Run `node render.mjs`. The local loopback renderer exports both images; Chromium never ships with the app. See the shared Third-Party license in `apps/shared/message-effects/Three-MIT-License.txt`.
