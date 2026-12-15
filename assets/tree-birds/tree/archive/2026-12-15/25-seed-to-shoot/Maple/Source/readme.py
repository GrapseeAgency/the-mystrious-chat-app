from pathlib import Path
import json,hashlib
R=Path('release');C=R/'checks'
read=lambda x:json.loads((C/(x+'.json')).read_text())
A=read('archive');O=read('origin-readback');I=read('identity');F=read('film');H=O['handoff'];N=O['base_calendar'];C0=O['stage']
M='Maple-Where-the-Wing-Fell'
assert A['archive_sha256']==O['master_sha256']==I['output_sha256']
text=f"""# Maple | Where the Wing Fell

An editable beginning for the **same Japanese maple**. One dry wing lies in the litter; its root emerges under the fruit coat; the hook lifts, two elongated seed leaves open, the triangular first true leaves unfold, and later palmate foliage takes over. The new chapter ends at the previously published tree’s exact first shoot. The earlier archive is not replaced, and the app is not changed.

## Open the Blender file

- **Maple | Where the Wing Fell · origin**, frames 1–168: the new beginning. The regular macro camera is **OA**, and **OP** retains the original B portrait framing. To see the roots below the soil, choose **OC** and enable the **Explanatory section** view layer instead of **Above the soil**.
- **Maple | Between the Lobes**, frames 1–3120: the intact published tree. **F** covers young growth, maturing wood, autumn, a bare winter crown and the later green crown; **AG** looks close enough to see the small returning flowers; **O** looks at one pair of wings. **B** is the unaltered 390 × 844 portrait camera.
- The medium is Blender 4.3.2. All the editable geometry and materials are local to the file; no external textures, meshes or executable start-up scripts are required. The authoring Python is also included.

## Preview

- [Where the Wing Fell](Maple-Where-the-Wing-Fell.mp4): {F['duration_seconds']:.2f}s, {F['distinct_native_views']} distinct native views, at 480 × 360. It includes a {sum(1 for p in F['source'] if p['source']=='direct native motion')} displayed-frame origin sequence, with **16 distinct evaluated native motion renders**, one explanatory root view, and eight established-tree views held for viewing. Inspect [the render sheet](Maple-Where-the-Wing-Fell.png) for the cutaway label.
- [Early germination](Maple-Where-the-Wing-Fell.png) · [The exact handoff](Maple-The-Exact-Handoff.png) · [The tree through its life](Maple-Across-Its-Life.png) · [In the fixed phone profile](Maple-Origin-in-Profile.png).
- The signed editable starts with the original scene selected. The **Proof** directory contains individual native renders and JSON camera/pose ledgers. Seven whole-tree and four phone plates are verified, unaltered witnesses from the exact signed parent scene, listed in [inherited-native-proofs.json](checks/inherited-native-proofs.json). The new F1 photograph is matched to the origin’s final camera and render dimensions. The registered portraits composite those transparent renders into the unchanged profile layout, preserving both foreground masks. They are not app screens or a runtime integration.

## Native read-back

The archive was reopened in Blender. The new final pose shares **{H['stem_sections']} shaft sections** and **{H['exact_inherited_leaf_meshes']} young leaf instances** with the original first frame. Across the matched world vertices, the maximum differences were **{H['max_stem_vertex_gap_mm']:.8f} mm** on wood and **{H['max_first_leaf_vertex_gap_mm']:.8f} mm** on leaves; the camera matrix maximum component difference was **{H['camera_matrix_max_delta']:.8g}**. These are read-back tolerances of a modeled handoff, not field measurements. The original still evaluates to **{N['1']['leaves']} leaves** at frame 1, **{N['3004']['leaves']}** in late winter, **{N['3026']['open_or_opening_flowers']} open or opening little flowers** on the sampled return, and **{N['3064']['attached_wing_halves']} attached wing halves** on the following sample. The final native pose still showed **{N['3120']['leaves']:,} leaves**.

In the new scene the root appears before any above-ground shoot, the broad linear seed leaves precede the shallowly lobed triangular first true leaves, then the later palmate foliage, and all ten modeled laterals branch from depth-fixed attachment positions. The root growth itself is visible only in the explanation view or by editing the scene; it stops at the original first-shoot join. The native photographs demonstrate the handoff and selected stages, not comprehensive collision, field-growth, or device testing. The geometry comparison verifies the sampled early meshes, not a pixel-identity test of the two differently lit and shaded images.

The archive is a lossless reblock of a native Blender save. Source: GrapseeAgency/the-mystrious-chat-app `8f0a520293ee1ec8e2d4d78aef0a99b80be8ea32`, `24-leaf-architecture/Maple/Maple-Between-the-Lobes.blend`, SHA-256 `{O['parent']}`. The new editable is **{A['bytes']:,} bytes**; each release member is recorded in [SHA256SUMS](SHA256SUMS).

## Reproduce

Make a new work folder with the released **Source** and the exact preceding master above. With Blender 4.3.2, run `Source/origin.py` against that master in background mode with auto-execution disabled, passing an empty output path after `--`. Losslessly archive with `Source/archive_wide.py` (Zstandard level 16, 32 MiB blocks); reopen the result with `Source/check_origin.py` and `Source/identity.py`. Use the corresponding `Source/proofs.py` modes for the original, origin, motion and transparent portrait plates. `Source/plates.py` takes the signed `07-species-realism/Maple/Profiles/Maple-390x844.svg` template, SHA-256 `38889d4a658498a5b3b641e8b82bf34180ca48e6bff817dc4cc267d46f0b9501`. Use Pillow, Inkscape and the DejaVu fonts for the boards and FFmpeg/FFprobe for `Source/film.py`.

## Botanical grounding and scope

The fruit shape is the inherited paired-wing species stencil, with one wing used in the origin, not a claim that this older tree becomes its own offspring. The sequence emphasizes form and order, not how long any individual stage takes. The radicle and hooked shoot prior to the seed leaf pair are a compressed native representation. A field study of *Acer palmatum* var. *amoenum* recorded delayed germination in the surveyed forest; dormancy and local conditions matter. Neither the new chapter’s timing nor its modeled root depth is meant as a prediction or nursery guide.

- [USDA Forest Service, The Woody Plant Seed Manual (*Acer* chapter)](https://research.fs.usda.gov/treesearch/32626)
- [Kanagawa Prefecture, illustrated woody seedling guide (*Acer palmatum*)](https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=82)
- [Tanaka (1995), field study of seed demography in *Acer palmatum* var. *amoenum*](https://doi.org/10.2307/3236403)
- [Yale Nature Walk, Japanese maple](https://naturewalk.yale.edu/trees/aceraceae/acer-palmatum/japanese-maple-42)
"""
(R/'README.md').write_text(text)
