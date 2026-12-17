# Native reproduction

Start from the exact **Staying with the Moss** master on Anuxeve main at [`2e15fa0829b5780c6c5b1332a5451a6c7e909bb5`](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/2e15fa0829b5780c6c5b1332a5451a6c7e909bb5), tagged `tree-maple-40-staying-with-the-moss`, native SHA-256 `341d4004c814c45454a9a1a998afaef71274399b3852304341b6b9cabf16a32e`. Use Blender 4.3.2 and Python 3 with NumPy and zstandard. Preview uses OpenImageDenoise and Pillow; both matched views are separate visual review files, not assets in this release.

```bash
native() { blender -b -t 6 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
mkdir -p work
parent=/path/to/Maple-Staying-with-the-Moss.blend
master=Maple-Held-by-the-Fork.blend
native "$parent" bare_calendar.py work/bare.json
native "$parent" held_by_the_fork.py work/working.blend work/bare.json work/authored.json
python3 Source/archive_wide.py work/working.blend "$master" work/archive.json 17 40
python3 Source/validate_portable.py "$master" work/archive.json
native "$master" native_winter_check.py work/native.json
native "$parent" lineage_moss.py work/lineage-parent.json
native "$master" lineage_moss.py work/lineage-result.json
for optic in close phone;do
  native "$parent" preview_winter.py before "$optic" work/before work/native.json
  native "$master" preview_winter.py after "$optic" work/after work/native.json
done
python3 Source/compare_preview.py work/before work/after work/matched-optics.json work/Temporary-Comparison.png
```

The two native preview images use the same optics for each pair. The portrait is the stock **MC** camera; the closer proof lens points at a recorded real vertex on the same twig before the new movement. The closer lens is never saved to the editable. The quiet reference that native verification uses is a temporary copy of the same cage with only the three new envelopes muted. No prior clip, seasons, or camera is re-authored.
