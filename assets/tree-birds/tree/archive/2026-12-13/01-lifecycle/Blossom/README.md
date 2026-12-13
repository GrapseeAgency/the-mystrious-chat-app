# Blossom · Yoshino | One life

Open **Yoshino-One-Life.blend** in Blender 4.3.2. The file starts in bloom. Scrub to frame 1 or press Shift + Left Arrow, then Space. The full timeline runs for about 26 seconds at 24 fps. Use F12 for the Cycles materials; solid view uses simpler colours. No external textures, linked files, scripts or add-ons are required for playback.

## Where to look

| Frame | What to inspect |
| ---: | --- |
| 1 | Young graft with a growing leader |
| 37 | First side shoots |
| 111 | Young canopy in leaf |
| 195 | Blossoms on the developing scaffold |
| 222 | Expanding crown |
| 373 | Last source growth sample |
| 385 | Resting framework |
| 403–440 | Swelling buds, opening clusters and full bloom |
| 461–481 | Petal fall and leaf expansion |
| 514 | Summer foliage |
| 557–598 | Gold, copper, release and drift |
| 625 | Bare winter crown with buds |

The active camera follows the young leader and then holds position. A second camera, **Source view | 5.55 m**, retains the original fixed framing for comparisons. Some of the expanded canopy can exceed that tighter frame.

## Edit the tree

- Collection **01** contains the 1,503 named source wood objects. Their absolute shape keys carry the sampled growth poses. The growing extension over the graft is in **02**.
- **03–05** hold supplementary spurs, flower and leaf carriers, and loose petals. In the Spreadsheet, inspect *first_frame*, *microclimate*, *organ_index*, *natural_roll* and *size_m*. The *parent_index* on each carrier lists the supporting source branch through the scene property *source_wood_ids*. Supplemental shoots on daughter spurs record their original woody ancestor. The carrier points are baked positions: if you reshape a bough, its dependent carrier points must follow your edit.
- Enable collection **90** in the viewport to edit the organ templates. Keep this library disabled in renders. The collection variants supply the timeline instances, including the folded-to-open petal and blade shapes.
- Disable collection **80** in renders and enable Render Properties → Film → Transparent for an isolated tree. For a bare stage without drifting petals or shed foliage, use a winter frame such as **625**. If your Blender distribution omits OpenImageDenoise, disable render denoising or use the official 4.3.2 build.

## What the file carries forward

Base: GrapseeAgency/the-mystrious-chat-app, commit **cf183ac9dfa7dafa67983e1ce06a2c3799b121d6**, under *assets/tree-birds/tree/sakura/lifecycle*. The source unpacker validated 138 chunks across three bundles and 22 native files. The current scene was built from the mature editable dormant body, source growth programs, canonical dormant stages and both mature seasonal meshes. The 3,664 original blade stations and 1,258 flower-cluster stations contributed their real mounting positions and directions. Companion templates are sampled from the original geometry rather than keeping a separate unique mesh for every flower or blade.

The scene adds 4,471 later spurs, including upper-canopy renewal. At frame 440 its geometry graph instances 58,537 flowers in 19,824 clusters. At 514 it instances 35,521 blades. The pink throat, cupped petals, calyx, stamens, blade surfaces and petioles are mesh geometry, not billboards. The render proofs are individual Blender Cycles frames from the saved project.

## Verification and limits

**Readback.json** records a fresh load with script auto-execution disabled. All 32 sampled growth stages match the active source wood IDs. The 17,798 comparable same-topology member samples matched their source coordinates. The final 1,503-member wood vertex digest is identical to the source mature digest. The scene uses linear interpolation between material stations, with an adapted root flare, juvenile topology and shoulder mapping where source topology changes. The early years are compressed; the final 240-frame span is one season cycle. Neither age nor calendar timing is an empirical prediction.

Seasonal motion is authored: petals drift from cluster positions, not a physical simulation of every original petal. Pigment change is staggered by cohort. Twig and organ overlaps during growth, wind and falling motion have not been exhaustively collision-checked. These additions do not inherit the repository's local contact certificates. The project does not change the app or include a mobile renderer.

## Optional source rebuild

This is unnecessary to open, edit or render the standalone project. With Python 3.11+, Blender 4.3.2, and the exact original repository release folder, run:

    python Source/rebuild.py /path/to/assets/tree-birds/tree/sakura/lifecycle /new/work/directory --blender /path/to/blender

The helper checks release and unpacker identifiers, restores the original data, runs its age sampler, extracts the organ templates, builds the new timeline, then runs the saved-file comparison. The output goes into the new directory's *deliver* folder. The four underlying programs were exercised directly during production; the optional convenience wrapper was syntax-checked, not separately run end-to-end. Different Blender builds may write different file bytes even when vertex positions agree.

Botanical reference for the order of bloom, foliage and yellow fall colour: [NC State Extension, Yoshino cherry](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/common-name/yoshino-cherry/).
