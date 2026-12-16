# Reproducing the petiole tissue pass

The native editor doesn't need external textures or scripts to reopen. The attached Python source authored a new version from the exact published edit mentioned in the release README. The previous live group, litter group, and leaf sources are still inside Blender; the assigned group copy affects only the original 19 living templates.

~~~sh
blender -b Maple-A-Quieter-Fall.blend --disable-autoexec --python-exit-code 4 \
  -P Source/leaf_seat.py -- working-seat.blend working-author.json
blender -b Maple-At-the-Leaf-Seat.blend --disable-autoexec --python-exit-code 4 \
  -P Source/reopen_seats.py -- Maple-A-Quieter-Fall.blend readback.json
blender -b Maple-At-the-Leaf-Seat.blend --disable-autoexec --python-exit-code 4 \
  -P Source/proof_seats.py -- close proof-after 0 2
~~~

For a matching before plate, use the exact predecessor with the same proof command, frame range and a different output directory. The proof source works on unsaved loaded scenes and does not change the production camera or native layers. The old and new close shots shipped here are direct Cycles renders. No playback export is needed to reproduce the artwork. Frame numbers are native project dates rather than the duration of a real season.
