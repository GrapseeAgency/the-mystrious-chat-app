"""Verify the real native handoff and the original scene’s known seasonal witnesses."""
from pathlib import Path
import sys,json,hashlib,collections
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from first_green_utils import *
from growth import NS,points_world,hash_points,FINAL
a=bpy.context.scene
b=next(s for s in D.scenes if s.get('origin_parent_sha256'))
assert a.name=='Maple | Between the Lobes' and a.frame_end==3120 and b.frame_end==FINAL
data=json.loads(D.texts[NS+'Native origin ledger'].as_string())
assert len(data['axes'])==7 and len(data['leaf_instances'])==10 and len(data['cotyledons'])==2 and len(data['triangular_first_leaves'])==2
dg=bpy.context.evaluated_depsgraph_get();out=Path(sys.argv[-1]).resolve();out.mkdir(exist_ok=True,parents=True)
master=Path(D.filepath);result=dict(master_sha256=hashlib.sha256(master.read_bytes()).hexdigest(),parent=data['parent'],
    axes=[],leaves=[],roots=[],seed_leaf_seats=[],triangular_leaf_seats=[],true_leaf_seats=[],stage={},base_calendar={},source={})
for f in ('origin.py','growth.py','substrate.py','first_green_utils.py'):
    x=D.texts[NS+f].as_string().rstrip();assert x==(H/f).read_text().rstrip()
    result['source'][f]=hashlib.sha256(x.encode()).hexdigest()
assert not bpy.utils.blend_paths(absolute=False,packed=False)
assert not [x for x in D.images if x.source=='FILE' and not x.packed_file]
mem=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
flowers=[D.objects[q['floret']]for k in mem['sites']for q in k['flowers']]
wings=[D.objects[q['name']]for k in mem['sites']for q in k['launches']]
def leaves(scene,t,g):
    scene.frame_set(t)
    for w in g.object_instances:
        if w.is_instance and w.parent and w.object.name.startswith('Leaf ·'):yield w
for t in (1,760,1801,2824,2846,2940,2972,3004,3026,3064,3120):
    n=sum(1 for w in leaves(a,t,dg))
    result['base_calendar'][t]=dict(open_or_opening_flowers=sum(not o.hide_render and not o.hide_viewport and o.scale.x>.02 for o in flowers),
        leaves=n,attached_wing_halves=sum(not o.hide_render and o.constraints[0].influence>.5 for o in wings))
    print('EXISTING WITNESSES',t,result['base_calendar'][t],flush=True)
s=result['base_calendar']
assert s[1]['leaves']==10 and s[3004]['leaves']==0 and s[3120]['leaves']==26638
assert s[3026]['open_or_opening_flowers']==177 and s[3064]['attached_wing_halves']==90
a.frame_set(1)
w0=bpy.context.window
assert w0 is not None
oldcam=a.camera.evaluated_get(dg);optical=np.asarray(oldcam.matrix_world);old_lens=oldcam.data.lens
prior={}
prior_leaves={}
for rec in data['axes']:
    o=D.objects[rec['asset']].evaluated_get(dg);p=points_world(o)
    assert hash_points(p)==rec['source_sha'],(o.name,rec['source_sha'],hash_points(p))
    prior[o.name]=p
for w in leaves(a,1,dg):
    key=(w.object.name,w.parent.original.name,tuple(int(x)for x in w.persistent_id[:2]))
    t=w.object.original.evaluated_get(dg);p=np.array([v.co[:]for v in t.data.vertices],dtype='f')
    prior_leaves[key]=(np.asarray(w.matrix_world),p)
assert len(prior_leaves)==10
w0.scene=b;w0.view_layer=b.view_layers['Above the soil']
g=bpy.context.evaluated_depsgraph_get()
def visible(o):return not o.hide_render
def rings(o,n):
    return points_world(o.evaluated_get(g)).reshape(-1,n,3)
def tube(o,n):
    return rings(o,n).mean(1)
def surface_proximity(point,circles):
    centre=circles.mean(1)
    e=centre[1:]-centre[:-1]
    q=np.clip(((point-centre[:-1])*e).sum(1)/np.maximum(1e-20,(e*e).sum(1)),0.,1.)
    d=np.linalg.norm(point-(centre[:-1]+q[:,None]*e),axis=1)
    j=int(d.argmin());radius=np.linalg.norm(circles[j]-centre[j],axis=1).mean()
    return (1000.*float(d[j]),1000.*float(radius))

prior_depth=-1.
r0=V(data['root_world']);tap=D.objects[data['radicle']]
primary_axis=next(x for x in data['axes'] if x['emerges']==29)
axes={x['asset']:D.objects[x['origin']]for x in data['axes']}
for t in (1,12,14,18,29,38,45,49,64,82,96,104,120,132,137,144,151,160,168):
    b.frame_set(t)
    root_live=visible(tap)
    root=tube(tap,8) if root_live else None
    depth=1000.*float(r0.z-root[-1,2]) if root_live else None
    error=1000.*float(np.linalg.norm(root[0]-np.array(r0))) if root_live else None
    # Dependency graphs intentionally don't evaluate hidden meshes. Do not
    # read a stale final pose for the two pre-emergence hidden root checks.
    if root_live:
        assert depth+.00025>=prior_depth and error<.0003,(t,depth,prior_depth,error)
        prior_depth=depth
    wings_open=visible(D.objects[data['wing']])
    n0=sum(visible(D.objects[x['origin']])for x in data['axes'])
    n1=sum(visible(D.objects[x['name']])for x in data['leaf_instances'])
    n2=sum(visible(D.objects[x['name']])for x in data['cotyledons'])
    n3=sum(visible(D.objects[x['name']])for x in data['lateral_roots'])
    row=dict(primary_root_visible=root_live,primary_depth_mm=depth,root_collar_error_mm=error,wing_visible=wings_open,
             visible_shaft_sections=n0,true_leaves=n1,triangular_first_leaves=sum(visible(D.objects[x['name']])for x in data['triangular_first_leaves']),seed_leaves=n2,root_branches=n3)
    result['stage'][t]=row
    for record in data['lateral_roots']:
        o=D.objects[record['name']]
        if not visible(o):continue
        q=tube(o,6);u=float(np.linalg.norm(q[0]-np.asarray(record['anchor'])))*1000.
        assert u<.0003 and depth+.001>=record['depth']*1000.,(t,record,u,depth)
        centre,radius=surface_proximity(q[0],rings(tap,8));assert centre<radius+.05,(t,o.name,centre,radius)
        result['roots'].append(dict(frame=t,name=o.name,attachment_gap_mm=u,centreline_distance_mm=centre,parent_wood_radius_mm=radius))
    for record in data['cotyledons']:
        o=D.objects[record['name']]
        if not visible(o):continue
        ob=o.evaluated_get(g)
        # The first row is the narrow seat; the Solidify modifier only
        # appends the duplicate surface after the authored blade points.
        seating=points_world(ob)[:9].mean(0);centre,radius=surface_proximity(seating,rings(axes[primary_axis['asset']],16))
        result['seed_leaf_seats'].append(dict(frame=t,name=o.name,centreline_distance_mm=centre,parent_wood_radius_mm=radius))
    for record in data['triangular_first_leaves']:
        o=D.objects[record['name']]
        if not visible(o):continue
        stalk=tube(D.objects[record['stalk']],6)
        centre,radius=surface_proximity(stalk[0],rings(axes[primary_axis['asset']],16))
        assert centre<radius+.25,(t,o.name,centre,radius)
        result['triangular_leaf_seats'].append(dict(frame=t,name=o.name,centreline_distance_mm=centre,parent_wood_radius_mm=radius))
    for record in data['leaf_instances']:
        o=D.objects[record['name']]
        if not visible(o):continue
        seating=np.asarray(o.evaluated_get(g).matrix_world.translation)
        centre,radius=surface_proximity(seating,rings(axes[record['shaft']],16))
        result['true_leaf_seats'].append(dict(frame=t,name=o.name,centreline_distance_mm=centre,parent_wood_radius_mm=radius))

    print('ORIGIN PHASE',t,row,flush=True)
s=result['stage']
assert not s[12]['primary_root_visible'] and s[14]['primary_root_visible'] and s[14]['primary_depth_mm']<3.0 and not s[14]['visible_shaft_sections']
assert s[38]['visible_shaft_sections'] and s[38]['seed_leaves']==0
assert s[64]['seed_leaves']==2 and s[64]['true_leaves']==0
assert s[82]['triangular_first_leaves']==2 and not s[82]['true_leaves'] and not s[168]['triangular_first_leaves']
assert 2<=s[104]['true_leaves']<10 and s[104]['seed_leaves']==2
assert s[168]['true_leaves']==10 and s[168]['visible_shaft_sections']==7 and s[168]['root_branches']==10 and s[168]['seed_leaves']==0
assert not s[168]['wing_visible']
b.frame_set(168)
for item in data['axes']:
    o=D.objects[item['origin']].evaluated_get(g);p=points_world(o)
    target=prior[item['asset']]
    gap=float(np.max(np.linalg.norm(p-target,axis=1))*1000)
    assert gap<.0002,(o.name,gap)
    result['axes'].append(dict(name=o.name,source=item['asset'],vertices=len(p),maximum_world_gap_mm=gap))
for item in data['leaf_instances']:
    o=D.objects[item['name']].evaluated_get(g)
    key=(item['variant'],item['asset_host'],tuple(item['asset_index']))
    M,A=prior_leaves[key];T=np.asarray(o.matrix_world)
    P=np.array([v.co[:]for v in o.data.vertices],dtype='f')
    assert len(P)==len(A)==3965 and np.array_equal(P,A)
    new=P@T[:3,:3].T+T[:3,3];old=A@M[:3,:3].T+M[:3,3]
    max_gap=float(np.linalg.norm(new-old,axis=1).max()*1000)
    assert max_gap<.0002,(o.name,max_gap)
    result['leaves'].append(dict(name=o.name,variant=item['variant'],vertices=len(P),socket_error_mm=float(np.linalg.norm(T[:3,3]-M[:3,3])*1000),maximum_world_gap_mm=max_gap))
actual=b.camera.evaluated_get(g);mm=np.asarray(actual.matrix_world)
assert actual.data.lens==old_lens
g0=float(np.abs(optical-mm).max());assert g0<.000002
result['handoff']=dict(original_frame=1,origin_frame=168,camera_matrix_max_delta=g0,lens_mm=old_lens,
    exact_inherited_leaf_meshes=10,stem_sections=7,max_stem_vertex_gap_mm=max(o['maximum_world_gap_mm']for o in result['axes']),
    max_first_leaf_vertex_gap_mm=max(o['maximum_world_gap_mm']for o in result['leaves']),max_traced_lateral_attachment_gap_mm=max(o['attachment_gap_mm']for o in result['roots']))
(out/'origin-readback.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('VERIFIED ORIGIN HANDOFF',result['handoff'],flush=True)
