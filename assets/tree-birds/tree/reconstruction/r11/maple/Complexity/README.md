# Maple R11: actual evaluated mesh inventory, not a Profile deliverable

Input: published editable Maple R11 at 5593abf167cb595431aa0c5a9ca3071004fd7b8c,
104,056,687 bytes, SHA-256
9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1.
The stock Blender 4.3.2 no-save pass evaluated the actual "Maple | Between the Lobes"
native viewport at the inherited R9's three named dates. The untouched input was
rehash-verified afterward. The successful corrected pass took 74.56 s and had
5,467,552 KiB process peak RSS on the shared cloud host. Neither is phone evidence.

| Existing native date | Direct wood/lateral meshes | Wood triangles | Instanced mesh occurrences | Expanded instance triangles | Unique instance geometry |
| --- | ---: | ---: | ---: | ---: | ---: |
| Juvenile 760 | 746 | 258,568 | 1,349 | 4,637,634 | 40 buffers / 233,036 triangles |
| Adult summer 2897 | 3,353 | 1,102,028 | 57,375 | 255,334,402 | 52 buffers / 280,808 triangles |
| Adult winter 3004 | 3,353 | 1,102,028 | 46,295 | 143,206,738 | 40 buffers / 158,924 triangles |

Figures are mesh occurrences and triangles by topology, not final camera draws,
screen-visible pixels, device times or GPU memory. Off-camera, occluded and
material-transparent geometry may be included. Unique evaluated Blender Mesh IDs
indicate possible prototype reuse, not guaranteed export deduplication. Native
top-level collection labels and explicit leaf ledger segregate wood, leaf banks,
samaras/flowers, birds, scars, buds and other scene geometry. A prior scratch trial
used the wrong evaluated-object visibility API and is not the receipt; v2 queries
the original active View Layer object base and checks evaluated hide flags.

## Mobile implications

- Summer leaf banks contribute 49,015 instances and 244,816,050 expanded triangles
  (95.9% of the instanced triangle count). Two specific native actors, Acer cohort
  stations 4 and 3, alone generate 200,001,600 expanded triangles. An adult summer
  seven-lobed leaf prototype has 7,006 triangles and individual variants repeat
  more than 1,700 times. Winter's largest recurring prototypes are Windrow litter,
  not evidence that live canopy remains; the next level-of-detail pass should
  budget fallen organs independently.
- Summer whole scene has 258,009,313 expanded triangles, including habitat and
  other direct geometry. A deliberately naive float32 position + uint32 triangle
  index flattening model for this measured mesh inventory is 4,906,764,000 bytes
  before normals, textures, metadata or compression; this calculation is not a
  GLB byte count or lower bound for optimized indexed buffers. Preserve instancing
  to avoid duplication, but instancing alone still submits the prototype triangles
  per occurrence at a given detail level.
- Do not export unchanged to claim fidelity. The actual Cortex has 157 nodes,
  no base image texture, six output-connected geometry attributes and a keyed
  "Calendar of the shoot"; it uses bark_birth and bark_light. The tested
  Blender 4.3.2 stock glTF exporter source admits ordinary custom mesh attributes
  only with an underscore prefix even with the export option enabled. A rename
  would not implement the shader. The leaf lamina separately depends on a Mix
  Shader, six traced authored attributes and animated autumn/winter/young-leaf
  values. At active dates, original wood owners also use 3,353 lattices, 3,402
  Geometry Nodes modifiers and 3,353 authored shape-key actions. Exporting supported
  transforms or morph curves would not be full parity with those stacks.
- First useful derivative to assess in isolation: preserve bank/branch attachment
  identity; replace only one high-cost leaf-bank prototype pair with five-/seven-
  lobe silhouette-preserving low-detail geometry, independently cap litter
  contribution; bake/reproduce a specific incoming leaf and bark appearance and
  compare at the real 168 dp/pt native panel framing. Only a real renderer
  integration can set and test the screen error, asset size and timing gates.
  Existing Profile is Canvas, not a released mesh runtime. No flat export, format
  decision, app edit, new master or device verification was performed.

Blender exporter contract: https://docs.blender.org/manual/en/4.3/addons/import_export/scene_gltf2.html
glTF semantics: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
Native source: Source/inventory_maple_r11.py. The complete
per-stage and source material/motion receipt is native-inventory.receipt.json.

## Reproduce

Use the [immutable published master](../Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend)
at its input commit listed above, independently verify its SHA-256, then run this
against the downloaded archive in a fresh output directory with stock Blender 4.3.2:

```sh
blender -b --factory-startup --disable-autoexec -t 4 /path/to/exact-r11.blend \
  --python-exit-code 17 --python Source/inventory_maple_r11.py -- /path/to/new-receipt.json
```

The script writes the combined receipt and three per-date JSON summaries without
saving Blender data. Variable elapsed seconds are observational. The stored
combined receipt has SHA-256 617ec45af06e1e93a81509c28d704fc083da8d4e331d2f50f067a77079dccaee.
