# Yoshino R11: optional in-memory cork input binder

Use the [exact published editable mature scene](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5e4462a00b2f0a72773f29e8d67b6fcb3f66e1e3/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints/editable-source-scene),
the [original endpoint PLY gzip](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/46bd11f602bcb2717f8701a71c013f18f5c17d5c/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints),
and the [original bark sidecar gzip](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/07cf1b979da6f17175d26fe05c0f9b317f9017ff/assets/tree-birds/tree/reconstruction/studies/blossom/wood-scaffold-saved-endpoints/original-bark-assignments).
The script pins the saved scene bytes and both compressed and decoded inputs.

From an external script in Blender 4.3.2, call
`bind_optional_bark_fields(wood_ply_gz, bark_sidecar_gz)` after opening the
unchanged published derivative. It checks the 1,503 exact vertex/face
part joins before making an unshared temporary scene. Only the two original
point cork fields and original per-face slot and role metadata are copied.
The binder does not switch scenes, save a file, apply a material, bridge
`yd_union_wood_blend`, or claim evaluated shader or appearance parity.
No geometry or binaries are distributed here. This optional binder has not
been run in Blender.
