# Light at the Lateral: original shade clocks, not a new tint

Original Maple R10 at c18a4c6a02b887535bb15e695cc252eaa9f68a58 contains
2,889 native source wood axes and 492 distinct authored shoots in
`17 | Laterals in the light`. The all-axis native metadata survey found
one shared 157-node Cortex material with its original copper-to-silver
curve, pore normals, colour routes, growth clocks, and optional weathering.
Repainting or layering a new age tint on top was rejected.

The exact R10 branch survey found two missing base mesh fields on all 492
laterals: `bark_birth` feeds Cortex's native age subtraction and
`bark_light` feeds its sunlight tint mix. These laterals already carry
their authored `summer_age`, an original parent wood key and the real
attachment ring. In the existing shader, an absent Geometry Attribute
falls back to zero; see the [Blender Attribute node manual](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/attribute.html).
The R11 repair uses the original material, no new graph: retain the
existing lateral age, encode it with the native Cortex field convention
after validating old donors, and carry only the original parent ring's
sampled light into each lateral root. It is native art continuity, not an
inferred sun position, cultivar, ecological model or physical age.

The first exact preflight correctly rejected a raw-frame comparison
without editing anything. Its measured median discrepancy was +100.0000011
frames, so the follow-up verifies the native +100 encoding against every
original donor before proceeding. Optional `outer_grain`, `grey_branch`
and `old_arm` fields are not filled speculatively. No geometry, mesh
deformation, material sockets, leaves, birds, fruit, cameras, other tree
species, or Profile feature flags are affected.

Botanical references: [Virginia Tech Dendrology's Acer palmatum fact
sheet](https://dendro.cnre.vt.edu/DENDROLOGY/SYLLABUS/factsheet.cfm?ID=272)
and [NC State Extension's living plant entry](https://plants.ces.ncsu.edu/plants/acer-palmatum/)
support the species' muted mature bark and variable slender green or
reddish shoots. The source scene already implements those cues.
