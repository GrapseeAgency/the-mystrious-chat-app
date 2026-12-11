"""One explicit local-facing policy reused across seasonal cohorts at durable nodes."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Euler
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];policy=Path(args[1]);scene=bpy.context.scene
if mode=='capture':
 rows={}
 for o in scene.objects:
  if o.get('kind')!='source-leaf':continue
  key=o['source_pose_station'];assert key not in rows
  rows[key]=list(o.get('static_local_facing_deg',[0,0,0]))
 policy.write_text(json.dumps(dict(sourceDay=scene['source_day'],stationFacing=rows,scope='same anchored Euler redirections across dates; no per-date refit; no continuous guarantee'),indent=2));print('stations',len(rows))
elif mode=='apply':
 data=json.loads(policy.read_text())['stationFacing'];missing=[];applied=[];changed=[]
 for o in scene.objects:
  if o.get('kind')!='source-leaf':continue
  key=o['source_pose_station'];loc=o.location.copy();scale=o.scale.copy()
  if key not in data:missing.append(key);continue
  deg=data[key]
  if any(deg):changed.append(o["source_organ_id"])
  o.rotation_quaternion=o.rotation_quaternion@Euler(tuple(math.radians(x) for x in deg),'XYZ').to_quaternion()
  assert (o.location-loc).length==0 and (o.scale-scale).length==0;applied.append(key)
 bpy.context.view_layer.update();out=Path(args[2]);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 out.with_suffix('.station-policy.json').write_text(json.dumps(dict(day=scene['source_day'],appliedCount=len(applied),changedLeafIDs=changed,uncoveredStations=missing,oneSharedPolicy=True,anchorScalePreserved=True),indent=2))
else:raise ValueError(mode)
