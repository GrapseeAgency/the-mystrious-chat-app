# Reproduce the specimen

The editable .blend is self-contained. Rebuilding is optional. In this folder run:

```sh
mkdir -p out scratch
node harvest.mjs
blender -b -t 2 --disable-autoexec --python-exit-code 1 --python grow.py
blender -b -t 2 --disable-autoexec out/Magnolia.blend --python-exit-code 1 --python verify.py
blender -b -t 2 --disable-autoexec out/Magnolia.blend --python-exit-code 1 --python render.py -- out/renders 1024 12 492 596 704 764 1:Sapling 31 71 111 151 191 471 551 --oidn
blender -b -t 2 --disable-autoexec out/Magnolia.blend --python-exit-code 1 --python render.py -- out/renders 840 22 492:Cup 764:Trunk --oidn
```

Use Blender 4.3.2 and Node.js 24.24.0. The Blender Python scripts use its bundled NumPy. Omit --oidn on builds without OpenImageDenoise. The local out/ folder is disposable: rebuilding writes new results there. Save user edits elsewhere first. Source meshes and IDs come from input/Spring.blend, input/magnolia.mjs and its original floral-width module. The source files do not require a network connection. File hashes may vary with Blender's save environment; compare the reopened geometry measurements, not only the .blend hash.
