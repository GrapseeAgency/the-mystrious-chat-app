from pathlib import Path
import json,statistics
R=Path(__file__).resolve().parent.parent
get=lambda n:json.loads((R/'checks'/(n+'.json')).read_text())
I=get('identity');Q=get('native-readback');A=get('archive');M=get('authored');F=get('films');C=get('matched-optics')
assert I['identical'] and I['output_sha256']==Q['output_sha256']==A['archive_sha256']
n=sum(x['count']for x in I['current']['collections'].values())
ages=Q['scenes']['main'];ss=[ages[str(z)]for z in (2972,3004,3026,3098)]
old=100.*statistics.mean(z['original_wood_height']for z in ss);new=100.*statistics.mean(z['new_wood_height']for z in ss)
t0=ages['610']['original_wood_xy_bounds'];t1=ages['610']['new_wood_xy_bounds']
(R/'README.md').write_text(f"""# Maple | In the Same Clearing

The same Japanese maple, from the first seed leaves to its mature seasons, seen through an optional pair of portrait cameras. The plant does not scale to fit the frame. The camera gives its young shape the space it needs, follows the growing crown and stays locked once the crown fills out. At the seed-scene handoff the two new cameras occupy the exact same position and lens setting.

The new portrait keeps a visible margin beside the young branch that previously came nearly to the phone edge. At source frame 610 the measured left wood margin changes from **{100*t0[0]:.2f}% to {100*t1[0]:.2f}%** of the same portrait width. Across four mature controls, visible wood occupies **{new:.1f}%** of portrait height on average, versus **{old:.1f}%** in the old optional portrait. The tree's naturally wider foliage remains inside the camera; portrait proportions and a fuller crown cannot both be achieved by simply zooming in without cropping.

A continuous low foreground uses **{M['new_meadow']['grass_sites']:,} native grass positions** with irregular overlap around the finite garden. It replaces no original scenery or source material. Only the two new portrait layers see the new foreground. With the same new camera and source frame, the before/after proof isolates this change from the camera framing.

## Open it in Blender

- **Maple | Where the Wing Fell · origin**, **MO** camera with **Maple portrait · wing to first fork**.
- **Maple | Between the Lobes**, **MC** camera with **Maple portrait · first fork to crown**.
- Use **390 × 844** and the matching opt-in layer. The previous PL, PO, B, F, close cameras, landscape and **3,287-frame Maple | One continuous life** timeline are still available. No default camera or viewport switch is imposed.
- Logged proof and the exact wire, foliage, bark, season and scene controls remain embedded. Source includes the measured native pose envelopes and the script for the optional cameras and foreground.

## Native review

- [From the wing to the grown crown](Maple-In-the-Same-Clearing.mp4) · {F['portrait']['duration']:.2f}s, {F['portrait']['distinct_source_images']} distinct native renders of the original maple, including consecutive inherited movement and a bracket of the original autumn leaf drop.
- [Mature crown through the seasons](Maple-Crown-through-the-Seasons.mp4) · {F['steady_native_weather']['duration']:.2f}s, {F['steady_native_weather']['frames']} sampled source frames across four short consecutive cuts under the same camera.
- [Growing in the clearing](Maple-In-the-Same-Clearing.png) · [Four seasons in one frame](Maple-Seasons-in-the-Same-Frame.png) · [Matched inset and foreground](Maple-Without-the-Seam.png) · [Before/after portrait](Maple-Reading-the-Same-Tree.png).

Reopened in Blender 4.3.2. **{n:,} inherited meshes** retain their stored identity, associated tested shape keys and calendar. **{Q['original_tissue_points_compared']:,} evaluated native positions** across **{Q['native_tissue_sampled_date_pairs']} sampled dates** match the exact prior source, including the slower shoots. The adult camera curves are held through **{Q['locked_pose_count']}** frames, and the retained native landscape and macro controls are pixel-identical. See [readback](checks/native-readback.json), [lineage](checks/identity.json) and [matched photographs](checks/matched-optics.json) and [consecutive image checks](checks/native-image-motion.json).

This is a native portrait and meadow improvement. Growth and any visible movement are original authored motion, not a new aerodynamic solver or field measurement. Some original intervals can be quite still; the numeric readback records them instead of inventing a gust. Very fine margins can still depend on individual leaves in unsampled poses. The clips sample the original timeline, with held age views and consecutive close intervals; they are not live-device captures, an app release or a claim that the tree is finished.

Predecessor: [Maple | Finding the Crown on GitHub main](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/ef44100bcd7681b77e40f706c633e65c95b27236), exact editable SHA-256 `558748645441a06b3c8c50cb5750050656d5b76f3ef290146d06c38f43ca7eec`. The **{A['bytes']:,} byte** new archive master preserves that editable's original objects and animation, with the new native additions separate. [Archive manifest](SHA256SUMS).
""")
