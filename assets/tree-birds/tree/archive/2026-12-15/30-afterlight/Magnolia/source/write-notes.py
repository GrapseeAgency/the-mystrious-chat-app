"""Compose accurate release text from the measured edit and reopened proof."""
import json,sys
from pathlib import Path
D=Path(sys.argv[1])
a=json.loads((D/'afterlight-authoring.json').read_text())
r=json.loads((D/'proof'/'rest-readback.json').read_text())
p=json.loads((D/'media-proof.json').read_text())
history=json.loads(next((D/'proof').glob('readback-*.json')).read_text())
scenes=a['scenes']
annual_cases=sum(len(t['annual']) for t in r['scenes'].values())
mask_cases=sum(len(json.loads(x.read_text())['records'])for x in (D/'proof').glob('same-station-*.json'))
counts=[(name[:2],q.get('annual_rest',{}).get('station_count',0),sum(v.get('preserved_stations',0)>0 for v in q.get('annual_rest',{}).get('coverage',[])))for name,q in scenes.items()]
first=sum(len(v['first_year'])for v in scenes.values())
changes={k:x['different_pixels_over_4_255']for k,x in p['matched_native_views'].items()}
forms='; '.join(f"{n}: {count:,} rest stations across {ys} original autumn cohorts" for n,count,ys in counts)
title="""# Magnolia · Afterlight

The same editable saucer magnolia (*Magnolia × soulangeana*), with one seasonal break joined up: autumn now leaves a visible trace through winter and into the next spring. The first leaves still grow and fall as before. On the ground, they stay, weather and break down while the same stem wakes again. Later in life, a small sample of the original year's fallen blades stays among the grass. The exact earlier branches, buds, crown and seasons remain the plant's history.

"""
links=f"""- [Editable Blender master](Magnolia-Afterlight.blend)
- [The first winter](The-First-Winter.png) and [Leaves from last season](Leaves-from-Last-Season.png)
- [Growth and renewal](Springs-Leaving.png) and [native seasonal film](Magnolia-Afterlight.mp4)
- [The trained tree on a phone](Afterlight-Profile.png), an illustrated Blender mockup, not an app or device capture
- [Reference notes](source/reference-notes.md), [replay script](source/reproduce.sh), [exact checksums](SHA256SUMS)

"""
body=f"""## Same plant, seasons that carry over

This chapter derives from [the published Forkline](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/0cb15b5acfa81197be66a90eb3d988b5a2b3f6f2/assets/tree-birds/tree/archive/2026-12-15/27-living-low-fork/Magnolia) master SHA-256 `{a['parent_SHA256']}`. Forkline is a required dependency and is not replaced. Forkline retains the published Budwood ancestor at commit `4c3d1886f118de1e451346cc5fddfa7affdfe2dd`. Keep the edit beside these earlier assets.

The first-year leaf layer takes over after each of the old leaves' last resting frame. The reopened master verified **{first} exact handoffs** across the orchard and trained plantings, with the original world transforms and every sampled mesh coordinate matching at the join. The leaves darken from yellow-brown, faintly curl and gradually fragment. In each planting the earlier stems are allowed to resume exactly at their inherited clock. The rest does not erase the following spring.

For the annual crown, the ground layer holds recorded donor and world matrix from the original fully settled leaf. The continuation starts one frame after the captured pose. The participating point is retired from its old instance selection at that handoff, not duplicated; the full unmodified earlier networks stay inside the master. Reopened native counts: **{forms}**. These are selected remainders, not the entire lot of leaves.

The [lineage readback](proof/readback-{history['frames'][0]}-{history['frames'][-1]}.json) compares {history['unchanged_meshes']:,} existing stored meshes and {history['unchanged_mesh_xyz_controls']:,} coordinate controls, {history['unchanged_actions']:,} archived actions, all {history['preserved_original_cameras']} cameras, all seven packed maps, and {len(history['native_cases'])} sampled pose/dates away from the annual transfer interval. The included same-station readbacks inspect **{mask_cases} actual pose/date cases** inside that interval: unselected instancer points stay the same. [Rest readback](proof/rest-readback.json) independently compares the actual instance matrices on **{annual_cases} dates and plantings** and checks the 16 first-season changes. Branch movement, flowers and the crown’s seasonal clock are inherited, not newly animated in Afterlight.

## Open it in Blender

Open the packed scene with Blender 4.3.2. Existing cameras stay untouched. Local proof cameras are temporary renderer setups only. Dates:

| Frames | Moment |
|---|---|
| 962–1144 | First shoot, growth, leaf release and first rest. Individual fallen leaves take over from 1105–1129. |
| 1145 | Established year-two scene resumes; the first season's leaves remain on the ground. |
| 1259–1326 | The second flush begins and the original first-year residue becomes fragmentary. |
| 1509 / 1510 | Year two to year three. |
| 9539 / 9540 / 9617 | The last mature winter/spring handoff and opening bloom. |
| 9721 / 9826 / 9904 | Final summer, autumn foliage and bare crown. |

[NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) supports the hybrid's deciduous yellow-brown leaf fall. [Virginia Cooperative Extension](https://ext.vt.edu/content/pubs_ext_vt_edu/en/HORT/HORT-24/HORT-24.html) supports the alternation of the deciduous foliage and regional bloom times. Seasonal weathering, leaf density and flight data in this simulated orchard are artist's interpretations. We do not project measured specimen decay rates, solve leaf/grass collisions, guarantee all dates or deploy app logic.

The [film readback](media-proof.json) ties {p['film']['decoded_frames']} decoded frames ({p['film']['duration_s']:.2f}s) to {p['film']['distinct_native_images']} distinct native images. It mixes held views with {p['native_fall_interval']['direct_consecutive_frames']} consecutive renderings of the first autumn (frames 1099–1114), identified in the storyboard. No image interpolator was used. The before/after photos pin the same settings. They differ by more than four 8-bit levels in these counts of image pixels: {', '.join(f'{k}: {n:,}' for k,n in changes.items())}. Grass can screen some leaves naturally. Native phone portraits keep the illustrated Verge foreground and tested controls; not a live profile, a physical solver, a gardener or proof that every element is finished.
"""
(D/'README.md').write_text(title+links+body)
