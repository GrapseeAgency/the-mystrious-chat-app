"""Read actual saved geometry. Measure seven growing shoulders and all last-turn wing contacts."""
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import sys,bpy,numpy as np,hashlib,json
D=bpy.data
s=bpy.context.scene;g=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
h=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
assert s['wood_ridges']==7 and s['wing_flight_count']==90
def xyz(o):
    z=o.evaluated_get(g);m=z.data
    A=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',A)
    W=np.asarray(z.matrix_world);return A.reshape(-1,3)@W[:3,:3].T+W[:3,3]
def pose(f):
    s.frame_set(int(f),subframe=f-int(f))
obj=D.objects['Cambium | fluted collar · occluded scars']
root=D.objects['Wood '+s['tree_root_id']]
short=D.objects['Acer | blades in the low light']
P=D.objects['Under the keys | moss hummocks']
G=D.objects['Under the keys | fine grass']
assert all(D.objects[q].modifiers[-1].name.startswith('Rootward |')for q in [short.name,'Clearing | low grass between patches of moss','Garden | broken moss in the shade'])
# The second edit delays the two ground meshes only in the early years.
emergence={}
for o in (P,G):
    fc=o.animation_data.action.fcurves.find('location',index=2)
    assert all(fc.evaluate(t)<-.0579 for t in range(1,1261))
    assert all(fc.evaluate(t)==0. for t in range(1710,2773))
    emergence[o.name]=[(t,fc.evaluate(t)) for t in (1,1260,1390,1510,1610,1710,2596)]
track=json.loads(D.texts['Rootward | seven shoulders'].as_string())
ridges=[obj.data.shape_keys.key_blocks[key['key']] for key in track['curves']]
stamp=[]
cameras=[next(o for o in s.objects if o.name.startswith(v+' ·')) for v in 'RSTU']
views={o.name:[list(r) for r in o.matrix_world] for o in cameras}
pal=D.collections['07 | Inherited leaf palette · hidden in scene']
curves={}
for leaf in pal.objects:
    block=leaf.data.shape_keys
    k=block.key_blocks['From a fold to paper']
    curve=block.animation_data.action.fcurves.find(k.path_from_id('value'))
    assert curve is not None and (k.data[0].co-block.key_blocks[0].data[0].co).length<.000001
    b=np.array([p.co[:] for p in k.data]);a=np.array([p.co[:] for p in block.key_blocks[0].data])
    r=np.linalg.norm(a-b,axis=1)
    spring,summer,autumn=[curve.evaluate(t) for t in (2470,2533,2626)]
    assert spring>summer and autumn>summer and r.max()>.01
    curves[leaf.name]=dict(stationary_base=float(r[0]),vertices_shifted=int((r>1.e-5).sum()),strengths=[spring,summer,autumn])
assert curves and len(cameras)==4
low_curve=short.modifiers[-1].node_group.nodes['The tree gains girth'].outputs[0]

for t in (1,760,905,949,1029,1260,1440,1669,1749,1801,1848,1929,2003,2190,2377,2470,2546,2552,2596,2645,2669):
    pose(t)
    assert all(views[o.name]==[list(r) for r in o.matrix_world] for o in cameras)
    B=xyz(root).reshape(-1,16,3)[0]
    diameter=float(np.linalg.norm(B[:8]-B[8:],axis=1).mean()*1000)
    row=dict(frame=t,wood_mm=diameter,hidden=obj.hide_render,turf_eviction=low_curve.default_value,shoulders=[o.value for o in ridges])
    if not obj.hide_render:
        q=xyz(obj).reshape(-1,76,3)
        rings=np.abs(q[:20,:,2]-.040).argmin(0)
        mid=q[rings,np.arange(76)]
        r=np.linalg.norm(mid[:,:2],axis=1)
        row.update(dict(mean_radius_mm_at_40mm=float(1000*r.mean()),max_radius_mm_at_40mm=float(1000*r.max()),
                        radial_range_mm=float(r.ptp()*1000 if hasattr(r,'ptp')else np.ptp(r)*1000),
                        lowest_ring_max_height_mm=float(1000*q[0,:,2].max()),
                        steepest_negative_step_mm=min(0.,float(1000*np.diff(q[:34,:,2],axis=0).min()))))
    stamp.append(row)
    print('RING',row,flush=True)
assert len(ridges)==8 and np.allclose(stamp[0]['shoulders'],0)
assert sum(v>.96 for v in stamp[-1]['shoulders'])==8
for a,b in zip(stamp,stamp[1:]):
    assert np.asarray(b['shoulders']).min()>=-.001
    assert np.min(np.subtract(b['shoulders'],a['shoulders']))>=-.00001
    assert b['wood_mm']+.01>=a['wood_mm']
    if (a['frame'],b['frame']) in ((949,1029),(1669,1749),(1848,1929),(2596,2645)):
        assert np.max(np.abs(np.subtract(b['shoulders'],a['shoulders'])))<1.e-5
assert stamp[-1]['radial_range_mm']>60 and stamp[-1]['lowest_ring_max_height_mm']<0.
assert min(r.get('steepest_negative_step_mm',0) for r in stamp)>=-.0001
print('RINGS',len(stamp),stamp[-1],flush=True)
# The contact surface is the actual, saved mesh, not inferred from the
# initial height of the stem or from a release animation key.
pose(2619)
points=xyz(P)
tree=BVHTree.FromPolygons(points.tolist(),[p.vertices[:]for p in P.data.polygons])
keys=[o for o in s.objects if o.name.startswith('Windborne |')]
assert len(keys)==90
ledger={}
def seat(o):
    x=xyz(o)
    index=int(x[:,2].argmin())
    vertex=x[index]
    hit,n,face,d=tree.ray_cast(V((vertex[0],vertex[1],.1)),V((0,0,-1)),.2)
    assert hit is not None
    world=o.evaluated_get(g).matrix_world
    local=o.evaluated_get(g).data.vertices[index].co.copy()
    thickness=float((world.to_3x3()@local).z)*1000
    curl=o.data.shape_keys.key_blocks['Veined wing | folded before growth'].value
    return dict(local_minimum_in_pose_mm=thickness,curl=float(curl),contact_xyz_mm=(1000*vertex).tolist(),contact_mm=1000*(float(vertex[2])-hit.z),contact_vertex=index,
                vertex_count=len(x),plane_mm=1000*hit.z,centre_mm=list(world.translation*1000),face=face)
for t in sorted({o['touchdown_frame']+u for o in keys for u in (0,1,6,9)}):
    pose(t)
    for o in keys:
        age=t-o['touchdown_frame']
        if age not in [0,1,6,9]:continue
        rec=ledger.setdefault(o.name,dict(touch=o['touchdown_frame'],launch=o['release_frame'],source_action=o['before_rest_action'],readings={}))
        assert rec['source_action'] in D.actions
        if age==0:
            for ch in o.animation_data.action.fcurves:
                if ch.data_path=='location':
                    assert min(abs(p.co.x-t-1.5) for p in ch.keyframe_points)>.05
                    src=D.actions[rec['source_action']].fcurves.find(ch.data_path,index=ch.array_index)
                    assert abs(src.keyframe_points[-1].co.x-t-1.5)<.001
        rec['readings'][age]=seat(o)
    print('CATCH',t,len(ledger),flush=True)
maxima={u:max(abs(v['readings'][u]['contact_mm'])for v in ledger.values())for u in (0,6,9)}
lo=min(v['readings'][1]['contact_mm']for v in ledger.values())
hi=max(v['readings'][1]['contact_mm']for v in ledger.values())
drift=max(float(np.linalg.norm(np.subtract(v['readings'][6]['centre_mm'],v['readings'][9]['centre_mm'])))for v in ledger.values())
plateau=max(abs(s['moss_level_m']*1000-k['plane_mm'])for v in ledger.values()for k in v['readings'].values())
# The origin need not retain the same height if the early wing is still
# folding. Preserve the raw origin test, and measure any residual slide,
# roll or lift independent of the animated thickness of the wing.
checks={}
for name,v in ledger.items():
    a,b=v['readings'][6],v['readings'][9]
    assert a['contact_vertex']==b['contact_vertex']
    delta=np.subtract(a['centre_mm'],b['centre_mm'])
    raw=float(np.linalg.norm(delta))
    z=a['local_minimum_in_pose_mm']-b['local_minimum_in_pose_mm']
    compensated=delta+np.array([0.,0.,z])
    gap=float(np.linalg.norm(compensated))
    checks[name]=dict(raw_mm=raw,over_005mm=(raw>.005),correction_mm=z,residual_mm=gap,
        slide_mm=float(np.linalg.norm(delta[:2])),lowest_vertex_delta_mm=np.subtract(a['contact_xyz_mm'],b['contact_xyz_mm']).tolist())
    if raw>.005:
        assert abs(a['curl']-b['curl'])>.00001 and v['touch']<2600
    else:
        assert raw<=.005
largest=max(c['residual_mm']for c in checks.values())
slide=max(c['slide_mm']for c in checks.values())
info=dict(master=h,rest=checks,largest_shape_compensated_error_mm=largest,largest_sideways_origin_change_mm=slide,fixed_low_cameras=views,palette=curves,wood=stamp,patch_vertices=len(points),patch_faces=len(P.data.polygons),fine_grass=s['moss_blades'],wing_count=len(ledger),contacts=ledger,
          maximum_contact_error_mm=maxima,first_rebound_mm=[lo,hi],largest_settled_origin_drift_mm=drift,plateau_deviation_mm=plateau,
          scope='Compare lowest evaluated wing vertex against a downward ray on the saved hummock at first contact and six and nine frames later. Check a rebound one frame after contact. Does not test all subframes, contacts between wings, growth of underground roots or physics.')
(out/'ground.json').write_text(json.dumps(info,indent=2))
print('GROUND',maxima,[lo,hi],drift,plateau,flush=True)
assert max(maxima.values())<.035 and lo>=-.025 and hi<4.
assert largest<.005 and slide<.005 and plateau<.002
assert all(abs(c['lowest_vertex_delta_mm'][2])<.005 for c in checks.values())
print('HEIGHT CORRECTION',drift,slide,largest,flush=True)
print('GROUND PASSED',len(ledger),flush=True)


