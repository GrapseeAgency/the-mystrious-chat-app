# Noda | Japanese wisteria

Open **Wisteria-Noda.blend** in official Blender 4.3.2. It opens at frame 438 in full flower. Scrub or play the 804-frame timeline directly. No external geometry, custom plug-ins, scripts or downloads are required for the plant. See GUIDE.md for the controls and alternate cameras.

## The same trained plant

This is a continuation of Wisteria-Fuji.blend, not a new specimen. Source: GrapseeAgency/the-mystrious-chat-app at a1aeabaf81e05645d8fa3157839e8dd11fdf00db, assets/tree-birds/tree/archive/2026-12-13/05-natural-profile/Wisteria. The original Git blob b008332d069e7ab3c76224290798b41be23fd449 has SHA-256 690d4305d687adc29a2fe6ab0ba14b726f78f1d6f9a7cf55f47517f99c8009a7.

The climbing canes keep the same root and six upper hinges. A returning shoot now grips and sags at different heights, and its shape keys follow the new contact points as the plant grows. Ten wound collars, five exposed root toes and 14 thin runners break up the smooth outline. The 84 added leaves unfold from the runner nodes, joining the prior compound leaves. Existing flower clusters open in staggered waves, from the upper blossoms to the tip. Rain shoots, leaves and hanging chains respond differently to a gust moving across the crown. The old dormant phase no longer causes foliage to refold prematurely before autumn release.

Biological references for the design: [NC State Extension](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/) on climbing geometry, leaflet count, seed pods and progression of flower opening; [Royal Horticultural Society](https://www.rhs.org.uk/plants/wisteria/growing-guide) on training Japanese wisteria as a standard and displaying the hanging sprays. Shapes, pruning history, growth rate and weather are authored, not measured plant behaviour. No external photograph was used as geometry or texture.

## Renders and verification

The fixed camera at 438 shows the complete specimen. The 752 × 1483 in-context proof retains the profile layout and grass-covered Verge. The profile controls and ground collection are appended only for that render. No screenshot is used as an image plane. It is a layout study, not a live app or device test.

The native Cycles movie uses 268 distinct poses, sampled every third frame from 1 through 802, played at 18 fps. It uses the master sun, sky and material network, three samples and CPU denoising. The actual Blender file runs at 30 fps, at a higher sample budget. No image morphs or transitions are used to simulate growth. The compressed movie is for reviewing movement; inspect the stills or master for texture detail.

verified.json records bounds of above-grade evaluated geometry for three fixed cameras. Each camera uses its own position offset and square-pixel projection; insets are left/top/right/bottom fractions. The UI check counts projected vertices entering the status, name, tabs and body text regions at selected attached-canopy poses. It deliberately does not model occlusion or all scattering leaves. It is not a continuous collision test. clip_verified.json records video decode details and a foreground approximation against the background, not an alpha measurement.

## Reproduction

Use a **fresh directory** with the included source scripts and official Blender on your PATH. The first command rebuilds the new master from the previous .blend; skip it if already using the delivered Noda file. It verifies the input hash and writes a new file named Wisteria-Noda.blend in this directory, replacing any existing file of that name.

    bash edit /path/to/Wisteria-Fuji.blend
    bash run audit.py
    export GROUND=/path/to/Anuxeve-Verge-Front.blend
    bash proof
    bash motion

The in-context render alone needs Anuxeve-Verge-Front.blend (SHA-256 741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476) and Liberation Sans. Set PROFILE_FONTS if your fonts are not under /usr/share/fonts/truetype/liberation. The proof script reduces memory only in the temporary render process by excluding the hidden archive and dormant geometry at frame 438. Playback and the saved master are unaffected. The movie export uses Bash, FFmpeg with libx264, ffprobe, Python 3, NumPy and Pillow. The optional field study uses ReportLab and local Playfair Display/Open Sans fonts.

### Checks for this revision

The saved master reopened in Blender 4.3.2 with auto-execution disabled. All 3,103 original V10 identities remain, along with the hidden original collection. All 75 sampled poses remained inside all three frames. At full flower the 5.42 m vine occupies about 87% of the profile height, with 706 visible compound leaves and 179 racemes. The stem, attached foliage and sprays stayed outside the sampled UI text boxes at 11 selected poses. Two detached petals crossed a text region at frame 456; profile controls sit in front of the artwork. This does not certify continuous per-pixel clearance in a live profile.

To recreate the optional comparison sheet after generating the PNGs and movie, point EARLIER_VIEW to the previous archive’s Fuji-Full.png and run python3 folio.py. Without this file the previous-versus-current page is omitted.
