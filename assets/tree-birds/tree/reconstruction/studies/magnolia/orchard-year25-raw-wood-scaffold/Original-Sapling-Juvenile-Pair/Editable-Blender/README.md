# Magnolia Orchard: editable sapling and juvenile archive poses

This Blender 4.3.2 file opens to **Year 02 | Sapling archive**. Use Blender's scene selector to choose **Year 09 | Juvenile archive**. The two scenes contain separately editable wood meshes with the original vertex coordinates and polygon order:

| Scene | Wood meshes | Vertices | Polygons |
| --- | ---: | ---: | ---: |
| Year 02 | 12 | 1,380 | 1,218 |
| Year 09 | 124 | 10,596 | 9,634 |

The [original portable cage pair](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/726ae822072226e189164dca04c6dabc1ddd9817/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Original-Sapling-Juvenile-Pair/) supplied all geometry. Each mesh keeps its source object ID, wood owner index and parent relationship. One labeled technical Empty per scene holds the shared transform without changing any mesh's local coordinates. The complete original matrix is retained in the specimen root's metadata and its stored parent inverse. Both scenes matched the original float32 coordinates, polygon winding, ownership and complete world-basis bits at authoring and at the single cold reopen of **this new file**. No original Blender master was opened. The neutral file-browser and render paths, including their whole serialized byte fields, passed the static audit.

These are raw archived comparison poses, not evaluated seasonal frames. No animation, foliage, grade, soil contact, rendering, or app integration is included. To reproduce using the exact portable source folder:

```sh
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 17 \
  --python build_orchard_archive_scenes.py -- build PORTABLE_PAIR_DIR NEW_CANDIDATE.blend
python audit_orchard_blend_paths.py NEW_CANDIDATE.blend
```

The static scanner requires the `zstd` CLI. It audits the candidate as data and does not launch Blender.
