# Blossom | Yoshino, Ascending Seasons

Open **Yoshino-Ascending-Seasons.blend** in Blender 4.3.2. It opens at full bloom. Press Shift + Left Arrow to go to frame 1, then Space to play. The 760-frame native timeline runs for 31.67 seconds at 24 fps. Use F12 for Cycles materials. The file needs no external library, script auto-execution or add-on. Scrubbing a dense canopy may be faster than playing it in real time.

- **Yoshino-Profile-Fit.pdf** compares the same tree and camera in three full-profile layouts. **Portraits/** holds the original Cycles images without guides.
- **Yoshino-Motion.mp4** follows the young tree until it reaches full height. It is a time-compressed proof: 254 individual Cycles renders, one every three native frames, at 20 fps and 280 × 584. No frame blending or generated in-betweens. Preview sampling is lighter than the saved render settings; fine twigs look softer in the movie.
- **Profile-readback.json** records the saved-file geometry and projection checks. **SHA256SUMS** identifies the files in this package.

## Scrub the life of the tree

| Native frame | What changes |
| ---: | --- |
| 1, 37, 111 | Young graft, first forks, young canopy |
| 195, 222, 373 | Early flowering, expanding scaffold, mature wood |
| 385, 409, 440 | Rest, bud break, full bloom |
| 461, 481, 514 | Petal drift, opening blades, green canopy |
| 557, 580, 598 | Turning leaves, gold canopy, shedding |
| 625, 645, 681 | Bare wood, swelling buds, returning bloom |
| 703, 727, 760 | New petal fall, unfolding leaves, new green canopy |

## Edit the native scene

The active **Yoshino • full profile** camera stays still for every age. Its 10.94 m vertical orthographic span means portrait widths reveal more or less background, not a different tree. To see young growth up close, use **Follow the young crown** instead. The original source-study camera is retained for detail only.

The revised leader reaches 6.78 m. The original root flare stays at ground level. Internodes above the graft follow a new curving line, with a thicker shaft and broader branch collars. Each of the eight main arms carries its own subtree and organ sites through a rigid turn. Flowers and leaves keep their size. Seasonal timing varies across sites. Detached material descends with a sheltered drift, and dormant branches bloom again after winter.

- **01 Woody organs** retains the 1,503 source wood identities and sampled shape keys. Adjust station coordinates for growth, or edit the guide heights and eight branch turns in **Source/continue_yoshino.py** to rebuild from the preceding project.
- **02–05** include the scion, spurs, buds, flowers, leaves and loose petals. The Spreadsheet exposes carrier attributes including *parent_index*, *microclimate*, *natural_roll*, *size_m* and *first_frame*. Scene property *source_wood_ids* maps each parent index to a source limb. Site transforms are baked through growth; if you reshape a branch by hand, move its attached carriers too.
- **90** contains instanced organ templates. Enable this collection in the viewport to edit them, but leave it disabled in renders. To isolate the tree, hide **80** in renders and enable Film → Transparent. For a denoiser-equipped build use official Blender 4.3.2.

## Scope of the checks

The layouts are full-profile art studies, not live screens. The older 168-high canvases in Android MirrorProfile.kt and iOS ProfileView.swift are not the target. The illustrative layout reserves 10% of height for a header, 11% for actions, and 12 px on each side. At 40 stages across the story, all three profiles retained at least 7.89 px beyond those reserves. The peak-bloom bounding height is 73.9% of the screen. The projection check includes the evaluated branches, organ instance boxes, grass and falling material. It excludes the studio floor. These are conservative bounds, not a measurement of visible pixels.

The mature body rises to 7.57 m of source wood, plus fine spurs and seasonal organ geometry. Its peak-bloom bounding height above the ground is 7.80 m. Frames 440 and 681 each evaluate to 19,824 flower clusters with 58,537 mesh flowers. Winter frame 625 has neither open blossoms nor blades. Frame 760 carries 35,521 new blades. Those figures count instanced templates, not unobscured organs in a photograph.

The project reopened in Blender 4.3.2 with auto-execution disabled. All 1,503 original wood objects retained their identities and unit scales. The active ID sets matched the source at all 32 growth stages. The included **Source/wood-stations.json** holds SHA-256 digests of sorted, newline-separated source member names for that comparison.

The wood check found no flagged gap above 0.01 mm across 219,000 direct parent checks, sampled on every integer frame 1–373. It tests for contact, a shared seam or embedding. Point-collapsed future branches below 0.01 mm are inactive. The early scion was also checked against the trunk through frame 73. The nearest-surface normal check is a heuristic. It does not establish watertight unions, every subframe or freedom from all twig, blossom and leaf collisions. Blossom release begins at clusters rather than simulating every petal. Growth and seasons are authored, not a calibrated biological forecast. This package does not install a mobile renderer or change app code.

## Source and optional reproduction

The preceding **Yoshino-One-Life.blend** was preserved separately. It derives from GrapseeAgency/the-mystrious-chat-app, commit **cf183ac9dfa7dafa67983e1ce06a2c3799b121d6**, under *assets/tree-birds/tree/sakura/lifecycle*. The continuation script checks the prior file against SHA-256 **b41a7dcc5c8b452e6f9823dd62f3b469d225fbc24fbf2ebe0cf35f897fcdbfb1** and refuses to save over that input. This new version changes wood coordinates by design. Neither the prior project nor any script is required to use the new native file.

For an optional rebuild, work in a fresh directory with the Source folder and that exact prior file. The audit and render commands can also run directly against a copy of the supplied new project. They write beside it. Use an empty frames folder for the movie.

    blender -b Yoshino-One-Life.blend --disable-autoexec -t 2 --python-exit-code 7 -P Source/continue_yoshino.py -- Yoshino-Ascending-Seasons.blend
    blender -b Yoshino-Ascending-Seasons.blend --disable-autoexec -t 2 --python-exit-code 7 -P Source/audit.py
    blender -b Yoshino-Ascending-Seasons.blend --disable-autoexec -t 2 --python-exit-code 7 -P Source/portraits.py
    blender -b Yoshino-Ascending-Seasons.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/motion.py -- frames
    ffmpeg -framerate 20 -i frames/%04d.png -vf setsar=1 -c:v libx264 -crf 16 -pix_fmt yuv420p -threads 2 -movflags +faststart Yoshino-Motion.mp4
