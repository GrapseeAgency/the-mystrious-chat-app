from pathlib import Path
import json
R=Path(__file__).resolve().parent.parent
def J(k):return json.loads((R/'checks'/(k+'.json')).read_text())
a=J('archive');v=J('native-readback');c=J('identity');m=J('films');V=v['summary'];x=J('matched-grounds')
assert a['archive_sha256']==v['master_sha256']==c['output_sha256'] and c['identical']
num=sum(q['count']for q in c['current']['collections'].values())
rows=f"""# Maple | Still Under the Sky

The same Japanese maple, seen from the wing at ground level to the full mature crown. The new release keeps the earlier editable growth and seasonal life, from the first shoot through winter branching, returning foliage, flowers and wings. It makes the small scene at the beginning feel as if it belongs in the same clearing and makes the mature form visible on a phone without stretching the tree.

**New in the origin scene:** A low patch of moss and the nearby litter blend into the actual grasses of the established clearing. The older environment does not turn on in a single cut. A gentle, shared breeze bends the growing stem and its attached leaves rather than shaking separate pieces. The motion is nearly still at the collar, has no effect below ground, and reaches exactly zero before the handoff to the original tree. The below-ground view is still a separately marked explanation. This is a hand-keyed and procedural native study, not measured weather or a plant-physics solver.

**New in portrait:** The optional whole-crown phone lens moves back as the tree actually grows. The mature lens then remains fixed through autumn, winter, and the return of foliage so apparent growth is not made by a seasonal zoom. The native tree stays naturally wider than it is tall; the original closer phone framing is still there when a crop is preferable. These are 390 × 844 Blender views, not app screens or an app change.

## Open the editable

- **Maple | Where the Wing Fell · origin**, 1–168. Use the existing **OA** macro camera for the wing, seed leaves, first true leaves, and entering the clearing. **OC** plus the *Explanatory section* view layer shows the root below the surface. New **PO** is the origin's phone portrait.
- **Maple | Between the Lobes**, 1–3120. Use **F** to follow the established life or the original **B** for its fixed phone crop. New **PL** shows the full growing outline in portrait. The new PO camera at origin frame 168 exactly matches the new PL camera at established frame 1. For PL or PO, enable the matching Whole maple portrait or Whole origin portrait layer and set the render to 390 × 844. The opt-in layer adds a low floor behind the finite studio ground; it does not change the original view layers. Then render; the published file keeps the parent scenes’ default render sizes and original active cameras.
- The source helpers, proof coordinates, and render ledgers are included. The editable is local and self-contained; no external textures or auto-run script is needed.

## Review

- [From the wing through the mature seasons](Maple-Still-Under-the-Sky.mp4), {m['clearing']['duration']:.2f} seconds, {m['clearing']['distinct_source_images']} distinct native poses, including twelve newly rendered wind samples. The mature landscape cutaways are checksum-matched witnesses from the exact published parent scene; the spring flowers and attached wings are easier to see in those native macro cuts than in the fixed whole-crown portrait.
- [The whole crown in portrait](Maple-The-Whole-Crown.mp4), {m['portrait']['duration']:.2f} seconds; {m['portrait']['distinct_source_images']} native portrait holds. The summer view uses its inspected native 290 × 628 sample, fitted to the 390 × 844 presentation; the source image is preserved in Proof.
- [The early clearing](Maple-Still-Under-the-Sky.png) · [The same ground, before and now](Maple-The-Same-Ground.png) · [From wing to crown](Maple-From-Wing-to-Crown.png) · [The whole crown through the seasons](Maple-The-Whole-Crown.png).

## Verification and limitations

Reopened in Blender 4.3.2. The identity audit matched **{num:,} inherited base meshes**, the established leaf/flower/extension shape keys, the original calendar and the signed camera registrations. The origin air and portrait study added no edits to that underlying geometry. The native motion audit evaluated **{V['air_position_checks']:,} surface positions** in **{V['air_frames']} frames** from the **{V['air_actor_ids']}** original above-ground actors. Across **{V['retained_attachment_samples']}** sampled near-seat observations, the test compares against the retained baseline gap, not a claim that every leaf is collision-free. The largest sampled breeze displacement is **{V['max_air_movement_mm']:.2f} mm** in model space. The profile checked **{V['portrait_sample_count']}** sampled age or season poses and confirmed the exact phone handoff and fixed mature lens. Four matched pairs use the same native camera, time and render settings. Very close foreground grass still shows individual polygonal blade edges in the raw intermediate portrait. Neither the full asset nor its biological timing is presented as field measurement or a live implementation.

Source: `GrapseeAgency/the-mystrious-chat-app` main at `5313ca8908f43dd1234eb72d6b57fb9dc64ae2e7`, `25-seed-to-shoot/Maple/Maple-Where-the-Wing-Fell.blend`, SHA-256 `{v['parent']}`. The new editable is **{a['bytes']:,} bytes** and completely lossless relative to its authored Blender save. See [SHA256SUMS](SHA256SUMS), the [native readback](checks/native-readback.json), [identity comparison](checks/identity.json), [mature witness provenance](checks/inherited-mature-witnesses.json), and [matched ground ledgers](checks/matched-grounds.json) and [summer portrait provenance](checks/retained-summer-native.json).

The inherited seedling order follows the [Kanagawa Prefecture field guide to broadleaf seedlings, Japanese maple](https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=82). The common-space deformation uses native [Blender 4.3 object transforms](https://docs.blender.org/manual/en/4.3/modeling/geometry_nodes/input/scene/object_info.html).
"""
(R/'README.md').write_text(rows)
