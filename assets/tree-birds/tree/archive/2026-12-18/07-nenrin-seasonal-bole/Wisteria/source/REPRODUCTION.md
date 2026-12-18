# Reproducing the native Nenrin layer

Start from the exact **Utsuroi** master at main `f2f81faea8b959cba54d63a1c2e81107a5a75a88`, tag `tree-wisteria-06-utsuroi-attached-leaf-wind`, SHA-256 `58b615e05782fac2f8d203bd7f8de9fd8afab84ee19897d564a2bdd4f4988566`.

Stock Blender 4.3.2 can regenerate the input survey by running `source/braided-bole-survey.py` on that exact parent from a private directory containing an empty `tmp/`. The survey identifies the original station rings, actual owner-marked collar surfaces, stable pieces of the adult braid, and nearby root and shoot geometry at 16 native dates. The older root groups and sampled separate contacts are kept at zero. Independent replay samples 33 native poses with unchanged stored optics and 22 inherited age/season states; the later growth pauses over eight sampled winter frames. It is not a claim of collision-free dynamics for unobserved dates or off-band geometry.

```sh
NENRIN_SURVEY=/private/tmp/braided-bole-survey.json \
NENRIN_AUTHOR=/private/nenrin-author.json \
NENRIN_SAVE=/private/Wisteria-Nenrin-direct.blend \
blender -b /path/to/Wisteria-Utsuroi.blend --python-exit-code 17 --python source/author-nenrin.py
```

The final master needs no external file, script or plug-in. The new stock shared Geometry Nodes layer reads the vector on each original surface, expands it around the existing source axis without height changes, and holds the same positions through its original winter. The original bark character is carried on the geometry, not recreated in compositing. For portable packing use Python zstandard 0.25.0 / libzstd 1.5.7 with the recorded one-frame parameters. The portable file reopens in stock Blender 4.3.2 and decodes byte-for-byte to the direct native save.

[Comparative stem anatomy and uneven secondary growth in Wisteria](https://doi.org/10.1093/botlinnean/boab091) and the [primary Japanese-wisteria cambial anatomy study](https://www.nature.com/articles/s41467-026-68669-w) support the broad growth direction. The magnitude and source-calendar dates in this edit are authored, not inferred as observed growth rates or genetic changes.
