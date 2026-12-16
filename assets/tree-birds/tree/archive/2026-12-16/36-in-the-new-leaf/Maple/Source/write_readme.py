from pathlib import Path
import json,sys
P=Path(sys.argv[1]);E=json.loads((P/'checks/native-opening-age.json').read_text());M=json.loads((P/'checks/matched-review.json').read_text())
print('sha:',E['exact_master_sha256'])
(P/'README.md').write_text(f"""# Maple | In the New Leaf

Look closely at the seedling’s first divided leaves. They now have the same thin copper flush that appears later on the adult branch. Older blades turn green while a new one nearby is still fresh. Each gets its own clock from its original visible opening, so the little maple and the mature crown no longer use different rules for their first palmate leaves.

The mature material already did this well. The seedling’s ten palmate leaves are direct Blender objects, not instances driven by the mature point calendar. Their borrowed material previously never received the local age it expected, so they first appeared in their older green. This pass reconnects only that existing color response. It does not tint the two cotyledons or the earlier triangular true pair, which keep their own material and scale. The earlier annual colors and wind are unchanged; the ten leaves return to their exact old pigment before the existing origin-to-established handoff. This look is an authored interpretation for this modeled maple, not a claim that all Japanese maple genotypes flush this color.

## Native evidence

- Same visible geometry and existing movement for the ten original leaves at **{E['sampled_origin_visible_positions']}** native leaf/date observations. Same sampled maturity form and flights, with **{E['sampled_original_established_instances']:,}** matching native leaf and litter instance transforms across five established-tree dates.
- Same **{E['camera_count']}** registered camera objects and original editable sequence strips. The selected phone handoff is pixel-identical. The two close views and the seedling phone view use matched optical settings. Mature wind and seasons are preserved by native geometry and transform checks; this pass does not claim a new mature optical capture. The visual reviews are kept separately, not as repository assets.
- The origin has a near-unfolding read around frames **116** and **132**, and the existing **MO** phone composition shows the same seedling before and at its settled handoff. The optional **MC** phone view still reads the full growing crown. This is editable Blender, not a runtime or device capture.

The relationship between pigments and seasonal leaf stage is supported by [measurements of selected Acer palmatum genotypes](https://doi.org/10.1186/s12870-022-03979-x). Different genotypes can show different colors. For this edit the preserved mature branch, rather than a different cultivar’s reference palette, is the visual guide.

[Native age and motion audit](checks/native-opening-age.json) · [Matched optical review](checks/matched-review.json) · [Source and reproduction](Source/REPRODUCE.md) · [Manifest](SHA256SUMS)

Direct parent: [Wind at the Fork on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/c4765ba0a02db5a57d4b3e5d9914a4ea5f42e6fa), native SHA-256 `{E['exact_parent_sha256']}`. This editable is `{E['exact_master_sha256']}`; all earlier archived files remain intact.
""",encoding='utf-8')
