"""Geometric, cortex field and reference identity from the exact two reopened Blender files."""
from pathlib import Path
import bpy,hashlib,sys,json,numpy as np
NS='Maple | Through the Grain · '
D=bpy.data;W=bpy.context.window;H=Path(__file__).resolve().parent
prev,out=map(Path,sys.argv[sys.argv.index('--')+1:])
B=Path(D.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
L=json.loads(D.texts[NS+'Native ledger'].as_string())
assert sha(prev)==L['parent_sha256'] and not bpy.utils.blend_paths(absolute=False,packed=False)
for u in ('through_grain.py','grain_seams.py','seats.py','first_green_utils.py'):
    assert D.texts[NS+u].as_string().rstrip()==(H/u).read_text().rstrip()
C=D.collections[L['wood']['reference_collection']]
assert C.hide_render and all(o.hide_render for o in C.objects)and len(C.objects)==5
def s0():
    return D.scenes['Maple | Between the Lobes']
def o0():
    return D.scenes['Maple | Where the Wing Fell · origin']
def strips():
    T=D.scenes['Maple | One continuous life']
    return T.frame_end,[(s.scene.name,s.scene_camera.name,s.frame_final_start,s.frame_final_end)for s in sorted(T.sequence_editor.sequences,key=lambda q:q.frame_start)]
first=strips();assert first[0]==3287 and [list(a[2:])for a in first[1]]==[[1,168],[168,3288]]
def light():
    D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[n].objects])
    D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def native(s,t):
    W.scene=s
    if s==o0():W.view_layer=s.view_layers['Above the soil']
    s.frame_set(t);return bpy.context.evaluated_depsgraph_get()
def paths(m,n):
    x=m.attributes.get(n)
    q=np.zeros((len(m.vertices),3 if n=='outer_grain'else 1),'f')
    if x is not None:x.data.foreach_get('vector'if n=='outer_grain'else'value',q.ravel())
    return q
def body(k,g,attr=True):
    e=D.objects[k].evaluated_get(g);m=e.data
    a=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',a)
    W=np.asarray(e.matrix_world);p=a.reshape(-1,3)@W[:3,:3].T+W[:3,3]
    f={n:paths(m,n)for n in L['wood']['cortex_fields']}if attr else {}
    return p,f
def mm(x):
    return float(np.linalg.norm(x,axis=-1).max()*1000.)
light();stages=(1,18,48,90,104,180,365,500,760,1260,1801,2450,2972,3004,3098)
actors=L['wood']['preserved_stems']
summary=dict(parent_sha256=sha(prev),master_sha256=sha(B),original_scene_strips=first,dates=[],material_fields=L['wood']['cortex_fields'])
stored={};total=0.
for t in stages:
    g=native(s0(),t)
    old=[body(d['reference'],g)for d in actors]
    new=[body(d['axis'],g)for d in actors]
    assert [len(a[0])for a in old]==[len(a[0])for a in new]==[144,192,192,192,192]
    fields=[];suppressed=0
    for j,(x,y)in enumerate(zip(old,new)):
        original_faces=len(D.objects[actors[j]['reference']].evaluated_get(g).data.polygons)
        new_faces=len(D.objects[actors[j]['axis']].evaluated_get(g).data.polygons)
        hidden=len(actors[j]['suppressed_inner_caps'])if t>=104 else 0
        assert original_faces-new_faces==hidden,(t,actors[j]['axis'],original_faces,new_faces,hidden)
        suppressed+=hidden
        P,F=x;Q,U=y
        lower=64 if j else 0;upper=-64 if j<4 else None
        assert mm(P[lower:upper]-Q[lower:upper])<.00015,(t,j,'outside the repair')
        if t<=24:assert mm(P-Q)<.00015,(t,j,'same at original handoff')
        shift=mm(P.reshape(-1,16,3).mean(1)-Q.reshape(-1,16,3).mean(1))
        assert shift<.015,(t,j,shift)
        total=max(total,shift)
        stored[t,actors[j]['axis']]=x
        if j==len(actors)-1:continue
        px,ps=old[j+1];py,qs=new[j+1]
        a=mm(P[-16:]-px[:16]);b=mm(Q[-16:]-py[:16])
        skin={}
        for n in summary['material_fields']:
            aa=float(np.abs(F[n][-16:]-ps[n][:16]).max());bb=float(np.abs(U[n][-16:]-qs[n][:16]).max())
            if t>=104:assert bb<.0004,(t,j,n,aa,bb)
            skin[n]=dict(before=aa,after=bb)
        def slope(U,V,L0,L1):
            a0=U[-32:-16];a1=U[-16:];c0=V[:16];c1=V[16:32]
            A=a0-a0.mean(0);B=a1-a1.mean(0);C=c0-c0.mean(0);D1=c1-c1.mean(0)
            return float(np.linalg.norm((B-A)/L0-(D1-C)/L1,axis=1).max())
        la=float(np.linalg.norm(P[-32:-16].mean(0)-P[-16:].mean(0)))
        lb=float(np.linalg.norm(px[:16].mean(0)-px[16:32].mean(0)))
        e0=slope(P,px,la,lb);e1=slope(Q,py,la,lb)
        if t>=104:assert b<.0009 and e1<.00009,(t,j,a,b,e0,e1)
        fields.append(dict(parent=actors[j]['axis'],continuation=actors[j+1]['axis'],before_max_vertex_gap_mm=a,after_max_vertex_gap_mm=b,shader_channel_gap=skin,
                           before_radial_tangent_disagreement=e0,after_radial_tangent_disagreement=e1))
    summary['dates'].append(dict(frame=t,joints=fields,suppressed_inner_caps=suppressed))
    print('GRAIN JOINT CHECK',t,[(round(x['before_max_vertex_gap_mm'],5),round(x['after_max_vertex_gap_mm'],6))for x in fields],flush=True)
firstO={}
ls=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
for t in (45,96,118,168):
    g=native(o0(),t)
    for x in ls['axes']:
        if x['emerges']<=t:firstO[t,x['origin']]=body(x['origin'],g,False)[0]
print('GRAIN ABOUT TO COMPARE THE EXACT SEALED DEPENDENCY',flush=True)
bpy.ops.wm.open_mainfile(filepath=str(prev),load_ui=False,use_scripts=False);W=bpy.context.window
assert strips()==first
light();db=[];os=[]
for t in stages:
    g=native(s0(),t)
    for x in actors:
        n=x['axis'];P,F=stored[t,n];Q,U=body(n,g)
        delta=mm(P-Q)
        assert delta<.0002,(t,n,delta)
        for k in summary['material_fields']:assert np.abs(F[k]-U[k]).max()<.0004,(t,n,k)
        db.append(delta)
for t in (45,96,118,168):
    g=native(o0(),t)
    for (f,n),q in firstO.items():
        if f==t:
            delta=mm(q-body(n,g,False)[0]);assert delta<.0002,(t,n,delta);os.append(delta)
summary.update(dict(original_reference_pose_comparisons=len(db),original_reference_max_mm=max(db),origin_pose_comparisons=len(os),original_origin_axis_max_mm=max(os),
                    maximum_centreline_shift_mm=total,old_hidden_ghosts_are_never_rendered=True))
out.write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print('GRAIN EXACT NATIVE CHECKS PASS',len(db),max(db),len(os),max(os),total,flush=True)
