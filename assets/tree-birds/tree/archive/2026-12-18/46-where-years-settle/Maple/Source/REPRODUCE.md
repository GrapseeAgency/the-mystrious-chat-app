# Reproduce Maple | Where Years Settle

Keep the exact published Threads Before the Wind master read-only. The repository baseline is commit f2f81faea8b959cba54d63a1c2e81107a5a75a88, tag tree-maple-45-threads-before-the-wind, editable SHA-256 d206151efa2dda24c0ddd7b582854d541d3d1a5ede8923d30545058c9d2fb77f and Git blob 18914ea390547a47f5ae7d3aac9d245eca25bcee.

Use Blender 4.3.2 and Python with NumPy, Pillow, and python-zstandard 0.25.0 / libzstd 1.5.7. Cycles with OpenImageDenoise produces the matched native views.

    mkdir -p work/checks
    P=/path/to/Maple-Threads-Before-the-Wind.blend
    B=blender
    "$B" -b -t 4 --disable-autoexec "$P" --python-exit-code 4 -P Source/survey_where_years_settle.py -- work/existing-ground.json
    "$B" -b -t 4 --disable-autoexec "$P" --python-exit-code 4 -P Source/where_years_settle.py -- work/existing-ground.json work/stage.blend work/authored.json
    python Source/archive_wide.py work/stage.blend work/Maple-Where-Years-Settle.blend work/checks/archive.json 17 40
    python Source/validate_portable.py work/Maple-Where-Years-Settle.blend work/checks/archive.json

Reopen the actual portable output and run reopen_settle.py with the checks and work folders. Run fingerprint_settle.py also on the verified baseline, then use compare_settle_lineage.py. The artwork adds one reversible surface insert on the already-landed material; neither leaf geometry, movement, weathered footprint contraction, source cast light nor the canopy material is changed. The existing dormant drying clock bypasses the treatment in summer, even on old remnants. Use checks/settle-views.json with preview_years_settle.py to capture matching native views, then compare_settle_views.py. The extra near-ground inspection lens is never stored in the editable. Review images are not bundled in the release.
