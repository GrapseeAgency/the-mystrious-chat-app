# Reproduce the four paced juvenile internodes

Start with the exact **Spring Takes Hold** Blender master on [Anuxeve main `3a8b4d0f507aa813e59c6046794786f4f77bb4b6`](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/3a8b4d0f507aa813e59c6046794786f4f77bb4b6), SHA-256 `92a269d50c96621facfee3eddddbde783f0dd68fd03c5ec48f97768a24c45a57`, Git blob `c1207e91b44fd0d2ecbc61c943debf754266b1bc`. Keep the original closed to writes. Use Blender 4.3.2 and Python with NumPy and zstandard 0.25.0 / libzstd 1.5.7; optional paired camera proofs also use Pillow and Cycles with OpenImageDenoise. Create a clean work directory.

```sh
native() { blender -b -t 4 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
parent=/path/to/Maple-Spring-Takes-Hold.blend
native "$parent" survey_juvenile.py work/survey.json
native "$parent" in_its_own_time.py work/survey.json work/new-native.blend work/authored.json
python3 Source/archive_wide.py work/new-native.blend work/Maple-In-Its-Own-Time.blend work/checks/archive.json 17 40
python3 Source/validate_portable.py work/Maple-In-Its-Own-Time.blend work/checks/archive.json
native work/Maple-In-Its-Own-Time.blend check_juvenile.py work/native-juvenile.json
native work/Maple-In-Its-Own-Time.blend lifecycle_readback.py work/lifecycle-readback.json
native "$parent" fingerprint_juvenile.py work/fingerprint-before.json
native work/Maple-In-Its-Own-Time.blend fingerprint_juvenile.py work/fingerprint-after.json
python3 Source/compare_juvenile_lineage.py work/fingerprint-before.json work/fingerprint-after.json work/unchanged-lineage.json
```

Create the local `work` and `work/checks` directories before these commands. The lifecycle script expects a sibling `checks/archive.json` specifying the portable editable SHA. Only the saved archive should be used for exact original comparisons. No source handler or app code is needed. The matched stills use `preview_juvenile.py before|after close|phone|both preview-directory work/native-juvenile.json`; fixed phone and proof-only close lens values must match before and after. Review images are not included in this source package.
