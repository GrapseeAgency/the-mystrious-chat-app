# Paper Seasons

Three original paired illustrations for the per-conversation theme picker. Each
is an existing signed wallpaper and tint pair, not a new global wallpaper ID:

| Theme | Wallpaper | Tint | Upper and lower plates |
|---|---|---|---|
| Petal Rain | forest | rose | Blush petals and two flowering branches |
| Moon Tide | aurora | teal | A crescent and a low sail in its reflected light |
| Homeward | dusk | amber | Returning swallows above an evening treeline |

Select an illustrated theme, compare it with the current conversation, then save
or discard. Choosing the same combination manually produces the same painting.
An already-saved matching pair will also use the artwork. Changing one component
returns to ordinary room paper unless it matches another illustration. No paid
theme, contact's appearance, global preference or message content is changed.

The editable SVG master contains six named Inkscape layers. From the repository
root, run **sh assets/message-motion/paper-seasons/export.sh** with Inkscape to
export the three transparent, 1080 × 960 px sheets. The existing Android asset
and iOS resource directories both consume apps/shared/message-effects.

Each client fits the two 1080 × 480 px edges independently and leaves space for
messages in the middle. A comparison mask clips the whole scene, not a resized
thumbnail. Art is local, noninteractive and static: the actual interaction is
the existing room comparison and save flow. High contrast hides the artwork.
There is no per-frame animation loop or download.
