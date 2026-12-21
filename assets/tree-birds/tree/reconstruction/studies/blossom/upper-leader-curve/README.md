# Yoshino R11: upper leader curve

This additive source edit softens the bend between two upper rings of the
original editable juvenile scion, without straightening the whole shoot. It
stores 22 replacement point coordinates for the existing topology. It does not
move the terminal tip, the lower three rings, the trunk, or the held collar.
The existing cross-section shape and original bark-transition/fibre fields are
retained; this is not a remesh or a shader change.

On the exact stored mesh, the sum of squared changes in the centerline segment
slopes fell from 0.20127 to 0.17121 (14.9%), with a maximum point displacement
of 0.000700 scene units. These are geometric measurements, not visual scores.
The separate tests against the actual trunk and original collar preserve every
counted strict transverse crossing and both triangulations' hit parameters in
both directions. The edit does not touch any scored donor-side scion face.

Use the exact published R11 Profile master at commit
`c1730ce0712c385bc1778e29a13493690ae19f9a` (SHA in the JSON) and the original
first-leader audit beside this study:
```sh
python build_upper_leader_delta.py /path/to/R11-Profile.blend ../first-leader-cortex/audit_first_leader.py
```
The generator reads the original file, processes the original editable cages
and prints the exact JSON delta. The JSON was reproduced byte-for-byte. Before
trying it on a separate editable copy, confirm the exact source point hash and
review the full authored scion attachment and modifier context. No native
pose, visibility, motion, beauty, whole-tree, or app behavior is certified.
The held collar remains unedited.
