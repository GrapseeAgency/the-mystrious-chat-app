# Magnolia Orchard raw wood + original habitat composition

A portable, reference-only assembly of three existing archived artifacts: **Year 25 raw wood**, **the original full grade**, and **the original near-root verge excerpt**. The [wood package](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3923759f54e62b702d8cbb69807f30a18d1ab4ae/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold) and [habitat package](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/8e4fe2506814d1a5548cf302620fc20d90dc2bec/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Original-Root-Habitat) remain the source of all geometry. No large binaries are copied into this folder.

Both source receipts bind the same pinned original Orchard scene. The wood PLY contains exact specimen-local pre-modifier Year 25 positions; the manifest applies its original f32 root-to-world matrix once as a separate node transform. Full grade and raw verge are already in the original world coordinates and each uses identity placement. All are metres. The GLB adds only a common root-axis conversion from Blender Z up to glTF Y up. Wood, grade and verge are separately named nodes; they can be hidden independently in a scene-aware viewer or omitted at assembly. The full grade extends to ±900 m, so omit or hide it to frame the smaller objects conveniently.

## Use offline (no duplicate files in this handoff)

Place the already-published wood asset and its provenance JSON in one local directory and the already-published grade, verge and their habitat provenance JSON in another. All exact names, byte counts, GitHub commit links, compressed/decoded hashes and transforms are recorded in the small composition manifest. No network calls are made by the assembler. It writes to stdout; if desired, redirect it to a new disposable GLB:

```sh
python compose_raw_orchard_reference.py Orchard-Wood-Habitat.composition.json WOOD_DIR HABITAT_DIR > Orchard-Wood-Habitat.reference.glb
python compose_raw_orchard_reference.py Orchard-Wood-Habitat.composition.json WOOD_DIR HABITAT_DIR --omit grade > Orchard-Wood-Verge.reference.glb
```

The original float32 PLY coordinate arrays and exact wood placement remain intact; the portable GLB display uses triangle fans, while original polygon and provenance records remain in the pinned PLY or OBJ. It adds no materials, cameras, sky, birds, contact geometry or phenology.

**No grounding adjustment.** The original raw wood cage reaches approximately −86 mm Z while the grade is at approximately −2 mm; this comparison of coordinate ranges does not establish authentic ground contact or grounding quality. The assembled reference is pre-modifier, not an evaluated Orchard frame or a verified visual. No Blender or original master is involved in assembly.

