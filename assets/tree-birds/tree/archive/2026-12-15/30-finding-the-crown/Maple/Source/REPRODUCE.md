# Reopening and reproducing this chapter

The delivered Blender 4.3.2 file is the editable master. Open **Maple | Between the Lobes** to see the corrected shoots, or **Maple | One continuous life** for the original live seed-to-tree timeline. The matched photos use temporary cameras in the proof script; the original project cameras are unchanged.

The two JSON observation files preserve the native observations used to choose which source shoots needed the visible early elongation correction. From the exact **Through the Grain** editable whose SHA-256 is in the parent manifest, the authored stage can be regenerated without app code, linked textures or network access:

```sh
blender -b /path/to/Maple-Through-the-Grain.blend --disable-autoexec \
  --python-exit-code 4 -P Source/finding_crown.py -- \
  Source/native-first-cohort-observations.json \
  Source/native-next-cohort-observations.json ./new-native-working.blend
```

The delivery master uses a verified lossless Blender compression block layout. Recompression takes the native working file and preserves its full decompressed bytes. An independently saved Blender file need not have the packaged file's hash.

`native_growth.py` reads back the motion from both real masters, including the same branch seats, sampled origin and later calendar and unchanged strip mapping. `identity.py` audits original meshes and the selected cameras and keys separately. Both accept the exact predecessor path and an output destination. The proof images are native sample renders; the two movies assemble the retained and new native images without generating intermediate pictures.
