# Reopen or reproduce the local branch response

The delivered Blender file is self-contained. The quiet reference cage was built from the exact previous editable and is evaluated only to read the difference. The corresponding real cage and authored deformation remain in place. The reference retains the old growth/shaping keys; only the identified wind channels are held at zero. The audited original camera, stem and leaf geometry are still editable.

~~~sh
blender -b Maple-Breath-in-the-Crown.blend --disable-autoexec --python-exit-code 4 \
  -P Source/wind_at_fork.py -- Source/assignment.json local-wind.blend authored.json
blender -b Maple-Wind-at-the-Fork.blend --disable-autoexec --python-exit-code 4 \
  -P Source/native_wind.py -- Maple-Breath-in-the-Crown.blend native-local-check.json
blender -b Maple-Wind-at-the-Fork.blend --disable-autoexec --python-exit-code 4 \
  -P Source/proof_fork.py -- young Source/review-optics.json temp-young-proof 0 3
~~~

The original vegetation review before files originate from exact direct Cycles images of the verified predecessor; the published proof ledger provides a SHA-256 per image. New proof is rendered from the final editable. Local report field values come from actual native leaf coordinates immediately before and after the existing cage modifiers. The diagnostic clips use the same temporary lenses in both sides. Those lenses and playback files are not included in the master.

To re-create the measured source window and the artistic response calibration from the exact predecessor, first create a temporary directory and use:

~~~sh
mkdir -p local-branch-survey
blender -b Maple-Breath-in-the-Crown.blend --disable-autoexec --python-exit-code 4 \
  -P Source/survey_wind_only.py -- local-branch-survey/wind-only-survey.json
python3 Source/choose_plan.py local-branch-survey/wind-only-survey.json local-branch-survey/assignment.json
~~~

The generated NumPy arrays live in that diagnostic directory, not in the production ZIP. The calibrated agreement is between sampled native artwork fields, not a wind-tunnel measurement.
