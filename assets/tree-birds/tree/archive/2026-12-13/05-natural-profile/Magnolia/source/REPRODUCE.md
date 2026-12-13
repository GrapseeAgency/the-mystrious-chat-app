# Reproduction

From a copy of the release directory, use the official Blender 4.3.2 build with Cycles and OpenImageDenoise. The input file is pinned by SHA-256 in sculpt.py. The first two commands are only for rebuilding the model; the delivered .blend is ready to use without them.

~~~sh
blender -b --disable-autoexec /path/to/Magnolia-Portrait.blend --python-exit-code 1 -P source/sculpt.py -- rebuilt
blender -b --disable-autoexec rebuilt/study.blend --python-exit-code 1 -P source/train.py -- rebuilt
~~~

To reproduce the proofs from the delivered file, use a fresh frames/ directory. The script skips existing frame files. The timing map it writes is also included as source/times.json. The still script uses denoising for the studio and tiled, transparent output without denoising for the two 752 × 1482 tree plates.

~~~sh
blender -b --disable-autoexec Magnolia-Saucer.blend --python-exit-code 1 -P source/render.py -- renders 10 01:Anuxeve:485:390:844:485-Saucer 01:Cup:492:640:540:492-Cup 01:Obovate:596:640:540:596-Leaf 01:Collar:764:526:560:764-Fork 01:Cambium:764:526:560:764-Cambium 01:Anuxeve:596:390:844:596-Foliage 01:Anuxeve:704:390:844:704-Release 01:Anuxeve:764:390:844:764-Rest
blender -b --disable-autoexec Magnolia-Saucer.blend --python-exit-code 1 -P source/render.py -- renders 8 04:Mirror:485:752:1482:485-Trained
blender -b --disable-autoexec Magnolia-Saucer.blend --python-exit-code 1 -P source/render.py -- renders 8 04:Mirror:596:752:1482:596-Trained
blender -b --disable-autoexec Magnolia-Saucer.blend --python-exit-code 1 -P source/motion.py -- frames
ffmpeg -framerate 20 -i frames/frame-%04d.png -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Saucer.mp4
blender -b --disable-autoexec Magnolia-Saucer.blend --python-exit-code 1 -P source/verify.py
~~~

The presentation scripts need Node.js and the sharp package. Use Inter, DM Mono and Cormorant Garamond for matching type. The included renders/Verge-Front.png is the 752 × 1482 output of the separate grass study. The scripts use it without stretching it. The profile script measures raw tree alpha before adding the mock controls.

~~~sh
node source/profile.cjs
node source/plates.cjs
~~~
