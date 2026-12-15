import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent
read=lambda x:json.loads((R/'checks'/(x+'.json')).read_text())
a=read('archive');n=read('native-continuity');i=read('identity');f=read('films');matched=read('matched-tip')
assert a['archive_sha256']==n['master_sha256']==i['output_sha256'] and i['identical']
N=sum(x['count']for x in i['current']['collections'].values())
leaf_dates=', '.join(str(x['start']) for x in n['fall'])
d=n['handoff'];skin=n['sampled_monotone_seed_seat_mm'];F=f['whole'];P=f['portrait']
max_release=max(k['release_match_mm']for v in n['fall']for k in v['parts'])
max_carry=max(k['max_absolute_vertex_error_mm']for k in d['transferred_litter_parts'])
(R/'README.md').write_text(f"""# Maple | The Living Tip

A small piece of this Japanese maple’s early life now actually stays together. The first stem has a live tapered growing point, not a flat end. The seed leaves and the first triangular true leaves stay on their own rings while the stem extends above them. Those exact blades then release on separate frames and settle as small litter. That litter is still there when the older, already established first shoot enters.

The original mature wood, branches, foliage, flowers and wings are not redrawn. The mature timeline and its recurring seasons remain editable, and the original wide camera, old fixed phone crop and newer whole-crown portrait remain available. No app work is included.

## Open the editable

- **Maple | Where the Wing Fell · origin**: 1–168. The earliest wing, root, seed leaves, first true leaves and their release. **OA** is the close view. **OC** and *Explanatory section* show the root below the soil. **PO** is the existing phone view.
- **Maple | Between the Lobes**: 1–3120. The signed first shoot through the recurring mature seasons, keeping the previous **F**, **B** and **PL** cameras. A separate additive collection holds the small early litter as it gradually sinks into the inherited ground.
- **Maple | One continuous life**: 1–3287. A live Blender scene-strip reading at 18 fps. The first strip uses the origin through frame 167, the second begins with the established tree at its frame 1 (reading frame 168). That avoids repeating the identical inherited pose. Both source scenes keep their original dates. The seed, both sides of the handoff, and mature autumn were sampled at their actual positions in that reading; a full 3,287-frame movie is not part of this release.

## Native evidence

- [The living tip and the first small fall](Maple-The-Living-Tip.mp4), {F['duration']:.2f}s, {F['distinct_source_images']} direct native source views including sixteen release poses, the live handoff, and the signed mature branch/season views.
- [One life in portrait](Maple-One-Life-in-Portrait.mp4), {P['duration']:.2f}s, {P['distinct_source_images']} native portrait poses in 390 × 844 presentation. Retained mature proofs remain as they were published, including the smaller exact native summer sample.
- [The early shoot](Maple-The-Living-Tip.png) · [Matched tip at frame 66](Maple-One-Living-Node.png) · [The first small fall](Maple-The-First-Fall.png) · [One continuous life](Maple-One-Life.png) · [The portrait handoff](Maple-The-Phone-Handoff.png).

Reopened in native Blender 4.3.2. At sampled origin frames 56, 66 and 82 the seed-leaf seats were now **{skin['56']:.2f} → {skin['66']:.2f} → {skin['82']:.2f} mm** above the model datum, on their own ring. The later first true pair stays on its higher ring. The four blades enter the air at **{leaf_dates}**; for each, the released geometry matches the last attached world pose to within **{max_release:.8f} mm**. At the seam the identical six litter parts (four blades, two tiny stalks) match within **{max_carry:.8f} mm**, the seven original stem sections within **{d['max_original_wood_gap_mm']:.8f} mm**, and the original 86 mm macro camera matrix within **{d['camera_matrix_max_delta']:.8g}**. The unchanged original tree identity audit matched **{N:,} inherited meshes**, along with the prior calendar and key-shape fingerprints.

These are sampled native checks and illustrative developmental stages, not a botanical calendar or a physics claim. The tiny leaf flights are shaped trajectories with a measured landing point, not collisions against every grass blade; some settled litter is hidden by grass in the wide view. The reels are evidence cuts and holds, not a continuous rendered film or app capture. The proof-only cameras and render preparation are in [Source/proofs.py](Source/proofs.py); they do not modify the published editable.

Parent: [Still Under the Sky at the signed main commit](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/01140856ae04823997642c377ee6ce998a0a8ed8/assets/tree-birds/tree/archive/2026-12-15/26-continuous-clearing/Maple), native SHA-256 `{n['parent_sha256']}`. This editable is **{a['bytes']:,} bytes** and uses lossless native reblocking. [SHA256SUMS](SHA256SUMS) · [continuity readback](checks/native-continuity.json) · [identity](checks/identity.json) · [retained native evidence](checks/retained-proofs.json).

The leaf order follows the [Kanagawa Prefecture Japanese maple seedling study](https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=82): broadly linear seed leaves and triangular first true leaves. [Purdue Arboretum’s Japanese maple record](https://www.arboretum.purdue.edu/explorer/plants/23/) documents the opposite arrangement and terminal and lateral buds. Live scene strips follow the [Blender 4.3 SceneSequence specification](https://docs.blender.org/api/4.3/bpy.types.SceneSequence.html).
""")
