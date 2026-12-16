from pathlib import Path
import json
R=Path(__file__).resolve().parent.parent
see=lambda n:json.loads((R/'checks'/(n+'.json')).read_text())
A=see('archive');C=see('authored');N=see('native-flight');I=see('identity');D=see('old-and-new-schedule');V=see('films');P=see('native-matched-photos')
assert I['identical']and N['output_sha256']==I['output_sha256']==A['archive_sha256']
n=sum(x['count']for x in I['current']['collections'].values())
k=D['windows']['2950'];t,whole=k['peak_baseline'];y,quiet=k['peak_candidate']
red=100*(1.-quiet/whole)
extra=R/'checks'/'native-flight-intact-lateral-fans.json'
lateral=''
if extra.exists():
 L=json.loads(extra.read_text());assert L['output_sha256']==N['output_sha256'] and L['parent_sha256']==N['parent_sha256']
 g,=L['groups'];y0=next(j for j in g['sampled_native_timeline'] if j['frame']==2798)
 lateral=(f" The earlier autumn also verifies {L['original_natively_sampled_station_frame_observations']:,} observations on the still-active sheltered branches. At native frame 2798, the sample's eligible in-air count is {y0['airborne_old']} before and {y0['airborne_new']} after. [Earlier adult branch proof](checks/native-flight-intact-lateral-fans.json).")
(R/'README.md').write_text(f"""# Maple | A Quieter Fall

The original Japanese maple’s adult autumn no longer holds so many leaves in the same red curtain. Low leaves have less air to cross. Higher leaves keep a longer turn. Each blade still reaches its own existing landing place on the same date; the moss, litter and winter are not reset. The closer shots show the original movement near the ground, not a fade or a second tree.

The seasonal control changes **flight progression only** for the existing adult canopy from native source frame {C['adult_flight_begins_at_frame']}. It reads each leaf’s retained model-space span from its original attachment region down toward its own landing. The calibration is an artistic model of variable descent, not a field measurement or a fluid solver. Where a trip takes less time, the blade leaves a little later so its original ground handoff, litter and settled positions remain. The existing flutter/rotation and wood motion still drive their original shapes.

The source timing model’s final-autumn peak changes from **{whole:,} to {quiet:,}** concurrent eligible flights (about **{red:.1f}%** lower; those peaks occur on different native frames, {t} and {y}). This is a count of original leaf-site timing records, not a mask count of pixels. The three mature autumns use the same bounded rule. Sprouting, the slow young shoots, the canopy and its material calendar, locked phone framing, regular landscape view, dormant buds, flowers and wing seeds remain from the previous editable.

## Native review

- [A Quieter Fall](Maple-A-Quieter-Fall.mp4): **{V['portrait']['duration']:.2f}s** from wing and young tree to the repeated mature autumns, quiet winter and return. Native photographs of held age stations and twelve un-interpolated consecutive fall poses.
- [At the Leaf Bed](Maple-At-the-Leaf-Bed.mp4): **{V['close']['duration']:.2f}s** of the same lower view, with twelve consecutive native frames.
- [Matched portrait](Maple-A-Quieter-Fall.png) · [Matched close-up](Maple-Same-Leaf-Bed.png) · [The same tree from wing to next leaf](Maple-From-Wing-to-Next-Leaf.png).

**Reopened Blender verification.** The archive retains **{n:,} inherited meshes** and **{N['exact_cameras']}** original native camera registrations, including the two optional portrait cameras. A dependency-light native readback evaluates the exact stored old and new node graphs on **{N['original_natively_sampled_station_frame_observations']:,} sampled original leaf-site poses**, with a largest old/new position difference of **{N['max_unchanged_or_outside_flight_delta_mm']:.6f} mm** where neither leaf is mid-flight. Near their original arrival clocks, the sampled leaf endpoints match to **{N['max_native_arrival_delta_mm']:.6f} mm**. The complete old ground-litter graph, its touch locations and original age tracks are unchanged. Same-camera rendered differences are documented separately; the pre-autumn, settled winter and returning spring controls are pixel-identical in the sample.{lateral}

The full timeline and default editable views remain. Use **MC** with **Maple portrait · first fork to crown** at **390 × 844** to see the earlier published portrait without changing its lens or the actual tree. The temporary low proof lens is not a replacement camera in the master. Wind is inherited authored motion and flight timing is illustrative. An experimental study of nonuniform flutter and tumbling is useful physical context, but does not calibrate these Japanese maple animations ([Andersen et al., Journal of Fluid Mechanics](https://doi.org/10.1017/S0022112005005847)). This is a native Blender chapter, not a live app or a claim of full biological completion.

- [Timing counts](checks/old-and-new-schedule.json) · [Exact native field readback](checks/native-flight.json) · [Recorded original optics and leaf stages](checks/authored.json) · [Native matched images](checks/native-matched-photos.json) · [Lineage](checks/identity.json).

Direct predecessor: [Maple | In the Same Clearing on GitHub main](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/37b14f849f64bb164f95baa200b21bbce972e0bd), exact editable SHA-256 `73aa1ea3367459f4d8f8e1760c53c0b799ac7b00475172cbe8b2b0eb39abf6b8`. The additive Blender master is **{A['bytes']:,} bytes**. [Manifest](SHA256SUMS).
""",encoding='utf-8')
