# Reproduce the same native spring support

Use the exact **Maple | Held by the Fork** Blender master from `tree-maple-41-held-by-the-fork` on main [`cc33c5fe457f1102639bda72dd235e2b9e05622b`](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/cc33c5fe457f1102639bda72dd235e2b9e05622b). Its SHA-256 is `45bc4934776d60f28b9d35c9a517501a6db7dd6ee047fd58795db29a8d46fdb4` and its Git blob is `f6d3d652d7a4d6630eb04e17adbb1d1b716f4c1a`.

Use Blender 4.3.2, Python NumPy and zstandard (0.25.0, libzstd 1.5.7 for the exact transfer encoder). The initial archived master and this release should be read-only inputs; author and reproduce in a new work folder.

```sh
native() { blender -b -t 6 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
mkdir -p work
parent=/path/to/Maple-Held-by-the-Fork.blend
native "$parent" survey_spring_fast.py work/source-spring.json
native "$parent" spring_takes_hold.py work/source-spring.json work/new-working.blend work/native-authored.json
python3 Source/archive_wide.py work/new-working.blend work/checked.blend work/archive.json 17 40
python3 Source/validate_portable.py work/checked.blend work/archive.json
native "$parent" fingerprint_spring.py work/ancestor.json
native work/checked.blend fingerprint_spring.py work/descendant.json
native work/checked.blend native_spring_check.py work/native-check.json
native work/checked.blend lifecycle_readback.py work/lifecycle-readback.json
```

The authoring invocation takes the **fresh exact survey**, **new working Blend**, and **new authored receipt**. Portable frame compression preserves raw native bytes; matching a published archive by SHA still requires the exact authored input and encoder. Sampled age and seasonal readback checks both inherited camera registrations without rendering. This release carries no optical review media.
