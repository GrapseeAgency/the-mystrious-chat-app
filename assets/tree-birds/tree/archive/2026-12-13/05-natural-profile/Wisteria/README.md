# Anuxeve | Wisteria floribunda, trained overhang

Open the separately supplied **Wisteria-Fuji.blend** in Blender 4.3.2. Scrub the 804-frame animation directly; no Python, external textures or ground file are needed to play or edit it. The scene opens in peak flower at 438. See GUIDE.md for the edit controls, cameras and seasonal markers.

## Continuity

Source: GrapseeAgency/the-mystrious-chat-app, main archive snapshot 48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad, under assets/tree-birds/tree/archive/2026-12-13/02-portrait-refinements/Wisteria. Input: Wisteria-High-Standard.blend, Git blob a8fbe811984b0ddcb1c0738801bc329908de7974, SHA-256 972ae06ad7cc8d996b1c4dde89ba35ca8f7578f98ed3f0430ec5a6bfcc207085.

The upper cane follows a new path built on the previous leader’s growth keys. Six rotations train its existing branches over a clear column, correcting the angle of the hanging organs for gravity. Secondary climbing stems and raised cords start at the old wood and develop their own growth tips. Compound leaves flex from their petioles. Each main hanging raceme keeps the earlier individual flower and bud keys. A subset of fading upper petals now separates before the last flowers close. The plant winters, then flowers again.

## Proofs

The profile uses the content bounds of the supplied 941 × 1672 reference: 752 × 1483 with the status bar and lower controls included. The planting position is 86.6% across from the left. The proof temporarily appends the independently authored grass-front Verge, uniformly scales it to the display width and aligns its collar. Labels, avatar and controls are illustrative Blender geometry, not an operating app or a copied image. The plant itself is shown in the same pose in the studio, detail and zoomed-out views. No screenshot, profile objects or ground mesh are required in the plant master.

The earlier High Standard file is separate. To reproduce the changes, use a fresh working directory so you cannot overwrite later work. The make command checks the prior master’s SHA-256 before modifying it in memory and writing **Wisteria-Fuji.blend** in this directory. The remaining scripts read the new master, not the old one.

    bash make /path/to/Wisteria-High-Standard.blend
    bash run audit.py
    export GROUND=/path/to/Anuxeve-Verge-Front.blend
    bash proof
    bash film
    python3 folio.py

Commands target Bash, official Blender 4.3.2 with Cycles CPU and OIDN, FFmpeg/ffprobe with x264 and Python 3 with Pillow, NumPy and ReportLab. Font paths in context.py and folio.py are configurable for Liberation Sans, Playfair Display and Open Sans. The ground is required only for Fuji-Profile.png. Its SHA-256 is 741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476.

The clip is an accelerated motion study of the actual Blender scene. The geometry, fixed view and timing keys are unchanged; a temporary soft wrap light replaces expensive bounced lighting. It samples native frames 1, 4, …, 802 at 18 fps rather than blending or warping still images. For full quality, render frames 1–804 at the native 30 fps in the master instead.

## Verification limits

verified.json measures evaluated, above-ground vertex bounds at 75 selected poses, three fixed views each. Insets use fractions of width/height in left, top, right, bottom order. It also checks the retained 3,103 V10 identities and archived objects, camera scale and visibility of parents. This is not a continuous collision test. clip_verified.json probes and decodes the MP4 and measures approximate foreground margins against the studio sweep. The seasons condense years of training into an authored sequence. This is neither a horticultural simulation nor a tested native Android/iOS implementation.

For the profile and close-ups, the proof launcher sets COMPACT=1. This removes the hidden V10 archive and non-rendering dormant meshes only from a temporary Blender process at frame 438, freeing room for the Verge. It does not save the reduced scene. The studio view, small check, motion and saved-geometry audit all use the intact plant scene.
