"""Native readback of earlier branch elongation, exact owner leaf slots, and the signed handoff."""
import bpy,sys,hashlib,json,numpy as np
from pathlib import Path
D=bpy.data;W=bpy.context.window
NS='Maple | Finding the Crown · '
SRC='finding_crown_native_origin';DST='finding_crown_attached_origin';SCALE='finding_crown_live_reach'
P,R=map(Path,sys.argv[sys.argv.index('--')+1:]);H=Path(__file__).resolve().parent
M=Path(D.filepath);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
L=json.loads(D.texts[NS+'Native growth ledger'].as_string())
assert L['parent_sha256']==h(P) and not bpy.utils.blend_paths(absolute=False,packed=False)
for k in ('finding_crown.py','crown_shoots.py','first_green_utils.py','seats.py'):
    assert D.texts[NS+k].as_string().rstrip()==(H/k).read_text().rstrip()
def S():return D.scenes['Maple | Between the Lobes']
def O():return D.scenes['Maple | Where the Wing Fell · origin']
def track():
    V=D.scenes['Maple | One continuous life']
    return [(q.scene.name,q.scene_camera.name,q.frame_final_start,q.frame_final_end)for q in sorted(V.sequence_editor.sequences,key=lambda n:n.frame_start)]
TT=track()
assert [q[2:]for q in TT]==[(1,168),(168,3288)]
def clean():
    D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[n].objects])
    D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def pose(s,t):
    W.scene=s
    if s==O():W.view_layer=s.view_layers['Above the soil']
    s.frame_set(t);return bpy.context.evaluated_depsgraph_get()
def body(o,d):
    z=o.evaluated_get(d);x=z.data;v=np.empty(3*len(x.vertices),'f');x.vertices.foreach_get('co',v)
    A=np.asarray(z.matrix_world);p=v.reshape(-1,3)@A[:3,:3].T+A[:3,3]
    return p,x
def pix(m,name,kind='vector'):
    a=m.attributes[name];cols=3 if kind=='vector'else 1
    x=np.empty(cols*len(a.data),'f');a.data.foreach_get(kind,x)
    return x.reshape(-1,cols)[0]
def gap(a,b):
    return float(np.linalg.norm(a-b,axis=-1).max()*1000.)
def size(a):
    return float(np.linalg.norm(np.diff(a.reshape(-1,16,3).mean(1),axis=0),axis=1).sum()*1000.)
def visible_at_render(o,t):
    a=o.animation_data.action if o.animation_data else None
    curve=a.fcurves.find('hide_render') if a else None
    return float(curve.evaluate(t))<.5 if curve else not o.hide_render
def points_copy(o):
    g=o.copy();S().collection.objects.link(g);g.modifiers.remove(g.modifiers[-1]);W.view_layer.update();return g
rows=L['branch_rows'];published={e['id']:e for e in rows if e['days']}
assert set(published)==set(L['edited_ids'])
X=json.loads(D.texts[L['owner_source']].as_string())['pairs']
which={r['id']:[i for i,x in enumerate(X)if x[1]==r['id']]for r in rows}
want=sorted({t for r in rows if r['days']for t in (r['birth'],r['birth']+3,r['birth']+5,r['birth']+r['days'])})
with_leaves=sorted({z['birth']+3 for z in rows if z['days']and which[z['id']]})
with_leaves=with_leaves[::2]
orig_dates=(1,300,760,1801,2972,3004)
begin=[]
kin={}
leaf={}
future={}
clean();W.scene=S();B=D.objects[L['seats']['object']];J=points_copy(B)
for t in want:
    g=pose(S(),t)
    fetch=[z for z in rows if z['birth']<=t<=z['finish']]
    for z in fetch:
        n=D.objects[z['name']];p,q=body(n,g)
        src=pix(q,SRC);dst=pix(q,DST);u=float(pix(q,SCALE,'value')[0])
        assert np.isfinite(p).all() and .07<=u<=1.0001
        kin[t,z['id']]=dict(points=p,src=src,dst=dst,reach=u)
    if t in with_leaves:
        pts,_=body(J,g);assert len(pts)==len(X)
        eye={z['id']:pts[which[z['id']]]for z in fetch if which[z['id']]}
        leaf[t]=eye
    if any(z['birth']==t for z in published.values()):
        print('CROWN NATIVE POSE',t,len(fetch),len(leaf.get(t,{})),flush=True)
visibility={}
for t in orig_dates:
    g=pose(S(),t)
    visibility[t]={z['name']:visible_at_render(D.objects[z['name']],t) for z in rows}
    wanted=[n for n,show in visibility[t].items() if show]
    # Before the corrected shoots exist, verify the actual visible parent wood.
    # Hidden wood has no rendered pose, and object-info dependencies can make
    # Blender return different stale world matrices for pre-birth objects.
    if t==1:
        n=[o.name for o in D.collections['Source woody axes'].objects if visible_at_render(o,t)]
        assert n and not wanted
        wanted=sorted(n)
    future[t]={n:body(D.objects[n],g)[0]for n in wanted}
    pts,_=body(J,g);assert len(pts)==len(X)
    future[t]['seat-all']=pts
j0=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
origin={}
for t in (56,94,118,168):
    g=pose(O(),t)
    for n in j0['axes']:
        if t>=n['emerges']:origin[t,n['origin']]=body(D.objects[n['origin']],g)[0]
C0=h(M)
bpy.ops.wm.open_mainfile(filepath=str(P),load_ui=False,use_scripts=False)
W=bpy.context.window;W.scene=S();clean()
assert track()==TT
Y=points_copy(D.objects[L['seats']['object']])
out=dict(master_sha256=C0,parent_sha256=h(P),timeline_unchanged=TT,
 before_and_after=[],registered_leaf_stations=L['seats']['registered_affected'],tree_axes_corrected=len(published),dependent_axes=len(rows)-len(published))
total=0.;max_leaf=0.;N=0
for t in want:
    g=pose(S(),t)
    for z in rows:
        if (t,z['id'])not in kin:continue
        m=kin[t,z['id']];orig,_=body(D.objects[z['name']],g)
        u=m['reach'];src=m['src'];dst=m['dst']
        exp=dst+(orig-src)*u
        # At the exact end of an envelope the modifier is strictly disabled.
        if t>=z['finish']:exp=orig
        dx=gap(m['points'],exp)
        assert dx<.012,(t,z['id'],dx)
        total=max(total,dx)
        if z['days']and t in (z['birth'],z['birth']+3,z['birth']+5,z['birth']+z['days']):
            a=size(orig);b=size(m['points'])
            if t==z['birth']:assert b<a*.43 and a>2.,(z['id'],t,a,b)
            if t==z['birth']+5:assert b<a*.71,(z['id'],t,a,b)
            if t==z['birth']+z['days']:assert abs(a-b)<.012,(z['id'],t,a,b)
            out['before_and_after'].append(dict(id=z['id'],cohort=z['cohort'],frame=t,age_frames=t-z['birth'],prior_length_mm=a,new_length_mm=b,
                initial_wood_date=z['birth'],finish=z['birth']+z['days'],previous_scale_to_written_length=1.0,new_native_growth=u,
                maximum_point_world_delta_from_same_affine_mm=dx))
    if t in leaf:
        old,_=body(Y,g)
        for j,b in leaf[t].items():
            m=kin[t,j];Z=old[which[j]]
            row=next(q for q in rows if q['id']==j)
            v=Z if t>=row['finish']else m['dst']+(Z-m['src'])*m['reach']
            d0=gap(v,b);assert d0<.018,(t,j,d0)
            max_leaf=max(max_leaf,d0);N+=len(v)
assert N>0
old0=0.
for t,p0 in future.items():
    g=pose(S(),t)
    assert visibility[t]=={n:visible_at_render(D.objects[n],t)for n in visibility[t]},t
    for n,a in p0.items():
        if n!='seat-all':assert visible_at_render(D.objects[n],t),(t,n)
        b,_=body(Y if n=='seat-all'else D.objects[n],g)
        delta=gap(a,b);assert delta<.005,(t,n,delta)
        old0=max(old0,delta)
older=0.
for (t,n),a in origin.items():
    g=pose(O(),t);b,_=body(D.objects[n],g);delta=gap(a,b)
    assert delta<.005,(t,n,delta)
    older=max(older,delta)
out.update(dict(existing_same_owner_leaf_positions_checked=N,maximum_same_owner_leaf_position_delta_mm=max_leaf,
                max_wood_readback_affine_delta_mm=total,
                earlier_and_settled_shapes_unchanged_to_mm=old0,origin_unchanged_to_mm=older,
                unchanged_calendar_early_and_mature_frames=orig_dates,
                unchanged_render_visibility_observations=sum(len(v) for v in visibility.values()),
                visible_wood_and_all_leaf_lattice_pose_observations=sum(len(v) for v in future.values()),
                unchanged_first_pose_actual_visible_original_wood=len(future[1])-1))
R.write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('CROWN EXACT NATIVE CHECKS PASS',len(published),len(rows),N,total,max_leaf,old0,older,flush=True)
