"""Write the receipt-backed design and continuity notes."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent
see=lambda t:json.loads((R/'checks'/(t+'.json')).read_text())
A=see('archive');N=see('native-grain');I=see('identity');F=see('films')
assert A['archive_sha256']==N['master_sha256']==I['output_sha256']and I['identical']
mo=[p for row in N['dates']if row['frame']>=104 for p in row['joints']]
max_before=max(x['before_max_vertex_gap_mm']for x in mo);max_after=max(x['after_max_vertex_gap_mm']for x in mo)
n=sum(q['count']for q in I['current']['collections'].values())
(R/'README.md').write_text(f"""# Maple | Through the Grain

The same Japanese maple still has its early shoots, old branches and recurring seasons. In this pass the dark, stepped bands around its main stem are softened where **five existing axial sections meet at four original stations**. Young red-brown cortex turns into the greyer older wood across those joins instead of stopping at each modeled section. The correction blends a few real rings on each side; it does not redraw the trunk or create a new branch.

## One editable reading

- **Maple | Where the Wing Fell · origin**, 1–168: the same fallen wing, root and early lateral shoots.
- **Maple | Between the Lobes**, 1–3120: the established old stem, branches and seasons with the original **F**, **B** and **PL** optics.
- **Maple | One continuous life**, 1–3287: the same two native scene strips meet at the exact original handoff, without changing either source clock. The new surface has no influence at the inherited first frame; it enters gradually from frame 24.

## The original wood still drives it

The four pairs of native sixteen-point rings now share their actual position, bark tangent and cortex fields once the blend is fully in. Eight internal model caps are hidden at those joins while remaining in the original mesh data. At the sampled later poses, the maximum paired-sector separation went from **{max_before:.3f} mm to {max_after:.6f} mm**. The largest centreline adjustment was **{N['maximum_centreline_shift_mm']:.6f} mm**. All {N['original_reference_pose_comparisons']} evaluated source-reference readings matched the sealed parent within **{N['original_reference_max_mm']:.6f} mm**; its {N['origin_pose_comparisons']} sampled origin axes also match. The earlier mesh identity audit repeated against **{n:,} inherited source meshes and their recorded placements**. The new hidden references are exact readers of the same mesh and native controls, not extra trunks in the render.

## Native proof

- [Through the Grain](Maple-Through-the-Grain.mp4), **{F['whole']['duration']:.2f}s** with {F['whole']['distinct_source_images']} distinct observed native poses and short holds.
- [The same maple in portrait](Maple-Through-the-Grain-in-Portrait.mp4), **{F['portrait']['duration']:.2f}s** at 390 × 844.
- [Matched before and after](Maple-The-Old-Bands.png) · [The same maple, from wing upward](Maple-Through-the-Grain.png) · [Old wood through age and season](Maple-Colour-of-the-Bole.png) · [Phone framing](Maple-Grain-in-Portrait.png) · [The unchanged native reading](Maple-The-Grain-Reading.png).

These are native Blender examples and matched optics, not an app capture or a 3,287-frame rendered film. The six before-and-after poses use the same native optics. Five show visible changes; the late close control at frame 1801 is pixel-identical because the inherited outer bark already covers the modeled sections there. Four overlaps are corrected; this does not weld the whole mesh, model cambium, or alter the older tree’s leaf, bud, flower or seed biology. Other branch seams and the inherited background still read differently in some close angles. For the natural bark colour range, [North Carolina State Extension](https://plants.ces.ncsu.edu/plants/acer-palmatum/) describes the variation of young stems and greyer old branches, and [HortFlora](https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f) notes cultivar variation.

Dependency: **Maple | The Same Fork**, sealed cloud archive SHA-256 `833d5a901417cb5da067a8576406ea6f92ce0aa14f14d9b1341a848ed2228d84`, editable SHA-256 `{N['parent_sha256']}`. The model is a separate additive continuation. At authoring, this dependency was sealed independently; this note does not claim a Git publication. The master is **{A['bytes']:,} bytes**. [Manifest](SHA256SUMS) · [Native continuity receipt](checks/native-grain.json) · [Identity audit](checks/identity.json) · [Matched optics](checks/matched-grain.json).
""")
