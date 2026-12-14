"""Paired Buds | read transformed instances out of the reopened native file.
The independent checks use world positions, not viewport lengths or unposed guides.
"""
import bpy,sys,json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from mathutils.kdtree import KDTree
base=Path(__file__).resolve().parent;out=Path(sys.argv[-1]);D=bpy.data
s=bpy.context.scene;g=bpy.context.evaluated_depsgraph_get()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as fh:
        while z:=fh.read(1048576):h.update(z)
    return h.hexdigest()
def ev(ob):return ob.evaluated_get(g)
def xyz(o):
    data=o.data;a=np.empty(len(data.vertices)*3,dtype='f')
    data.vertices.foreach_get('co',a)
    M=np.asarray(o.matrix_world)
    return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def read(o,name):
    a=np.empty(len(o.data.vertices)*3,'f')
    o.data.attributes[name].data.foreach_get('vector',a)
    return a.reshape(-1,3).astype(float)
def mag(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(mag(v),1.e-15)[...,None]
def step(v):
    a=np.clip(v,0.,1.);return a*a*(3.-2.*a)
def dist(a,b):return float(np.linalg.norm(a-b))
def maximum(v):return max(v or [0.])
def sep(v):return np.transpose(v)
st=D.objects['First green | extending wood'];ob=D.objects['Opposite | scales at the leaf bases']
old=D.objects['First green | four pairs to a shoot']
controls=['Haunches around a pair','End of a shoot','Lateral scales','Upper pair']
forms=[D.objects['Opposite | '+k] for k in controls]
assert len(D.collections['27 | Opposite · scale and node masters'].objects)==4
memo=json.loads(D.texts['First green | new wood ledger'].as_string())
root=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
sleeve=[(D.objects[q['stem']],D.objects['Opposite | flower stalk shoulder %02d'%q['site']]) for q in root['sites']]
flowers=[D.objects[f['floret']]for q in root['sites']for f in q['flowers']]
assert all(o.parent==p and len(o.data.vertices)==180 for p,o in sleeve)
assert len(flowers)==177 and len(sleeve)==15
log=dict(sha256=digest(Path(D.filepath)),parent=s['parent_maple_sha256'],commit=s['pb_base_commit'],
    modules={},templates={},frames={},sockets=len(ob.data.vertices),receptacles=len(flowers),sprays=len(sleeve))
for name in ('paired_buds.py','bud_forms.py','bud_nodes.py','bud_joins.py','bud_lenses.py','first_green_utils.py','refocus.py','tapered_joints.py'):
    data=D.texts['Opposite | '+name].as_string().rstrip()
    assert data==(base/name).read_text().rstrip()
    log['modules'][name]=hashlib.sha256(data.encode()).hexdigest()
import bmesh
assert s['pb_rims_closed']
for o in forms[:2]+[b for a,b in sleeve]:
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges),o.name
    bm.free()
log['closed_guides']=len(sleeve)+2
for i,o in enumerate(forms):
    row=dict(vertices=len(o.data.vertices),faces=len(o.data.polygons))
    if i>1:
        assert o['scale_pairs']==5 and o['fringe']==90
        row.update(scale_pairs=5,edge_hairs=90)
    log['templates'][o.name]=row
refs={}
for f in flowers:refs[f.data.name]=f
assert len(refs)==10
for f in refs.values():
    basis=f.data.shape_keys.key_blocks[0];extra=f.data.shape_keys.key_blocks['Paired Buds | the narrow neck below the sepals']
    def get(key):
        a=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',a);return a.reshape(-1,3).astype(float)
    A,B=get(basis),get(extra)
    assert np.array_equal(A[45:],B[45:])
    assert float(np.max(np.abs(A[:45,:2].reshape(5,9,2).mean(1)-B[:45,:2].reshape(5,9,2).mean(1))))<2.e-8
    assert (mag(B[:9,:2]).mean()/mag(A[:9,:2]).mean())>1.95
ix,open0,ends=sep(read(ob,'pb_site'))
out0=read(ob,'pb_out')
scale,lag,right=sep(read(ob,'pb_form'))
assert np.array_equal(ix.astype(int),(np.arange(216)[:,None]*120+8*np.repeat(memo['sockets'],2)[None,:]).ravel())
assert len(ix)==1728 and int(ends.sum())==432 and int(right.sum())==864
q=ix.astype(int)//8
lens=[next(o for o in s.objects if o.name.startswith(i+' ·'))for i in ('AO','AP','AQ','AR','AS','AT')]
def plant(t):
    s.frame_set(t);bpy.context.view_layer.update()
    data=dict(camera_offset_mm={})
    live=[];cloak=[];clasp=[]
    for p,cap in sleeve:
        assert cap.hide_render==p.hide_render and cap.hide_viewport==p.hide_viewport
        if cap.hide_render:continue
        a=ev(p);b=ev(cap)
        first_ring=xyz(a)[:5].mean(0)
        anchor=np.array(b.matrix_world@V(cap['birth_ring']))
        live.append(1000*dist(first_ring,anchor))
        cloak.append(1000*dist(np.array(a.matrix_world.translation),np.array(b.matrix_world.translation)))
    for bud in flowers:
        if bud.hide_render:continue
        join=1000*dist(np.array(ev(bud).matrix_world.translation),np.array(ev(bud.parent).matrix_world.translation))
        clasp.append(join)
    data.update(peduncles=len(live),peduncle_center_max_mm=maximum(live),peduncle_parent_max_mm=maximum(cloak),
        visible_florets=len(clasp),flower_origin_max_mm=maximum(clasp))
    assert maximum(live+clasp+cloak)<.002,(t,maximum(live),maximum(clasp),maximum(cloak))
    for a in lens:
        if a.name[:2]in ('AO','AP','AT'):
            if t<2687:continue
            co=V(xyz(ev(st))[a['surface_point']])
        else:
            if not(2470<t<2507):continue
            co=ev(D.objects[a['pb_station']]).matrix_world.translation
        start=co+V(a['pb_center']);cam=ev(a)
        delta=cam.matrix_world.inverted()@start-V((0,0,-cam.data.dof.focus_distance))
        data['camera_offset_mm'][a.name[:2]]=float(delta.length)*1000
    assert max(data['camera_offset_mm'].values(),default=0.)<.01
    log['frames'][t]=data
    if t<2653:
        assert ob.hide_render and ob.hide_viewport
        return
    assert not ob.hide_render and not ob.hide_viewport
    rings=xyz(ev(st)).reshape(-1,8,3);mid=rings.mean(1)
    center=mid[q];az=unit(center-mid[q-1])
    ax=unit(np.cross(np.cross(az,out0),az))
    radii=mag(rings[q,0]-rings[q,4])*.5
    days=t-open0
    swell=step((days+5)/15)
    length=step((days-lag-14)/63)*scale
    supported=(radii>.000064)&(swell>.037)
    bases=center+(.779*ax+.491*az)*radii[:,None]
    masks=[supported&(right>.5)&(ends<.5),supported&(right>.5)&(ends>.5),supported&(length>.000034)&(ends<.5),supported&(length>.000034)&(ends>.5)]
    pts=[center,center,bases,bases]
    trees=[];counts=[set() for _ in forms];errors=[];angles=[];gauges=[];margins=[];bpoints=[];leafcount=other=0
    for k,mask in enumerate(masks):
        tree=KDTree(max(1,int(mask.sum())))
        for i in np.flatnonzero(mask):tree.insert(V(pts[k][i]),int(i))
        tree.balance();trees.append(tree)
    for inst in g.object_instances:
        if not inst.is_instance or not inst.parent:continue
        parent=inst.parent.original
        if parent==old:
            if inst.object.name.startswith('Leaf ·'):leafcount+=1
            elif inst.object.name.startswith('Valves |'):other+=1
        if parent!=ob:continue
        fi=forms.index(inst.object.original)
        M=inst.matrix_world
        _,i,r=trees[fi].find(M.translation)
        assert i not in counts[fi] and masks[fi][i],(t,fi,i,r)
        counts[fi].add(i);errors.append(r*1000.)
        gauges.append(1000*abs(float(M.col[2].xyz.length)-(length[i]if fi>=2 else radii[i]*swell[i])))
        angles.append(math.degrees(V(az[i]).angle(M.col[2].xyz)))
        if fi>=2:
            angles.append(math.degrees(V(ax[i]).angle(M.col[0].xyz)))
            v=np.array(M.translation)-center[i]
            margins.append(float(1000.*(radii[i]-mag(v-az[i]*v.dot(az[i])))))
            bpoints.append((i,float(M.col[2].xyz.length)*1000.))
    assert [len(z)for z in counts]==[int(k.sum())for k in masks],(t,[len(z)for z in counts],[int(k.sum())for k in masks])
    target=memo['ring_count']*s['fg_line']+6
    diameter=mag(rings[target]-mid[target]).mean()*2000.
    data.update(instances=[len(z)for z in counts],expected=[int(k.sum())for k in masks],new_leaves=leafcount,replaced_scale_instances=other,
      node_offset_mm=maximum(errors),axial_error_degrees=maximum(angles),dimension_error_mm=maximum(gauges),
      insertion_depth_min_mm=min(margins,default=None),second_pair_diameter_mm=float(diameter),
      second_pair_bud_lengths_mm=[round(v,6)for i,v in sorted(bpoints)if i//2==s['fg_line']*4+1])
    print('OPPOSITE',t,data['instances'],data['new_leaves'],other,maximum(errors),maximum(gauges),maximum(angles),data['second_pair_bud_lengths_mm'],flush=True)
    assert maximum(errors)<.004 and maximum(gauges)<.001 and maximum(angles)<.12,(t,data)
    if margins:assert min(margins)>0.
    if t==2772:
        assert [len(z) for z in counts]==[648,216,1296,432] and leafcount==1728 and other==0
for t in (2479,2486,2495,2551,2645,2666,2687,2705,2720,2740,2772):plant(t)
r=log['frames']
assert r[2486]['visible_florets']==r[2666]['visible_florets']==177
assert r[2772]['second_pair_diameter_mm']>r[2705]['second_pair_diameter_mm']
assert len(r[2772]['second_pair_bud_lengths_mm'])==2
assert sum(r[2772]['second_pair_bud_lengths_mm'])>sum(r[2705]['second_pair_bud_lengths_mm'])
log['scope']='The native object instances and old matrices are read after animation and wind. Offsets compare centres to computed positions, not a physical plant or a proof of all clearances. Insertion depth uses the live cylindrical radius at a ring, not a Boolean-union test.'
(out/'paired_buds.json').write_text(json.dumps(log,indent=2,ensure_ascii=False))
print('PASS OPPOSITE',log['sha256'])

