# Magnolia Orchard f1258: First Wood, paired stipule and grade

This self-contained neutral GLB joins four original meshes from **one captured Orchard frame**: the actual First Wood stem, the two halves of one young stipule casing, and the full original grade. The source assets are the published [stem/grade excerpt](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/7f9dbc113ca763525fc27ee6dea5dad8b8144b57/assets/tree-birds/tree/reconstruction/studies/magnolia/first-wood-f1258-portable-stem-grade/) and [stem/stipule excerpt](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c05315f7b0e17bfc04b4c5c7308984a7cabc38d1/assets/tree-birds/tree/reconstruction/studies/magnolia/first-wood-f1258-portable-stipule-seat/). The assembler compared literal stem positions, display indices, original topology, lineage and affine in both inputs before keeping the stem once. Neither casing half nor any other object was aligned, refit, scaled, or translated. The full grade is still the original ±900 m quad.

The included camera is a **new static inspection camera**, not a recovered Orchard render camera. It is not a scene or visual-acceptance test. The original Float32 XYZ and native source affines are retained, followed by one fixed conversion to glTF Y-up. Camera fitting does not alter geometry. The GLB retains source edge-pair, polygon-corner, polygon-offset and existing face-slot buffers in mesh extras, so the original untriangulated surfaces remain recoverable. Generic GLB conversions may strip those optional references.

A readback decoded the new serialized resource set and matched every kept geometry and affine to the published inputs. It reproduced **112** strict stored stem–grade edge crossings and **17 + 29** basal skin-edge crossings from the two preserved stipule halves under both stem-quad triangulations. These are static checks on original geometry, not live contact or a dynamics claim. The casing is leaf-associated tissue, not a flower bud or a bloom. No leaf blade, grass, shaders, original lighting, animation or app work is included.

Reproduce locally with Python and NumPy, using the two exact published GLBs:

```sh
python assemble_f1258_combined.py Orchard-f1258-First-Wood-Stem-and-Grade.glb \
  Orchard-f1258-Stem-and-Original-Stipule.glb NEW_ASSEMBLY.glb
```

The assembler does not open a Blender file. It parses the published GLB inputs and reports the resulting source equality and static geometry evidence. Matrix hashes in the receipt use the Float32 glTF column-major node order; the original row-major numbers are retained in the mesh metadata.
