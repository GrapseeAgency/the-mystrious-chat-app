# Maple R11: original F camera authority at frame 6

Source-only diagnostic, not a rendered result. It strengthens the original-frame guard without changing the master, the load mode, or the geometry tests.

## What changed

A Blender Scene strip can use either the scene's camera or its nested sequencer. The earlier diagnostic checked the strip type, scene name and camera name, but did not prove that the camera was the effective input. This version requires `scene_input == "CAMERA"` and verifies that the strip's scene and F camera are the same Blender objects as the original main scene and its active camera. Original name, date, cut, resolution, read-only, source-identity, topology, contact, and first-hit checks remain in force.

Read-only SDNA inspection of the exact R11 master confirmed SQ02 has type 2, flags 1, and no SEQUENCER bit (bit 30); the saved camera pointer is identical to the original scene camera pointer. See [Blender 4.3.2 scene-strip RNA](https://github.com/blender/blender/blob/v4.3.2/source/blender/makesrna/intern/rna_sequencer.cc#L2800-L2839), [flag definitions](https://github.com/blender/blender/blob/v4.3.2/source/blender/makesdna/DNA_sequence_types.h#L652-L660), and [RNA pointer comparison](https://github.com/blender/blender/blob/v4.3.2/source/blender/python/intern/bpy_rna.cc#L807-L856).

The [earlier one-shot f006 run](https://github.com/GrapseeAgency/the-mystrious-chat-app/actions/runs/50839349032) remained HOLD at `authored_context`; the exact failing check is unknown. The [adult benchmark](https://github.com/GrapseeAgency/the-mystrious-chat-app/actions/runs/50659556500/job/156319049151) used the same master and opened it via Blender CLI, rather than the f006 in-script operator. That does not establish why f006 held. This correction remains unlaunched.

## Exact dependencies

- [R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend), commit `5593abf167cb595431aa0c5a9ca3071004fd7b8c`, blob `dfd0836dffa50cb7ebb8ff1be839072fd83966c5`, 104,056,687 bytes, SHA-256 `9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1`. The master is not bundled.
- Stock signed Debian Blender 4.3.2+dfsg-2 and NumPy 1:2.2.4+ds-1. Executable SHA-256 `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`. [Exact signed runtime recipe](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r8/persistence/Dockerfile), Git blob `0a8099dcdebbd979d68df66c19e1918063b63dbf`, SHA-256 `637b46a7c1ebb402c81da2b6a7919c989ee76ff8cdcdf1a89ec62599a8242747`.
- The two included helpers are the original exact bytes at commit `a85bba38b78a0817d73895d4fe51fdc424972672`. [Native helper](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/a85bba38b78a0817d73895d4fe51fdc424972672/assets/tree-birds/tree/reconstruction/r11/maple/Study/Early-F-Wood/Source/maple_f_native.py): SHA-256 `875bbaf0eccc18ae346ce3bfa5f364fd0bebef61de44a0e3376855ba5845ebdf`. [Geometry helper](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/a85bba38b78a0817d73895d4fe51fdc424972672/assets/tree-birds/tree/reconstruction/r11/maple/Study/Early-F-Wood/Source/maple_f_witness.py): SHA-256 `537ab5aa7c76a56e36428188e8482c3e0f70b9051ea1f310c9d9f33216cb772a`. Keep both beside the diagnostic; runtime checks before import.

## Offline verification

```sh
sha256sum --check SHA256SUMS
python3 -I -B test_first_failure_offline.py maple_f006_first_failure.py
```

The standard-library test uses synthetic scenes only. It invokes neither Blender nor a network request. It includes rejects for nested sequencer input, mismatched scene identity, and a same-named but different camera.

A later separately approved native review would require an isolated, networkless host with read-only mounts for both the package and master, at least 14 GiB total and 11.5 GiB available, four CPU, an 11 GiB cgroup cap, no swap, and external monitoring (1.5 GiB host reserve, 60 s silence, 95 s native limit). The future reviewed command starts Blender factory-empty, verifies the runtime/master, then opens it without UI or scripts:

```sh
blender --background --factory-startup --disable-autoexec -t 4 \
  --python-exit-code 17 --python maple_f006_first_failure.py -- --review-approved-once PATH_TO_PINNED_MASTER
```

No automatic artifact. Review only one bounded `MAPLE_F006_DIAGNOSTIC` JSON line under schema `maple-r11-native-f006-diagnostic/2`. A hold reports only the sanitized first-failure label and a fixed exception category. A positive result requires all existing f006 evidence gates, clean exit, external resource evidence and exact before/after master hashes. Do not preserve process logs. Even a pass is only wood geometry and viewport at one original frame; it does not prove growth across dates, leaf seats, rendered continuity, or app readiness.
