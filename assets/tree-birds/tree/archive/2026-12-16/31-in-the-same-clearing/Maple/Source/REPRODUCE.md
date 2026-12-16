# Reproducing the optional portrait

Use Blender 4.3.2 and the exact published **Finding the Crown** editable listed in the README. The measured conservative native pose envelope is included. Regenerate the optional cameras and foreground in a separate working file:

```sh
blender -b Maple-Finding-the-Crown.blend --disable-autoexec \
  --python-exit-code 4 -P Source/clearing.py -- \
  Source/native-optics-survey.json ./Maple-portrait-working.blend ./optics-ledger.json
```

The authoring script does not replace the supplied file. It adds two native ortho cameras, two opt-in view layers and their shared foreground. Both original render camera paths and the old default render choices remain.

`verify.py` takes exact predecessor, measured survey and a report filename; `identity.py` takes the predecessor and report directory. The separated native plant check `verify-tissue.py` takes the predecessor, a report filename and `early` or `late`; `join_readbacks.py` brings the three reports together. These checks reopen and compare the real saved Blender data. The native still renderer accepts a proof group, destination and optional zero-based start/end range. The published master uses lossless, checked native compression; a new save is not expected to reproduce its binary checksum on another machine.

The inherited Japanese maple anatomy, calendar, seed, leaves, buds, flowers, wings and late seasonal motion remain original. Wind movement in the delivered motion proof is observed from that original native data. Independently posed weather or a mobile app runtime is outside this chapter.
