# Yoshino R11: original weathered habitat litter

The neutral PLY contains the single original `14   /   Weathered leaf litter`
mesh from the R11 Profile scene, with 10,500 vertices and 7,200 original
quad faces in their original ordering. No leaves or terrain were created.
This is ground-habitat detail, not living Yoshino foliage.

The litter's own local transform and parent inverse are identity. Coordinates
are baked once in the authored scene basis from the original static
`Verge | placement only` parent, using its saved Z rotation, uniform scale
and Z translation. The receipt preserves the exact saved float32 inputs and
the conversion. The PLY uses little-endian float64 XYZ and unsigned 16-bit
face indices. The calculation is not a claim of Blender-evaluated transform
bit equivalence. Do not apply the parent transform a second time.

Regenerate with the exact R11 Profile master and the [pinned saved-source
reader](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/blossom/first-leader-cortex/audit_first_leader.py).
Their full SHA-256 values are enforced by the producer. The source master
remains authoritative. No soil contact, evaluated visibility or frame,
shading, canopy change, season simulation, whole-tree or app claim is made.
