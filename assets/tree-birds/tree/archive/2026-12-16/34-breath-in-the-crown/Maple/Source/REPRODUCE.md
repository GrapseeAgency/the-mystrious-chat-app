# Reopen or reproduce the wind pass

The editable scene does not need any external resource or auto-run script. The source works from the exact earlier Blender file identified in the project README. The body, canopy growth, leaf surface geometry, cameras and autumn flight remain in the native project.

~~~sh
blender -b Maple-At-the-Leaf-Seat.blend --disable-autoexec --python-exit-code 4 \
  -P Source/breath.py -- Source/assignment.json working-breath.blend authored.json
blender -b Maple-Breath-in-the-Crown.blend --disable-autoexec --python-exit-code 4 \
  -P Source/readback_breath.py -- Maple-At-the-Leaf-Seat.blend readback.json
~~~

The optional source survey extracts stage records into temporary NumPy banks beside the resulting inventory. The separate Python forecast reads those original records rather than interpreting images, budgets, or physical wind speed. The live Blender readback separately records the actual native foliage rotation, visibility and seat coordinates.

~~~sh
mkdir -p local-review
blender -b Maple-At-the-Leaf-Seat.blend --disable-autoexec --python-exit-code 4 \
  -P Source/survey_motion.py -- local-review/native-motion-survey.json
python3 Source/phase_forecast.py local-review/native-motion-survey.json local-review/native-forecast.json
blender -b Maple-Breath-in-the-Crown.blend --disable-autoexec --python-exit-code 4 \
  -P Source/proof_breath.py -- young Source/review-optics.json local-review/young 0 3
~~~

The photos use the previous and current exact masters at the same native optics. Temporary close cameras used for review are not in the editable project. The temporary PNG and playback exports are not part of this archive. The file is a wind-motion study, not a simulation of aerodynamic loads, collisions or app performance.
