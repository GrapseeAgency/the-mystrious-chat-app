"""Static adjustment for a close pair of renewal sockets at frame 203.
Adjust only the lower socket's rest angle. No changes to the original leaves,
number of stations, seasonal schedule, size or origin of any lamina."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
import json
s=bpy.context.scene;s.frame_set(203)
target=Vector((.6006928086,1.404717922,2.082384825))
objs=bpy.data.collections['06 | Leaf stations · select by point'].objects
best=None
for ob in objs:
    if ob.name not in ['Acer | renewal on source sockets','Acer | cohort stations 1']:continue
    keys=ob.data.shape_keys.key_blocks
    for i,v in enumerate(keys[0].data):
        p=v.co.copy()
        for k in list(keys)[1:]:p+=k.value*(k.data[i].co-k.relative_key.data[i].co)
        distance=(target-p).length
        if best is None or distance<best[0]:best=(distance,ob,i,p)
dist,ob,i,p=best
assert dist<.0001,(dist,ob,i,p)
a=ob.data.attributes
facing=a['rest_facing'].data[i];old=facing.vector.copy()
change=math.radians(-14.)
facing.vector.x+=change
ob.data.update()
receipt=dict(layer=ob.name,index=i,shoot=a['shoot_id'].data[i].value,anchor_at_203=p[:],retirement=a['last_flush'].data[i].value,
             angle_change_degrees=-14,previous=old[:],current=facing.vector[:])
print('CLEARANCE',json.dumps(receipt),flush=True)
s['renewal_clearance']=json.dumps(receipt)
t=bpy.data.texts.new('Source · clearance.py');t.from_string(Path(__file__).read_text())
s.frame_set(803)
bpy.context.preferences.filepaths.save_version=0
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert out!=Path(bpy.data.filepath).resolve()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
