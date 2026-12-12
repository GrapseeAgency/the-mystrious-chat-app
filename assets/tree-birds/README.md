# Anuxeve Tree and Birds: editable offline assets

The repository tracks original source assets. Profile uses the bird models in a standalone Birdwatching viewer. The tree studies remain independent.

## Tree

Open the [fixed-camera growth study](tree/figures/Anuxeve-Fixed-View-Branch-Development.jpg). Run `bash assets/tree-birds/tree/rebuild.sh /absolute/path/to/new-output` with Node.js and Blender 4.3.2 to generate the separate editable Blender scene. Set `BLENDER_BIN` to a different Blender executable if needed. In Blender, scrub frames 0–720. Woody supports, bud sites and leaf cohorts have stable named objects and independent keys. The camera does not zoom or substitute a larger model.

The same synthetic trunk collar increases from approximately 0.63 mm to 18.11 mm in **diameter** in this juvenile sequence. The bark finish reacts to each support's current radius, becoming more textured where it thickens. The extra relief is a material treatment, not a physical displacement or measurement of bark thickness. The editable geometry and keys were unchanged by that treatment. The growing branches, leaf development and releases are synthetic model events, not field measurements or a claim of a mature crown. See the [original study notes](tree/ORIGINAL-STUDY.md) and [checks](tree/evidence/).

## Birds

Ten individually authored designs: ʻakiapōlāʻau, Araripe manakin, black robin, golden-cheeked warbler, Gouldian finch, hihi, ʻiʻiwi, marvelous spatuletail, Mauritius fody and palila. The viewer presents nine of these with a common chaffinch and offers palila as an extra study. Open `avifauna/art/<slug>/editable.blend` to edit the rig, shape keys and motion, or use the included self-contained detail and canopy GLBs. Each form has arrival, settling and departure animation. See the [motion reel with simulated calls](avifauna/review/Anuxeve-Birds-Motion.mp4), [fieldplate](avifauna/review/Anuxeve-Birds-Fieldplate.jpg) and [art documentation](avifauna/docs/OPEN-FIRST.md). The repository retains the fieldplate, editable assets, embedded GLBs, original source and check receipts; other rendered previews listed in the original pack are not required to regenerate or edit. No third-party photographs, sounds, purchased models or external asset downloads are required.

The landing evidence is from isolated gauges. No bird is attached to the Tree in these assets. Actual contact, branch clearance and the native renderer are separate work.
