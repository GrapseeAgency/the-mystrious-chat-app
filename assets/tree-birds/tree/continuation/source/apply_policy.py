"""Apply the exact day1080 facing policy and local correction, without new fitting."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Euler
P=Path(sys.argv[sys.argv.index('--')+1]);target=Path(sys.argv[sys.argv.index('--')+2])
facing=json.loads((P/'base-facing.json').read_text());corrections=json.loads((P/'component-solver.json').read_text())['corrections']
applied=[];fresh=[];max_anchor=0
for o in bpy.context.scene.objects:
 if o.get('kind')!='source-leaf':continue
 key=o['source_organ_id'];anchor=o.location.copy();scale=o.scale.copy()
 if key in facing:o.rotation_quaternion=o.rotation_quaternion@Euler(tuple(math.radians(x) for x in facing[key]),'XYZ').to_quaternion()
 else:fresh.append(key)
 if key in corrections:
  c=corrections[key];o.rotation_quaternion=o.rotation_quaternion@Euler(tuple(math.radians(x) for x in c['rotationDegrees']),'XYZ').to_quaternion()
  if c['midribWeight'] or c['edgeWeight']:
   o.data=o.data.copy()
   for label,value in [('Midrib flex',c['midribWeight']),('Blade edge',c['edgeWeight'])]:
    k=o.data.shape_keys.key_blocks[label];k.slider_min=-1;k.slider_max=1;k.value+=value
  applied.append(key)
 assert (o.location-anchor).length==0 and (o.scale-scale).length==0
bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
target.with_suffix('.policy.json').write_text(json.dumps(dict(day=bpy.context.scene['source_day'],appliedComponentIDs=applied,newIDsWithoutPreviousFacing=fresh,anchorAndScaleUnchanged=True,scope='same saved policy, no date-specific refitting'),indent=2))
