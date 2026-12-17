# Reproduce the autumn shelter continuation

Start from the exact published In Its Own Time Blender master, tag tree-maple-43-in-its-own-time, at https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/fadde8e7721ccdb5539ad62667614dfafbe3fe0c. Verify SHA-256 1f5be5c356d74f451015cd70989f145d77b9161ab8c043fc9020de8841458f78 and Git blob db05eae963f6b422f6d056558f9eac6d4745285a before starting. Use Blender 4.3.2, Python NumPy and zstandard 0.25.0 / libzstd 1.5.7. Proof images use Cycles with OpenImageDenoise and Pillow. Keep both original editables read-only.

    native() { blender -b -t 4 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
    mkdir -p work/checks
    parent=/path/to/Maple-In-Its-Own-Time.blend
    native "$parent" survey_autumn.py work/autumn-source.json
    native "$parent" under_the_scarlet.py work/autumn-source.json work/native-stage.blend work/authored.json 0.40
    python3 Source/archive_wide.py work/native-stage.blend work/Maple-Under-the-Scarlet.blend work/checks/archive.json 17 40
    python3 Source/validate_portable.py work/Maple-Under-the-Scarlet.blend work/checks/archive.json
    native work/Maple-Under-the-Scarlet.blend check_shelter.py work/native-shelter.json
    native work/Maple-Under-the-Scarlet.blend lifecycle_readback.py work/lifecycle-readback.json
    native "$parent" fingerprint_scarlet.py work/lineage-before.json
    native work/Maple-Under-the-Scarlet.blend fingerprint_scarlet.py work/lineage-after.json
    python3 Source/compare_scarlet_lineage.py work/lineage-before.json work/lineage-after.json work/unchanged-lineage.json

The active 19 inherited blade prototypes use the existing Geometry Nodes material replacement on their evaluated leaf surfaces (“At the Leaf Seat · Lamina at the vascular fan”), not the historic default material on their source mesh datablocks. Authoring validates the original substitution and does not reassign it. Only the effective lamina gets the new reversible seasonal link. The historical fallback lamina and weathered duff remain intact.

For matched optics, preview_autumn.py takes the baseline survey JSON in before mode; after mode uses the archive JSON. Both use the named inherited camera and fixed Cycles settings. Angles, motions and old material values remain editable. No app, composited image plane, new camera, user filesystem path or optical preview media is part of this source set.
