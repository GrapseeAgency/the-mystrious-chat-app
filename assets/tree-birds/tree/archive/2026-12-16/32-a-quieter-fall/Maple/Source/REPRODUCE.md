# Reproducing the mature fall correction

The delivered Blender 4.3.2 master is editable in its native project. Source code keeps the original node groups available and gives affected original leaf fields a separate native copy with the adult fall progression correction. It does not replace their existing meshes, cameras, original arrival clocks or ground-litter graph. To author independently, start with the exact predecessor specified in the README and the included inventory:

```sh
blender -b Maple-In-the-Same-Clearing.blend --disable-autoexec \
  --python-exit-code 4 -P Source/quieter_fall.py -- \
  Source/native-flight-inventory.json ./Maple-Autumn-working.blend ./timing-ledger.json
```

The independently reproducible source timing forecast and the sampled native Blender check are separate. The source calculation regenerates its temporary bank arrays from the exact predecessor:

~~~sh
mkdir -p study
blender -b Maple-In-the-Same-Clearing.blend --disable-autoexec \
  --python-exit-code 4 -P Source/inspect_canopy.py -- study/inventory.json
python3 Source/predict_schedule.py study/inventory.json study/schedule.json

blender -b Maple-A-Quieter-Fall.blend --disable-autoexec \
  --python-exit-code 4 -P Source/native_flight_check.py -- \
  Maple-In-the-Same-Clearing.blend study/native-flight.json
blender -b Maple-A-Quieter-Fall.blend --disable-autoexec \
  --python-exit-code 4 -P Source/native_flight_check.py -- \
  Maple-In-the-Same-Clearing.blend study/earlier-lateral-fans.json \
  "Acer | sheltered lateral fans" 2649
~~~

The optional bank and cycle-base arguments constrain the second readback to a live side of the lower crown in the earlier mature autumn. Neither readback modifies the project. The independently saved master can have different compressed bytes; the included compression utility preserves that saved copy's full decoded bytes.

Generate a native sample into a new destination with `--python-exit-code 4 -P Source/proofs.py -- match study/match 0 3` using the delivered editable as Blender's input, or supply the exact predecessor with a different destination for a same-date comparison. View-layer trimming and the temporary low lens exist only in the unsaved rendering process.

This is an adult-autumn correction on one exact existing tree. The dates are native source-frame values, not claims about the calendar of real Japanese maples. The holding camera and exact touch ground states were retained rather than regenerated.
