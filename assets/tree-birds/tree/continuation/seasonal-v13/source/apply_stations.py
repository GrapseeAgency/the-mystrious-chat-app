import bpy,json,sys,math
from pathlib import Path
from mathutils import Euler
P=Path(sys.argv[sys.argv.index("--")+1]);target=Path(sys.argv[sys.argv.index("--")+2]);policy=json.loads((P/"shared-policy.json").read_text())["policy"];old={}
def rot(p):return Euler(tuple(math.radians(x) for x in p[:3]),"XYZ").to_quaternion()
changed=[]
for o in bpy.context.scene.objects:
 if o.get("kind")!="source-leaf":continue
 key=o["source_pose_station"];c=old.get(key);before=list(c["rotationDegrees"])+[c["midribWeight"],c["edgeWeight"]] if c else [0,0,0,0,0];after=policy.get(key,before)
 if before==after:continue
 anchor=o.location.copy();scale=o.scale.copy();o.rotation_quaternion=o.rotation_quaternion@rot(before).inverted()@rot(after)
 if before[3:]!=after[3:]:
  o.data=o.data.copy()
  for label,i in [("Midrib flex",3),("Blade edge",4)]:
   k=o.data.shape_keys.key_blocks[label];k.slider_min=-1;k.slider_max=1;k.value+=after[i]-before[i];assert abs(k.value)<=1.000001
 assert (o.location-anchor).length==0 and (o.scale-scale).length==0;changed.append(o["source_organ_id"])
bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
target.with_suffix(".policy.json").write_text(json.dumps(dict(day=bpy.context.scene["source_day"],changedIDs=changed,sharedPolicy=True,anchorScalePreserved=True),indent=2))

target.with_suffix(".station-policy.json").write_text(json.dumps(dict(changedLeafIDs=changed,sharedStationDelta=True),indent=2))
