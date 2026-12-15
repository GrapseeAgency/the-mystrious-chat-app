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
report=dict(master_sha256=hashlib.sha256(master.read_bytes()).hexdigest(),parent=packet['parent_sha256'],air={},ground={},portrait={},sources={})
for q in ('air.py','meadow.py','portrait.py','clearing.py','first_green_utils.py'):
    embedded=D.texts[NS+q].as_string().rstrip();assert embedded==(H/q).read_text().rstrip()
    report['sources'][q]=hashlib.sha256(embedded.encode()).hexdigest()
p=r/'source-envelope.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()==packet['envelope_sha256'];env=json.loads(p.read_text())
assert not bpy.utils.blend_paths(absolute=False,packed=False)
assert not [n for n in D.images if n.source=='FILE' and not n.packed_file]
assert S.camera.name==packet['main_camera'] and O.camera.name==packet['origin_camera']
D.batch_remove(ids=[ob for name in ('Permanent leaf scars','Editable leaf organs')for ob in D.collections[name].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
actor=[D.objects[n]for n in packet['wind']['actors']]
signed=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
schedule={}
for e in signed['axes']:schedule[e['origin']]=(e['emerges'],168)
for e in signed['leaf_instances']:schedule[e['name']]=(e['first'],168)
for e in signed['cotyledons']:schedule[e['name']]=(e['birth'],e['last'])
for e in signed['triangular_first_leaves']:
    for k in ('name','stalk'):schedule[e[k]]=(e['first'],e['last'])
assert set(schedule)==set(packet['wind']['actors'])
W.scene=O;W.view_layer=O.view_layers['Above the soil']
def take(o,g):
    o=o.evaluated_get(g);P=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',P)
    M=np.asarray(o.matrix_world,dtype=float)
    return P.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3]
def records(objs,flag):
    for o in objs:o.modifiers[-1].show_viewport=flag
    current=bpy.context.scene
    current.frame_set(current.frame_current)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    return {o.name:take(o,dg)for o in objs}
def kd(P):
    t=KDTree(len(P))
    for i,p in enumerate(P):t.insert(p,i)
    t.balance();return t
for t in (39,51,64,82,91,99,107,113,121,133,144,152,158,168):
    O.frame_set(t)
    # A hidden object can retain stale flags and mesh data in Blender's
    # dependency graph. The signed organic emergence ledger is authoritative
    # for which of the old actors exists above ground on a given native date.
    obs=[o for o in actor if schedule[o.name][0]<=t<=schedule[o.name][1]]
    assert obs
    A=records(obs,False);B=records(obs,True)
    offsets=[];gaps=[];low=0.;maxdiff=0.;worst={}
    for o in obs:
        P=A[o.name];actual=B[o.name]-P;field=displacement(t,P)
        e=float(np.linalg.norm(actual-field,axis=1).max()*1000.)
        offsets.append(float(np.linalg.norm(actual,axis=1).max()*1000.))
        assert e<.035,(t,o.name,e)
        if e>maxdiff:maxdiff=e;worst=o.name
        z=P[:,2]<.004
        if z.any():low=max(low,float(np.linalg.norm(actual[z],axis=1).max()*1000.))
    assert low<.0004
    if t>=158:assert max(offsets)<.0004
    wt=np.concatenate([A[q.name]for q in obs if 'Inherited shaft' in q.name])
    wp=np.concatenate([B[q.name]for q in obs if 'Inherited shaft' in q.name])
    K,L=kd(wt),kd(wp)
    for o in obs:
        if not ('Seed leaf' in o.name or 'True leaf' in o.name or o.name.endswith('stalk')):continue
        X=A[o.name];Y=B[o.name]
        v=np.array(o.matrix_world.translation)
        ind=np.argsort(np.linalg.norm(X-v,axis=1))[:9] if 'True leaf' in o.name else np.arange(min(9,len(X)))
        x=min(K.find(X[j])[2]for j in ind)*1000.;y=min(L.find(Y[j])[2]for j in ind)*1000.
        gaps.append(dict(actor=o.name,old_nearest_mesh_gap_mm=x,with_wind_nearest_mesh_gap_mm=y,difference_mm=abs(x-y)))
    assert all(x['difference_mm']<.55+.10*x['old_nearest_mesh_gap_mm']for x in gaps),(t,gaps)
    report['air'][t]=dict(actors=len(obs),surface_positions=sum(len(e)for e in A.values()),max_native_offset_mm=max(offsets),max_reference_error_mm=maxdiff,
        worst_actor=worst,still_collar_max_offset_mm=low,near_attachment_checks=gaps)
    print('AIR',t,len(obs),round(max(offsets),4),round(maxdiff,5),len(gaps),flush=True)
assert max(o['max_native_offset_mm']for o in report['air'].values())>4.0
bank=[D.objects[n]for n in packet['ground']['bank']]
sand=next(o for o in O.objects if o.name.endswith('Open soil and decomposing litter'))
for t in (1,66,119,135,145,153,158,168):
    O.frame_set(t)
    obs=bank+([sand]if t<=154 else [])
    A=records(obs,False);B=records(obs,True)
    stats=[]
    for o in obs:
        x=A[o.name];y=B[o.name];d=y-x;assert len(d) and np.isfinite(d).all()
        assert np.abs(d[:,:2]).max()<.000001
        stats.append(dict(actor=o.name,points=len(d),vertical_delta_mm=[float(d[:,2].min()*1000.),float(d[:,2].max()*1000.)]))
    if t>=158:assert max(max(abs(q)for q in s['vertical_delta_mm'])for s in stats)<.0005
    report['ground'][t]=stats
    print('GROUND',t,len(stats),round(min(x['vertical_delta_mm'][0]for x in stats),3),flush=True)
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
B=camera(O,'origin')
for t,rec in env['origin'].items():
    O.frame_set(int(t));pts=np.asarray(rec['points'])
    x,c,edge=bounds(O,B,pts)
    # The authored breeze is small, but verify the portrait still holds
    # the actual moving wind field at the sampled old surface.
    y,_,_=bounds(O,B,pts+displacement(int(t),pts))
    report['portrait']['origin-'+t]=dict(source_tree_box=x,with_air_box=y,ortho=c.data.ortho_scale,minimum_corner_height_m=edge)
    print('PORTRAIT ORIGIN',t,[round(x0,4)for x0 in y],flush=True)
O.frame_set(168);C=B.evaluated_get(bpy.context.evaluated_depsgraph_get())
q0=np.asarray(C.matrix_world);a0=C.data.ortho_scale

report['origin_handoff_optics']=dict(matrix=q0.tolist(),ortho=a0)
(r/'native-origin-readback.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('SKY ORIGIN READBACK',len(report['air']),len(report['ground']),len(report['portrait']),flush=True)
