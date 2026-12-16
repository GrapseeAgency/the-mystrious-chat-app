"""Reopen exact parent and authored leaf pass; prove native motion and intake are the same.
Only original first palmate lamina materials may read a new opening-age channel.
"""
import bpy,sys,numpy as np,hashlib,json
from pathlib import Path
D=bpy.data;W=bpy.context.window
NS='Maple | In the New Leaf · ';PP='new_leaf_native_opening_age'
Mode,Role,Dest=sys.argv[sys.argv.index('--')+1:];J=Path(Dest);new=Path(D.filepath); assert Mode in ('origin','crown') and Role in ('before','after')
digest=lambda a:hashlib.file_digest(a.open('rb'),'sha256').hexdigest()
def F(f):
    return(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in f.keyframe_points])
def head():
    a={}
    for S in D.scenes:
        a[S.name]=dict(range=[S.frame_start,S.frame_end],camera=S.camera.name if S.camera else None,
        cameras={o.name:([list(r)for r in o.matrix_basis],o.data.type,o.data.lens,o.data.ortho_scale,(o.data.shift_x,o.data.shift_y),
              [F(f)for j in (o,o.data) if j.animation_data and j.animation_data.action for f in j.animation_data.action.fcurves])for o in sorted(S.objects,key=lambda x:x.name) if o.type=='CAMERA'},
        strips={k.name:(k.scene.name,k.scene_camera.name if k.scene_camera else None,k.frame_start,k.frame_final_start,k.frame_final_end,k.scene_input)for k in S.sequence_editor.sequences_all if k.type=='SCENE'} if S.sequence_editor else {});
    return a
def native(wanted):
    s=D.scenes['Maple | Where the Wing Fell · origin'];W.scene=s;W.view_layer=s.view_layers['Above the soil']
    O=sorted([o for o in s.objects if o.type=='MESH' and o.name.startswith('Where the Wing Fell | True leaf ')],key=lambda o:o.name);assert len(O)==10
    A={}
    for o in O:
        M=next(m for m in o.data.materials if 'Lamina | two surfaces' in m.name)
        q=M.node_tree.nodes['fg_after_break']
        assert (q.attribute_type,q.attribute_name)==(('OBJECT',PP)if wanted else('INSTANCER','fg_after_break'))
        ch=o.animation_data.action
        val=[F(x)for x in ch.fcurves if x.data_path!='["'+PP+'"]']
        A[o.name]=val
    phases={}
    for f in (78,84,92,101,110,116,124,132,138,146,154,157,162,167):
        s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get(); g=hashlib.sha256();angles=[];obs=0
        for o in O:
            x=o.evaluated_get(dg); g.update(o.name.encode()+bytes([int(x.hide_render)]))
            if x.hide_render:continue
            obs+=1;g.update(np.asarray(x.matrix_world,dtype='<f4').tobytes())
            q=x.to_mesh();v=np.empty(3*len(q.vertices),'<f4');q.vertices.foreach_get('co',v); g.update(v.tobytes());x.to_mesh_clear()
            if wanted:
                days=float(x[PP])-120.
                raw=0. if days>=40.35 or days<-.75 else 1.
                if f>=157:assert raw==0. and days>=40.35
                angles.append(dict(leaf=o.name,authored_animated_age=days,material_has_local_age=wanted,possible_phase_change=bool(raw)))
        # Adjacent seed leaves, triangular pair, previous flights, field
        # and stem are audited by native display transform in their own collections.
        protect=[o for o in s.objects if any(a in o.name for a in ('Triangular first leaf','Seed leaf on the','released blade with its base','Inherited shaft'))]
        assert len(protect)>=15
        for o in sorted(protect,key=lambda o:o.name):
            x=o.evaluated_get(dg);g.update(o.name.encode()+bytes([int(x.hide_render)]))
            if not x.hide_render:g.update(np.asarray(x.matrix_world,dtype='<f4').tobytes())
        phases[str(f)]=dict(fingerprint=g.hexdigest(),count=obs,ages=angles)
        print('LEAF AUDIT ORIGIN',f,obs,flush=True)
    return A,phases
def crown():
    s=D.scenes['Maple | Between the Lobes'];W.scene=s;W.view_layer=s.view_layers['ViewLayer']
    out={}
    for f in (1,23,2698,2982,3004):
        s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();checks=[]
        for q in dg.object_instances:
            if not q.is_instance or not q.parent or not q.object.name.startswith(('Leaf ·','Windrow ·')):continue
            checks.append((q.parent.original.name,q.object.original.name,tuple(q.persistent_id[:4]),np.asarray(q.matrix_world,dtype='<f4').tobytes()))
        g=hashlib.sha256()
        for p,n,t,m in sorted(checks):
            g.update(p.encode()+n.encode()+np.array(t,dtype='<i4').tobytes()+m)
        out[str(f)]=dict(fingerprint=g.hexdigest(),instance_count=len(checks))
        print('LEAF AUDIT CROWN',f,len(checks),flush=True)
    return out
print("LEAF AUDIT ACTIVE",Mode,Role,flush=True)
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')if n in D.collections for o in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
if Mode=='origin':
    head0=head();a,b=native(Role=='after')
    payload=dict(view=head0,curve=a,origin=b)
else:
    payload=dict(crown=crown())
J.write_text(json.dumps(dict(role=Role,mode=Mode,sha256=digest(new),**payload),ensure_ascii=False,indent=2))
print("LEAF AUDIT LEG",Mode,Role,flush=True)
