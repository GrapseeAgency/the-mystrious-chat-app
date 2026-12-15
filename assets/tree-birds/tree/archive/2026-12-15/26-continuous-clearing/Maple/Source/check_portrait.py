"""Reopen the exact archive; verify the actual scene, its breeze and the safe portrait on native coordinates."""
import json,sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from air import displacement,NS
from bpy_extras.object_utils import world_to_camera_view
from mathutils.kdtree import KDTree
S=bpy.context.scene;O=next(s for s in D.scenes if s.get('origin_parent_sha256'));W=bpy.context.window
packet=json.loads(D.texts[NS+'Witness ledger'].as_string())
r=Path(sys.argv[-1]).resolve()
master=Path(D.filepath)

# The mature crown was measured in the pinned source before authoring.
# Here only the saved native lens must evaluate against that exact hull.
# Free the large earlier scene arrays first instead of loading a second
# whole-tree rendering graph just to read camera transforms.
partial=r/'native-origin-readback.json'
report=json.loads(partial.read_text())
assert report['master_sha256']==hashlib.sha256(master.read_bytes()).hexdigest()
assert S.camera.name==packet['main_camera'] and O.camera.name==packet['origin_camera']
p=r/'source-envelope.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()==packet['envelope_sha256']
env=json.loads(p.read_text())
q0=np.asarray(report['origin_handoff_optics']['matrix'])
a0=report['origin_handoff_optics']['ortho']
print('SKY CAMERA-ONLY START',len(D.objects),flush=True)
D.batch_remove(ids=[obj for obj in D.objects if obj.type!='CAMERA'])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def camera(s,tag):
    c=D.objects[packet['portrait'][tag]]
    s.render.resolution_x=390;s.render.resolution_y=844;s.render.resolution_percentage=100
    W.scene=s
    return c
def bounds(s,c,points):
    g=bpy.context.evaluated_depsgraph_get();C=c.evaluated_get(g)
    p=np.array([tuple(world_to_camera_view(s,C,V(e)))for e in points])
    box=[float(p[:,0].min()),float(p[:,1].min()),float(p[:,0].max()),float(p[:,1].max())]
    assert .025<box[0] and box[2]<.975 and .10<box[1] and box[3]<.92,(s.name,s.frame_current,box)
    lowest=min((C.matrix_world@v).z for v in C.data.view_frame(scene=s))
    assert lowest>.035,(s.name,s.frame_current,lowest)
    return box,C,float(lowest)
A=camera(S,'whole');native=[]
for t,rec in env['poses'].items():
    S.frame_set(int(t));x,c,edge=bounds(S,A,rec['points'])
    report['portrait']['main-'+t]=dict(source_tree_box=x,ortho=c.data.ortho_scale,minimum_corner_height_m=edge)
    if int(t)==1:assert np.array_equal(q0,np.asarray(c.matrix_world)) and a0==c.data.ortho_scale
    if int(t)>=2540:native.append((np.asarray(c.matrix_world),c.data.ortho_scale))
    print('PORTRAIT MAIN',t,[round(x0,4)for x0 in x],flush=True)
assert all(np.array_equal(native[0][0],q)and a==native[0][1]for q,a in native)
report['summary']=dict(air_actor_ids=len(packet['wind']['actors']),air_frames=len(report['air']),air_position_checks=sum(x['surface_positions'] for x in report['air'].values()),
    retained_attachment_samples=sum(len(x['near_attachment_checks'])for x in report['air'].values()),portrait_sample_count=len(report['portrait']),
    max_air_movement_mm=max(x['max_native_offset_mm']for x in report['air'].values()),late_mature_camera_fixed=True,exact_profile_handoff=True)
(r/'native-readback.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('SKY READBACK',report['summary'],flush=True)
