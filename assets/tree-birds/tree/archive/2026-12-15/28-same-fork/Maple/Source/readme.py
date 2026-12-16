"""Create the release notes from the reopened native evidence."""
import json
from pathlib import Path
r=Path(__file__).resolve().parent.parent
see=lambda p:json.loads((r/'checks'/(p+'.json')).read_text())
A=see('archive');N=see('native-forks');I=see('identity');F=see('films')
assert A['archive_sha256']==N['master_sha256']==I['output_sha256'] and I['identical']
n=sum(c['count']for c in I['current']['collections'].values())
d=[]
for row in N['sites']:
    a=row['checks'][0];b=row['origin']
    good=[x for x in row['surface']if x['exposed']]
    d.append(f"- Existing fork `{row['id']}` (origin frame {b['birth']}): its base was **{a['previous_socket_to_same_parent_ring_mm']:.2f} mm** from its own native parent station, now **{a['current_socket_to_same_parent_ring_mm']:.5f} mm**. {len(b['leaves'])} original young {'leaf'if len(b['leaves'])==1 else 'leaves'} follow the same correction. Its shoulder shapes match on the exact origin-to-main handoff to **{row['carried_shoulder_geometry_max_mm']:.6f} mm**.")
s='\n'.join(d);w=F['whole'];p=F['portrait']
(r/'README.md').write_text(f"""# Maple | The Same Fork

The first two side shoots of the same Japanese maple now start on their own wood. Before, the study showed them a little beyond the parent as it grew up to meet them. Now each has a fixed seat on the moving parent stem, and its existing young leaves follow that same motion. Small, asymmetric shoulders meet the original bark rather than becoming separate growth. Four briefly exposed leader ends now soften into their own next growth rather than looking freshly cut. Farther out of the close view, the inherited trunk and crown keep growing on their original calendar.

## Native editable

- **Maple | Where the Wing Fell · origin**, 1–168: from the samara, new root and living tip to the first pair of true lateral forks. **OA** is the close view, **PO** is the dedicated phone portrait.
- **Maple | Between the Lobes**, 1–3120: the same tree develops toward recurring mature seasons. **F**, **B** and **PL** keep their prior roles. These are the two same fork sites, not new branches.
- **Maple | One continuous life**, 1–3287 at 18 fps: the two already published camera scene strips are untouched. They meet at reading frame 168 on the original clocks.

## What reopened and matched

{s}

The shoulder fits the actual parent bark by ray and extends only to the original side shoot. The fitted bark reads the real branch’s light, age and grey wood fields, so it greys at the same rate. Where these early twigs are covered by old wood at sampled mature dates, the optional shoulders recede instead of inventing external branches. The shoulder is a fitted surface, not a welded solid; its lower edge remains visible in the close view of the older fork. Native readback also checks the old and new source geometry at matching dates; **{n:,} inherited source meshes and their recorded placements**, the prior leaf and flower basis fingerprints, seasonal control attributes and inherited F/B optics were unchanged.

## Look at the change

- [The same fork](Maple-The-Same-Fork.mp4) covers the wing, tiny first shoots, their actual change in 17 Cycles poses, the native handoff and the established seasons. {w['duration']:.2f}s, {w['distinct_source_images']} distinct observed native images with short holds.
- [From the phone](Maple-The-Same-Fork-in-Portrait.mp4). {p['duration']:.2f}s, {p['distinct_source_images']} native portrait poses at 390 × 844 presentation, from the young forks to the autumn colour, bare crown and green return.
- [Old and new at the same lens](Maple-Born-on-the-Wood.png) · [The two new starts](Maple-The-Same-Fork.png) · [The same wood maturing](Maple-The-Same-Wood.png) · [Phone framing](Maple-Same-Fork-Portrait.png) · [Live Blender timeline](Maple-Live-Fork-Reading.png).

This is an editable Blender continuity pass, not a rendered film of all 3,287 frames, a simulation of an actual regional growing calendar, or a live app screen. The unchanged origin shots and the fully covered mature shots were kept byte-for-byte from the rounded candidate; the changed exposed woodland shots were rerendered from the final editable. The closest proof cameras are for comparison and do not change the original camera tracks. The model distinguishes the irregular first side shoots from cultivar-specific habit; it does not add a new generalized architecture or claim every junction has been remodeled. In the young-trunk close view, unrelated older trunk sections still show an inherited abrupt color band. The [matched archived source image](Limitations/Archived-Juvenile-Trunk.png) confirms it was already present; this pass does not recolor those pieces. The real plant bears opposite foliage with small lateral buds ([Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/23/)); the [UBC Botanical Garden](https://botanicalgarden.ubc.ca/news-events/august-2017-in-the-garden/) notes that paired buds can produce its characteristic forks. These particular native stations are inherited from the prior tree.

Parent: [The Living Tip, exact main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/101f39206eb3b88ce8e9bd0fa931359660501904/assets/tree-birds/tree/archive/2026-12-15/27-living-tip/Maple). The reblocked master is **{A['bytes']:,} bytes**. [SHA256SUMS](SHA256SUMS) · [Native fork distances](checks/native-forks.json) · [Original identity](checks/identity.json) · [Retained native images](checks/retained-proofs.json).
""")
