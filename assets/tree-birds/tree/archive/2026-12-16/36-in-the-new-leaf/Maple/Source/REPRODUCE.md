# Native reproduction

This is an additive pass from the exact **Wind at the Fork** archive on Anuxeve main at `c4765ba0a02db5a57d4b3e5d9914a4ea5f42e6fa`. Use Blender 4.3.2 with Cycles CPU and OpenImageDenoise. The full editable is already included here. The first living palmate leaves are in `Maple | Where the Wing Fell · origin`; they are not a stand-alone branch or a duplicate of the mature scene. Open the master with automatic scripts disabled; the material and feature work via native shader nodes and editable object animation properties.

To recreate in a separate working directory (Bash; system Python needs zstandard, Pillow and NumPy):

```bash
native() { blender -b -t 7 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
mkdir -p work checks
old=/path/to/Maple-Wind-at-the-Fork.blend
new=Maple-In-the-New-Leaf.blend
native "$old" in_the_new_leaf.py work/raw.blend checks/opening-keys.json .72
python3 Source/archive_wide.py work/raw.blend "$new" checks/archive.json 17 40
mkdir -p work/audits
for stage in origin crown; do
  native "$old" verify_origin_age.py "$stage" before "work/audits/before-$stage.json"
  native "$new" verify_origin_age.py "$stage" after "work/audits/after-$stage.json"
done
python3 Source/join_audit.py work/audits checks/native-opening-age.json
cp Source/origin-optics.json work/
for branch in before after; do
  model="$old"; [[ "$branch" != after ]] || model="$new"
  native "$model" render_leaf.py "work/$branch" trial origin-young origin-next
  native "$model" render_leaf.py "work/$branch" full phone-young phone-seam
done
python3 Source/compare.py work/before work/after checks/matched-review.json work/Temporary-Comparison.png
```

The temporary captures stay outside the repository archive. Their precise print- and phone-optics records live in the matched audit. The archive is losslessly reblocked without changing decoded Blender bytes. For discrepancy work the stored editable SHA-256, not the filename or a newly saved copy, identifies the release.
