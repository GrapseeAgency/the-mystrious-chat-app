# R11 Maple far-only test: one front-plane leaf card

**Decision:** the card is an optional candidate for further isolated far-view
validation, not a general leaf replacement. Keep the verified mesh for close,
grazing, backlit/reverse, unverified or changing views. Do not adopt this as
an app rendering format.

Input is the [exact published R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend) at `5593abf167cb595431aa0c5a9ca3071004fd7b8c`,
archive SHA-256
`9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1`.
At native frame 2897, actual five-lobed slot 01 (legacy object label
`Leaf · seven lobes · 01`) has 7,006 tris in one shared evaluated prototype
used at 1,727 occurrences. Isolated input geometry, material partition, attributes
and native color action definitions matched the earlier independent LOD proof.
No original scene, slot, season behavior, bank, or app was changed.

## Actual native reference and conservative card

Blender 4.3.2 rendered 13 separate native Cycles RGBA references under one
fixed neutral sparse lighting rig in a detached scratch scene, held at native
summer. The candidate was one oriented, single-sided plane textured only by
the genuine face-on native reference. It foreshortens instead of rotating to
face camera. Compare CPU-reprojected card to each separately rendered native
view at nominal 2/4/8 actual-pixel chord, all 16 subpixel phases, in premultiplied
linear color and over two current Profile Canvas colors. These are numerical
alpha and color differences, not real Profile draws; the enlarged board is a
diagnostic only. The fixed rig does not establish wind, self/scene shadows,
scene-depth occlusion, representative phone sun, or other palette/season parity.

| Footprint | Worst alpha IoU through tested 30° four-azimuth set | Worst absolute alpha error | Worst sRGB channel delta (of 255) |
| --- | ---: | ---: | ---: |
| 2 px | 0.9226 | 0.03944 | 3.64 |
| 4 px | 0.9387 | 0.07209 | 8.37 |
| 8 px | 0.9288 | 0.14989 | 17.54 |

All nine tested directions at tilt 0°/15°/30° passed at all sizes under
diagnostic gates (weighted alpha IoU at least 0.90, absolute per-pixel alpha error
no more than 0.18, total alpha coverage deviation no more than 8%, worst sRGB
channel delta no more than 30). At one 50° azimuth, 2/4 px passed, but 8 px
failed per-pixel alpha (0.21928). At 65° and 80°, all sizes failed; 8-px IoU
was 0.81336 and 0.71433 respectively. In the 115° back view the card did not
draw, while native did, so alpha IoU was 0. At 8 px that back view missed 96.04
sRGB codes in the worst native pixel. Do not extrapolate a full cone from one
50° direction.

## Authored-camera reality check: do not proceed with the card

One exact read-only stock Blender census on adult summer frame 2897 matched
the existing native reference camera, perspective F · From the first fork,
in the actual Maple portrait view layer. The original inventory and portrait
layers had the same 1,727 instance identities and world matrices. Native
camera projection was independently compared to Blender's camera
utility within 7.69×10⁻⁸ NDC. No render was submitted for this census.

Preserving the reference's 480:361 aspect at the **assumed 168 physical-pixel**
height gives a hypothetical 223.38px width. All 1,727 actual slot01 meshes
were fully in the geometric frustum: none partly clipped or outside. All
were ≤6px actual projected mesh diameter (median 1.20828px, maximum 3.88982px),
but front-facing angle had a median of 81.50°. **Eight** (0.463%) pass
the provisional ≤20° and ≤6px conditions, and all eight were smaller than
the prior test domain (actual diameters 0.44935–1.36673px; unforeshortened
equivalents 0.44054–1.33834px). Therefore **zero** were in the previously
measured footprint domain while meeting the geometric gate. Use the real
mesh, not this card. This is not an actual Profile camera nor a covered-
pixel/leaf visibility result. No occlusion, alpha, renderer culling,
physical device density, or frame cost was measured for the census.

## Reproduce with stock Blender and scratch Python

Take `Source/leaf_lod_native_v2.py` from the frozen
[slot-01 LOD proof](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/41a4a61780d3246fabe5385c5caf10be57ee21dc/assets/tree-birds/tree/reconstruction/r11/maple/LOD).
Follow that checkpoint’s first command to produce its exact `pilot-v2`
sample alongside that source. Copy this branch’s Source files into another
empty scratch directory. Let LOD_HELPER be the first scratch directory
holding both the published helper and `pilot-v2`. Let R11 be the original
immutable published archive named above. Then execute from the second directory:

```sh
blender -b --factory-startup --disable-autoexec -t 4 "$R11" --python-exit-code 17 \
  --python extract_exact_leaf.py -- "$LOD_HELPER"
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 17 \
  --python render_exact_views.py
python measure_card.py
blender -b --factory-startup --disable-autoexec -t 4 "$R11" --python-exit-code 17 \
  --python collect_authored_camera.py -- "$LOD_HELPER"
python reduce_camera_census.py
```

Measurement Python uses NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0. The
comparison board in this package is an enlarged A/B diagnosis, not an
application image. The per-phase native-vs-card receipt is provided losslessly
gzip-compressed. The compact census summary records digests of the exact
full numerical capture and per-instance analysis rather than duplicating the
multi-megabyte JSON rows. Do not use this package as a portable asset, effect,
renderer, coverage guarantee, or camera contract.
