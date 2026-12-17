# Native reproduction

Input is the exact **In the New Leaf** Blender master on Anuxeve main at [`8bbffe302c7ed3e1d7f0f7081fcaff34c57da3ef`](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/8bbffe302c7ed3e1d7f0f7081fcaff34c57da3ef), SHA-256 `7614a7b6cac96930cc5ae8da4d8cfc0585414b7bbdb150678ec4d920a7ee4524`. The existing editable can be opened in Blender 4.3.2 with automatic scripts disabled.

Use Bash, Blender 4.3.2 and Python 3 with NumPy/zstandard. From a fresh work folder with a copy of these files:

```bash
native() { blender -b -t 7 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
mkdir -p work checks
parent=/path/to/Maple-In-the-New-Leaf.blend
master=Maple-Staying-with-the-Moss.blend
native "$parent" staying_with_the_moss.py work/native.blend checks/authored.json
python3 Source/archive_wide.py work/native.blend "$master" checks/archive.json 17 40
python3 Source/validate_portable.py "$master" checks/archive.json
native "$master" readback_moss.py reopen checks/native-weathering.json
native "$parent" lineage_moss.py work/lineage-parent.json
native "$master" lineage_moss.py work/lineage-child.json
```

Audit poses probe the exact original and now active ground-litter branches of the reopened node graph with a dependency-light native instancing fixture. An intentionally temporary old raw save may be discarded once complete decoded equality is verified. The editable remains self-contained.
