# Reproduce Maple | Threads Before the Wind

Use the exact published Maple Under the Scarlet Blender file at Anuxeve main commit 9651710f2bfd3d97660fbe8a6a27b410e61a8e65, tag tree-maple-44-under-the-scarlet, SHA-256 8543e4de4adbb2b559628827b6fc8df01462bcbbcb1c9945f9cf4a6e4c9704c3, Git blob 7d9d5ba4c0fc5c38f17ad7675ae630bd626e005a. Keep the parent read-only.

Blender 4.3.2 handles authoring, native readbacks and the Cycles/OpenImageDenoise optical samples. Use Python NumPy, Pillow and zstandard 0.25.0 / libzstd 1.5.7 for the independent checks and lossless native archive.

    mkdir -p work/checks
    P=/path/to/Maple-Under-the-Scarlet.blend
    B=blender
    "$B" -b -t 4 --disable-autoexec "$P" --python-exit-code 4 -P Source/survey_wing_rib.py -- work/source-wings.json
    "$B" -b -t 4 --disable-autoexec "$P" --python-exit-code 4 -P Source/threads_before_the_wind.py -- work/source-wings.json work/stage.blend work/authored.json
    python Source/archive_wide.py work/stage.blend work/Maple-Threads-Before-the-Wind.blend work/checks/archive.json 17 40
    python Source/validate_portable.py work/Maple-Threads-Before-the-Wind.blend work/checks/archive.json

The original shaded rib still has its original two colour paths. The additive links briefly read pigment from the adjoining native membrane, based on each existing wing's first show and full unfolding. The tiny colour adjustment disappears before ripening/release, and does not change object placement, shape, material slots or motion. Reopen the proposed source for check_wing_rib.py, lifecycle_readback.py and fingerprint_wing_lineage.py. The last script should also run on the exact published parent; compare their output using compare_wing_lineage.py. Use checks/wing-views.json for the exact authored lenses and frames. Native images, pilots and weights visualizations are intentionally not included.
