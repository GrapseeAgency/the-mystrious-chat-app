import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent
see=lambda k:json.loads((R/'checks'/(k+'.json')).read_text())
A=see('archive');N=see('native-growth');I=see('identity');F=see('films')
assert N['master_sha256']==A['archive_sha256']==I['output_sha256']and I['identical']
n=sum(g['count']for g in I['current']['collections'].values())
after_five=[x for x in N['before_and_after']if x['age_frames']==5];strong=max(after_five,key=lambda q:q['prior_length_mm']-q['new_length_mm'])
(R/'README.md').write_text(f"""# Maple | Finding the Crown

The early forks now build into the same maple’s crown without the largest new shoots rushing nearly to full size over their first few poses. In two early growth cohorts, **{N['tree_axes_corrected']} existing shoots** lengthen from their own wood; **{N['dependent_axes']} dependent original axes** stay with the short-lived motion as their own parents extend. This is the same trunk, same young leaf organs, same old crown.

The original owner record assigns each affected seat to its own known branch. The native modifier moves the existing leaf and bud points **before** the established seasonal instancer. No new branch, leaf or root replaces the old tissue. Of **{N['registered_leaf_stations']} original leaf sites** registered to those branches, {N['existing_same_owner_leaf_positions_checked']} owner-position observations were checked in native Blender, with a largest difference of **{N['maximum_same_owner_leaf_position_delta_mm']:.6f} mm** from the same measured branch motion. At five frames after onset, one of the fastest original shoots went from **{strong['prior_length_mm']:.2f} mm** of exposed model length to a gradual **{strong['new_length_mm']:.2f} mm** at source frame {strong['frame']}; it reaches its exact old pose on the recorded date.

## One native editable

- **Maple | Where the Wing Fell · origin** remains the same.
- **Maple | Between the Lobes**, 1–3120: the two short groups of young shoots are corrected. The seasonal bands of the young tree and established crown are unchanged outside those local envelopes. The same dedicated **PL** portrait camera and the original **F** and **B** are still available.
- **Maple | One continuous life**, 1–3287: the live camera strips and their connecting frame are unchanged. This file contains no newly baked full-timeline film.

The original stored mesh identity checks repeat for **{n:,} inherited meshes**, the selected authored key shapes, existing cameras and source seasonal controls. Native readback compares positions with the sealed predecessor at the origin, first established frame and later crown ages. [Exact native evidence](checks/native-growth.json) · [Lineage](checks/identity.json) · [Matched optics](checks/matched-shoots.json).

## Visual checks

- [Finding the Crown](Maple-Finding-the-Crown.mp4): {F['whole']['duration']:.2f}s, {F['whole']['distinct_source_images']} distinct native views, including twenty-six consecutive emergence poses, previous individual young forms, and the mature seasons.
- [In portrait](Maple-Finding-the-Crown-in-Portrait.mp4): {F['portrait']['duration']:.2f}s, {F['portrait']['distinct_source_images']} observed native phone views including the unaffected late tree.
- [Early growth](Maple-From-the-Forks.png) · [Matched before and after](Maple-Shoots-on-Their-Wood.png) · [Young to mature](Maple-Stations-of-Growth.png) · [Phone reading](Maple-Crown-in-Portrait.png) · [The live reading](Maple-The-Crown-Reading.png).

These are native photographic samples with some held frames, not a real nursery calendar, a full rendered movie or an app capture. Not every small shoot in the crown has been remodeled. The inherited wide phone framing and foreground are deliberately unchanged. In the three mature views, visible wood alone occupies roughly one-fifth of the portrait height ([measured original framing](checks/inherited-portrait-framing.json)); the foliage can occupy more. The Japanese maple can grow from paired buds, a documented basis for the forked form ([UBC Botanical Garden](https://botanicalgarden.ubc.ca/news-events/august-2017-in-the-garden/)); the species’ foliage and small spring flowers emerge together ([Flora of China](https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064)). The project’s dates are illustrative rather than biological intervals.

Direct dependency: **Maple | Through the Grain**, sealed cloud archive SHA-256 `1ed758ace6ccf1309eb70371efa37d0b8e55bf69e6edb5291cb478d448c2c2d4` and exact editable SHA-256 `{N['parent_sha256']}`. The predecessor’s exact editable is verified on [GitHub main at `4ba0023`](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/4ba0023785e834371b5d0feacd3293251b4631e0). This separate continuation preserves that release and does not update older archive files. The native master is **{A['bytes']:,} bytes**. [Manifest](SHA256SUMS) · [Retained intact photographs](checks/retained-proofs.json).
""")
