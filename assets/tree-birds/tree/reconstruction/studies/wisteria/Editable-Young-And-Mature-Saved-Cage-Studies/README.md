# Wisteria, first stake and mature cedar: two editable studies

Open [the Blender file](Wisteria-Separate-Young-and-Mature-Saved-Cage-Studies.blend) and use Blender’s Scene selector to switch between the two independently editable sets. Each scene has its own objects and meshes; there is no shared pose, timeline, camera, floor, attachment, or combined plant.

| Scene | Saved source | Editable contents |
|---|---|---|
| **01 · Young vine and first stake** | [Original early-training portable cages](../Fujidana-First-Stake-And-Young-Stem-Saved-Cages/README.md) | Exact authored young stem `Year 4.00` shape at its saved f210.84774780273438 weight peak and first split stake cage; 2 objects, 1,472 vertices, 2,936 triangles. Not a live f217 evaluation. |
| **02 · Mature cedar and central braid** | [Original mature portable cages](../Fujidana-Mature-Cedar-And-Braid-Saved-Cages/README.md) | The original 32 cedar support cages and 3 mature woody core cages, associated with the original f832 authored show state; 35 objects, 12,924 vertices, 25,708 triangles. Not an evaluated f832 canopy. |

The derivative uses exact portable positions, topology, display-role assignments, stored object transforms, and a proper axis rotation back to Blender’s Z-up metre basis. These are saved cages; the file does not include canopy leaves, soil, field habitat, live cedar seats, native modifiers/shaders, or age interpolation. No original master was opened. No render, viewer check, native cold reopen, or app use was performed.

The [static receipt](editable-training-stage-static.receipt.json) pins the finished 2,047,504-byte .blend, including SHA-256 `3b9023ea19d13005665daca9a6ab84391cab4524a617fcd99b050f32958bfed5`. A separate raw SDNA scan confirmed both disjoint object/mesh graphs and scanned the full file and each complete save-path array. It found no external reference IDs or private path patterns.

The [author](author_editable_training_stage_pair.py) takes the two unchanged portable GLBs and writes one new file in a dedicated scratch working directory. Use the pinned Blender 4.3.2 executable documented in the source, an empty factory session with autoexec disabled, no network, and an isolated temporary home equal to the working directory. Run `blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 17 --python "$AUTHOR" -- "$YOUNG_GLB" "$MATURE_GLB"`. The author checks exact input hashes and geometry before saving. Use [the static scanner](audit_editable_training_stage_pair.py) with ordinary Python (`"$BLEND" "$SDNA_HELPER"` arguments) and the pinned [published SDNA helper](../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py); no Blender is needed for that inspection.
