# Reproducing the Blender checks

This folder is a continuation editor for the exact Noda master. The **model**
itself opens and plays without any of these scripts. The matched input files
below are in `GrapseeAgency/the-mystrious-chat-app` under
`assets/tree-birds/tree/archive/2026-12-13` at commit
`3fa80e41baf05438e63d9dae99458c1aba51af5e`:

- `07-species-realism/Wisteria/Wisteria-Noda.blend`, required for the edit.
- `07-species-realism/Wisteria/verified.json`, required only to compare against the original geometry report.
- `04-grass-front/Anuxeve-Verge-Front.blend`, optional, only for the profile proof. Git blob `9d33896791465a62e33287bb47701fbc4ff0a6ce`.

Run from the package root with Blender 4.3.2 and FFmpeg on PATH. The optional
print study uses Python 3, Pillow, ReportLab and the Playfair Display and Open Sans
TrueType fonts. Set FONT_ROOT to the directory containing the font paths given in
folio.py. Python 3 with NumPy and Pillow is needed to check the encoded movie.

```bash
bash source/reproduce.sh /path/to/Wisteria-Noda.blend /path/to/Anuxeve-Verge-Front.blend
cd Kasane-reproduction
python3 source/compare.py /path/to/Noda/verified.json
```

To inspect the delivered file without rerendering or editing, open the .blend
with auto-execution off. To rerun the two measurements alone in a copy:

```bash
blender -t 2 -b --disable-autoexec Wisteria-Kasane.blend --python-exit-code 1 -P source/audit.py
blender -t 2 -b --disable-autoexec Wisteria-Kasane.blend --python-exit-code 1 -P source/gauge.py
```

## What is measured

`verified.json` records projected geometry extents in 98 poses with four
cameras. It also counts objects that cross nominal profile text rectangles;
falling leaves, seed pods and petals are not filtered out. No phone or browser
claim is implied. `primary-growth.csv` evaluates the shape-key weights at all
527 integer frames up to the collar switch. It measures twice the mean radius
on a transverse 24-vertex loop, excluding twining stems. Each overlapping
evaluated-mesh sample must agree to 0.0011 mm. The resulting increments are
positive between poses, from 0.02631 to 0.59341 mm per compressed frame; they
do not represent a growth rate in nature.

`lineage.json` compares the 26 shared post-training poses against Noda’s own
geometry report. Every pair retains the same visible collection counts.
The largest profile edge difference in those samples is 1.12 pixels or less
at 752 × 1483. Noda 438 versus Kasane 726 both measure 5.4219 m high and
2.9695 m wide in the simulated scene. Differences around the transition are
expected: this is a framing and counts comparison, not pixel equality.

## Native render proof

The motion proof is a sampled time-lapse at 16 fps. Frames 1–525 are sampled
every fourth Blender frame, then every ninth starting at 531. The short review
stops at 810 (after flowering) and omits the optional ground proof. The longer
review runs through 1089 (second spring). Check clip_verified.json for the
included movie's exact endpoint. Set SHORT_PROOF=1 for the shorter version. Camera 25 starts close to the
cutting, pulls back and then matches the steady main lens at frame 397.
No still-image tween, synthetic morph, browser proxy, or old movie is used.
The full 30 fps animation remains on the timeline through 1092. For fine
detail, use the PNGs or .blend, not the 360 × 640 motion proxy.

The proof renderers remove dormant geometry only in unsaved, single-use
processes. The profile and grass use the same placement, camera and reference
screen layout as Noda. They are included only for this rendering, not packaged
as a live UI or changes to the ground source.
