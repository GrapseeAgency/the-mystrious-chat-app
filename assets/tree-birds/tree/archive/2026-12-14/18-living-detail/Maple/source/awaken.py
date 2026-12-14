"""Track joining centres, new members and their opening organs on a re-opened First Green."""
from pathlib import Path
import sys,hashlib,json,math
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from first_green_utils import *
from mathutils.kdtree import KDTree
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
embedded={}
for name in ('first_green.py','leader.py','first_green_utils.py','scale_buds.py','valves.py','flowering.py','cork.py','close_focus.py'):
    master_src=D.texts['First green | '+name].as_string().rstrip()
    disk_src=Path(__file__).resolve().with_name(name).read_text().rstrip()
    assert master_src==disk_src,name
    embedded[name]=hashlib.sha256(master_src.encode()).hexdigest()
ledger=json.loads(D.texts['First green | new wood ledger'].as_string())
old,wood,field=(D.objects[ledger[k]] for k in ('source','stem','station'))
focus=first(s.objects,'AD ·')
shoot=first(s.objects,'AE ·');last=first(s.objects,'AF ·')
floret=first(s.objects,'AG ·')
site=D.objects['Acer | cohort stations 4']
post=field.copy();post.modifiers.remove(post.modifiers[-1]);s.collection.objects.link(post)
pre=site.copy();pre.modifiers.remove(pre.modifiers[-1]);s.collection.objects.link(pre)
info=ledger['points'];n=len(info);nr=ledger['ring_count'];nw=ledger['width'];sockets=ledger['sockets']
idx=s['fg_bud'];launch=focus['break'];line=s['fg_line'];picked=info[line];num=len(field.data.vertices)
assert nr==15 and nw==8 and n==s['fg_shoot_count'] and num==s['fg_tip_leaves']==8*n
assert len(set(r['source_shoot']for r in info))==s['fg_anchors']
assert len(wood.data.vertices)==nr*n*nw
assert np.array_equal(np.tile(np.repeat(sockets,2),n),read(field,'fg_socket'))
old_id=read(old,'shoot_id')
ix=np.array([r['base']for r in info],int)
for k,r in enumerate(info):
    assert r['line']==k and r['first_vertex']==k*nr*nw
    assert np.all(old_id[r['base']:r['base']+nw]==r['source_shoot'])
def xyz(o):
    q=o.evaluated_get(d);m=q.data
    pos=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',pos)
    M=np.array(q.matrix_world)
    return pos.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def focus_delta(cam,origin):
    ev=cam.evaluated_get(d);delta=ev.matrix_world.inverted()@V(origin)
    return [round(float(v),5)for v in delta]
def dist(v):return np.linalg.norm(v,axis=-1)
def delta(v):return float(np.max(dist(v))*1000)
def size(m):return [round(1000.*m.col[k].xyz.length,5)for k in range(3)]
def find_near(p,tol=.000013):return bool((p-aim).length<tol)
finfo={};holder={};active={};track={}
pollen=D.collections['18 | Under the leaves · bloom and flight']
flower=D.objects['Calyx 07/00'];seat=D.objects[floret['socket']]
buds=sorted([a for a in pollen.objects if a.name.startswith('Calyx ')],key=lambda o:o.name)
assert len(buds)==s['bloom_count'] and len(set(q.data for q in buds))==10
assert all(q.data.attributes.get('fg_petal')for q in buds)
assert all(q.parent.name.startswith('Stigma seat ')for q in buds)
palette=sorted(D.collections['07 | Inherited leaf palette · hidden in scene'].objects,key=lambda o:o.name)
assert len(palette)==19
for o in palette:
    g=raw(o);f=raw(o,'First green | the concertina opens')
    assert np.array_equal(f[526:582],g[526:582])and np.array_equal(f[0],g[0])
    assert np.max(np.abs(g-f))>.003
for t in (2471,2478,2482,2486,2492,2497,2506,2563,2645,2666):
    s.frame_set(t)
    present=[o for o in buds if not o.hide_render and not o.hide_viewport and o.scale.x>.02]
    contact=max([(o.matrix_world.translation-o.parent.matrix_world.translation).length for o in present]+[0.])
    centre=flower.data.shape_keys.key_blocks['First green | sepals recurve after opening'].value
    finfo[t]=dict(above_two_percent_scale=len(present),max_error_mm=round(1000.*contact,7),
        hero_scale=round(flower.scale.x,5),hero_recurvature=round(centre,5),hero_in_lens=focus_delta(floret,seat.matrix_world.translation))
    assert contact<.000002
print('FLOWER',[(t,r['above_two_percent_scale'],r['hero_recurvature'])for t,r in finfo.items()],flush=True)
assert finfo[2486]['above_two_percent_scale']>135 and not finfo[2506]['above_two_percent_scale']
assert finfo[2492]['hero_recurvature']>finfo[2482]['hero_recurvature']
for t in sorted(set((2645,2650,2652,2659,2666,2672,2680,2693,2704,2718,2727,2755,2772)) | {round(launch)+i for i in (-3,0,4,7,10,17,27)}):
    s.frame_set(t)
    if t<2651:assert wood.hide_viewport and wood.hide_render
    else:assert not wood.hide_viewport and not wood.hide_render
    pre0=xyz(pre)[idx];aim=V(pre0)
    pin=xyz(focus.parent)[0]
    tr=delta(pin-pre0)
    assert tr<.01,(t,tr)
    calc=focus_delta(focus,pre0)
    if t>=2651:
        p=xyz(post)
        parent=xyz(old)
        prev=parent[ix[:,None]+np.arange(nw)[None,:]]
        bends=prev.mean(1)
        actual=xyz(wood).reshape(n,nr,nw,3)
        rings=actual.mean(2)
        error1=delta(bends-rings[:,0])
        at=np.repeat(rings[:,sockets,:],2,axis=1).reshape(-1,3)
        error2=delta(p-at)
        length=dist(np.diff(rings,axis=1)).sum(1)
        dia=dist(actual[:,0]-rings[:,0,None]).mean(1)*2000.
        prior_width=dist(prev-bends[:,None]).mean(1)*2000.
        active[t]=dict(centres=len(bends),socket_count=len(p),parent_error_mm=round(error1,7),pair_error_mm=round(error2,7),
           live_over_10mm=int(np.sum(length>.01)),total_new_metres=round(float(length.sum()),5),
           observed_length_mm=round(float(length[line])*1000,4),observed_basal_diameter_mm=round(float(dia[line]),5),
           last_years_tip_mm=round(float(prior_width[line]),5),anchor=focus_delta(shoot,bends[line]),
           tips=focus_delta(shoot,rings[line,-1]),upper_pair=focus_delta(last,rings[line,-1]))
        assert error1<.04 and error2<.04,(t,error1,error2)
        tree=KDTree(num)
        for j,pt in enumerate(p):tree.insert(V(pt),j)
        tree.balance()
    here=[];errors=[];valves=[];tips=[]
    for rec in d.object_instances:
        if not rec.is_instance or not rec.parent:continue
        root=rec.parent.original
        if root!=field and root!=site:continue
        o=rec.object;name=o.name;m=rec.matrix_world
        if root==field and name.startswith('Leaf ·'):
            _,j,r=tree.find(m.translation)
            errors.append(r*1000.)
        if root==site and find_near(m.translation):
            if name.startswith('Valves |'):
                valves.append((name,round(m.col[1].xyz.length,6)))
                tips.append(m.col[1].xyz.normalized())
            elif name.startswith('Leaf ·'):here.append((name,size(m)))
    angle=math.degrees(tips[0].angle(tips[1])) if len(tips)==2 else None
    holder[t]=dict(lens_offset_xyz=calc,anchor_error_mm=round(tr,6),valves=valves,opening_degrees=angle,leaf_scales_mm=here)
    if t>=2651:
        active[t]['new_leaves']=len(errors);active[t]['new_leaf_origin_max_mm']=round(float(max([0.]+errors)),7)
        assert max([0.]+errors)<.01
    print('CHECK',t,len(valves),angle,here[:1],active.get(t,{}).get('observed_length_mm'),len(errors),flush=True)
assert len(holder[round(launch)-3]['valves'])==2 and not holder[round(launch)-3]['leaf_scales_mm']
assert holder[round(launch)+7]['opening_degrees']>67.
assert not holder[round(launch)+17]['valves'] and len(holder[round(launch)+27]['leaf_scales_mm'])==1
assert active[2772]['live_over_10mm']==n and active[2772]['new_leaves']==num
assert active[2772]['observed_length_mm']>160 and active[2772]['observed_basal_diameter_mm']>active[2666]['observed_basal_diameter_mm']
assert active[2772]['last_years_tip_mm']>active[2652]['last_years_tip_mm']
result=dict(embedded_authoring_modules_sha256_without_final_whitespace=embedded,master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),shoots=n,primary=s['fg_anchors'],sockets=num,
     moving_branch=picked,actual_length_and_sockets=active,tracked_bud=idx,break_at=launch,
     opening=holder,flowers=finfo,calyx_count=len(buds),blade_templates=len(palette),
     scope='Checks sampled centres and instance transforms after Blender evaluation, not all surface clearances. Diameter is twice the mean radial distance across eight points including wind deformation. The fifth flush is the last modelled.')
(out/'first_green.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print('PASS GREEN',n,num,len(active),flush=True)
