# Hibiki | The same vine, another spring

[Editable Blender scene](Wisteria-Hibiki.blend) · [Short native review film](Hibiki-Three-Turns.mp4) · [Cameras and source](source/REPRODUCTION.md)

The same [Japanese wisteria from Clasp](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3b4da809796da1c7e155734aaeae08d10cba4a00/assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Wisteria). The cutting becomes a slender cane, then a trained climber. In the established crown, flowers hang in spring, the leaves turn, pods open, and the bare canes carry the next buds.

| Spring | Autumn | Winter |
|:---:|:---:|:---:|
| [![Wisteria flowering above the portrait](Hibiki-Profile.png)](Hibiki-Profile.png) | [![Gold in the same crown](Hibiki-Autumn-Profile.png)](Hibiki-Autumn-Profile.png) | [![The trained bare stems and dry valves](Hibiki-Winter-Profile.png)](Hibiki-Winter-Profile.png) |

## One plant, two editable views

* The **plant** scene has the original 1,092 frames. See the [small cutting](Hibiki-Cutting.png), [young cane](Hibiki-Slender.png), [older bark](Hibiki-Hardening.png), [flowers](Hibiki-Flowers.png), [summer leaf](Hibiki-Blade.png), [the same leaf turning](Hibiki-Margin.png), [pod opening](Hibiki-Cast.png), and [next spring](Hibiki-Again.png).
* The **review calendar** links three editable strips to that *one* plant scene, through frame 1,815. It starts with the actual cutting and training history, then repeats the late adult season to compare how the same scaffold reads through flowering, leaves and winter. The two joins are between matched spring stages. This is a linked re-take of the adult phase, not two simulated years of new growth or accumulated litter. Edit a branch in the plant scene and the same editable branch belongs to every strip.
* The **surfaces** keep their old colours and animation. The waxy summer leaf receives uneven highlights; broad reflections are still visible under the studio lighting. Autumn leaf tissue, petal edges, older wood and the green cane now get a separate roughness response from existing local tissue and age values. Compare [the summer leaf before](Clasp-Blade.png) and [now](Hibiki-Blade.png); follow [the older stem before](Clasp-Hardening.png) and [now](Hibiki-Hardening.png). This is a material study, not a new surface shape. The oldest stem changes are subtle at the comparison lens; the material values are visual controls, not measured reflectance or drought values.

The timing is not pinned to a real calendar month. The [65-year Japanese flowering phenology survey](https://www.actahort.org/books/1434/1434_44.htm) documents how flowering varies across regions and years. These proofs preserve the authored seasonal order and scale; they are not a species-wide timetable.

## What is verified

* [Lineage and comparison](hibiki-verification.json): all six native mesh/action signatures, 527 stem gauges and the full original 155-date framing records match. There are no added plants and no edits to app code. The source flower, seed and leaf mechanics remain as in Clasp.
* [Review calendar readback](calendar-readback.json): all 1,815 review positions point to the named source frames of a single editable scene. [Review frame 1,248](calendar-1248.png) is the same physical pose as [source frame 886](source-0886.png), compared in the real rendered output. Two pairs show the spring edits before and after the join: [first pair](calendar-1090.png) and [next frame](calendar-1091.png); [second pair](calendar-1451.png) and [next frame](calendar-1452.png).
* [Film validation](review-film.json): 50 actual sampled native renders of the review scene in order and 50 decoded H.264 frames. The 6.25-second film skips time between frames, pads only the bottom pixel row, and does not crop or interpolate the plant. The editable review is longer than this excerpt.
* The [lossless packing receipt](repack-check.json) ties the GitHub-sized editable to the original Blender save; decoded bytes match. The exact numbers and reproducible checks are in the package.

**Limits:** This remains a native art study. It does not create new unique seasonal growth beyond the authored 1,092 frames; the wide match cuts retain minor differences in wind and fallen litter. Existing close geometry can still meet the inner pod lining, and some late pods cross the foreground behind the labels. The phone images are mockups, not an installed app or a device test.
