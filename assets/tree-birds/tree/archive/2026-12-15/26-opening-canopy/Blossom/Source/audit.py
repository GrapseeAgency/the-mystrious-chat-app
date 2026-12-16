"""Independently reopen both models. Check source meshes and live parts, not rendered screenshots."""
import bpy,sys,hashlib,json,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import arr
import numpy as np
D=bpy.data
new=Path(D.filepath).resolve();old,auth,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
receipt=json.loads(auth.read_text())
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(old)==receipt['source_sha256']
m_names=[q['name']for q in receipt['templates']]
poses=[1,22,81,104,127,173,203,217,232,337,442,510,539,547,652,757,843,862,949,967,1072,1177,1282,
       1362,1382,1403,1425,1456,1522,1567,1623,1646,1672,1702]
reduced='--quick' in sys.argv
if reduced:poses=[1,104,127,203,217,539,843,862,949,1425,1456,1567,1646,1702]
supported=['TRUNK','B01','B03','B05','B08','B01.3','B05.1','Fan 01 | B03','Fan 10 | B08',
    'Nurse wood | annual extension and release','Short shoots | nursery forks',
    'Bole | living branch collars','Renewal | wood retained over winter']
supported+=[f'Collar tongue {i:02d}'for i in range(6)]
organ_names=['04 • Leaf fans','06 • Whip and scaffold foliage','07 • Copper terminal flush',
 'Nurse wood | alternating serrate blades','Short shoots | alternate foliage',
 'Fan | alternate blades','Renewal | petioles and blades',
 '02 • Imbricate buds','03 • Axillary clusters','Fan | clustered flowers','Renewal | flowers on last year’s wood','05 • Scattered petals']
all_units={x['name']:np.asarray(x['across'])for x in receipt['templates']}
normals={x['name']:np.asarray(x['normal'])for x in receipt['templates']}
def local_blade_area(o,p,norm):
    m=o.data;m.calc_loop_triangles()
    faces=arr(m.loop_triangles,'vertices',3,'i')
    mask=np.array([m.materials[f.material_index].name.startswith(('Yoshino | leaf flush','Opening Canopy | Yoshino | leaf flush'))for f in m.loop_triangles])
    u,v,w=p[faces[mask]].transpose(1,0,2)
    return float(np.sum(np.abs(np.cross(v-u,w-u)@norm))*.5)

def arrays(p):
    return np.asarray(p,dtype='f').tobytes()
def audit(which):
    d=bpy.data;s=bpy.context.scene
    assert not d.libraries
    sha=[hashlib.sha256() for _ in range(4)]
    count=nv=nk=0;meshes={}
    for o in sorted((q for q in d.objects if q.type=='MESH'),key=lambda t:t.name):
        m=o.data;count+=1;nv+=len(m.vertices);k=m.shape_keys
        for a in sha:a.update(o.name.encode())
        sha[0].update(arr(m.vertices,'co').tobytes())
        sha[0].update(arr(m.loops,'vertex_index',1,'i').tobytes())
        for u in sorted(m.attributes,key=lambda t:t.name):
            if u.name.startswith('opening_canopy_'):continue
            sha[1].update(repr((u.name,u.data_type,u.domain,len(u.data))).encode())
            signature={'FLOAT':('value',1,'f'),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f')}.get(u.data_type)
            if signature:sha[1].update(arr(u.data,*signature).tobytes())
        if k:
            for b in k.key_blocks:
                nk+=1;sha[2].update(repr((b.name,b.frame,b.interpolation)).encode());sha[2].update(arr(b.data,'co').tobytes())
        for m0 in o.modifiers:
            if m0.name.startswith('Opening Canopy |'):continue
            sha[3].update(repr((m0.name,m0.type)).encode())
            if m0.type=='NODES':sha[3].update(m0.node_group.name.encode())
        for m0 in m.materials:
            sha[3].update(m0.name.encode() if m0 else b'-')
    summary=dict(meshes=count,vertices=nv,keys=nk,digests=[x.hexdigest()for x in sha],
                 window=[s.frame_start,s.frame_end,s.render.fps],phone=[s.camera.name,s.render.resolution_x,s.render.resolution_y])
    assert s['revision']==('Opening Canopy' if which=='new' else 'Living Forks')
    P=[]
    for t in poses:
        s.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        if which=='new':
            clock=d.node_groups['Opening Canopy | Local spring phase']
            assert any(n.type=='INPUT_SCENE_TIME' or n.bl_idname=='GeometryNodeInputSceneTime' for n in clock.nodes)
            phase=1.
            for opening,expanded in receipt['schedule']:
                if opening<=t<expanded:phase=(t-opening)/(expanded-opening);break
        else:phase=None
        h=hashlib.sha256()
        cam=s.camera.evaluated_get(dg)
        h.update(arrays(cam.matrix_world));h.update(arrays((cam.data.lens,cam.data.dof.focus_distance,cam.data.dof.aperture_fstop)))
        for k in supported:
            o=d.objects[k].evaluated_get(dg)
            m=o.data
            h.update(arr(m.vertices,'co').tobytes());h.update(arr(m.loops,'vertex_index',1,'i').tobytes())
            h.update(arrays(o.matrix_world))
        # Counts, leaf/flower instance origins and transforms. Shape changes inside
        # the copied leaf prototype do not alter these original sockets.
        fields={k:(0,hashlib.sha256()) for k in organ_names}
        weights={k:0. for k in m_names}
        n_mapped=0
        for i in dg.object_instances:
            if not (i.is_instance and i.parent):continue
            b=i.parent.original.name
            if b.startswith('Pioneer |') and b not in fields:fields[b]=(0,hashlib.sha256())
            if b not in fields:continue
            det=abs(i.matrix_world.to_3x3().determinant())
            if det<1e-12:continue
            template=i.object.original.name
            if template in weights:
                weights[template]+=det**(2./3.)
                n_mapped+=1
            c,q=fields[b]
            q.update(i.object.original.name.encode())
            q.update(arrays(i.matrix_world))
            q.update(np.asarray(i.persistent_id,'i').tobytes())
            fields[b]=(c+1,q)
        fields={k:(n,q.hexdigest())for k,(n,q) in fields.items()}
        shapes={}
        proj=0.
        for k in m_names:
            o=d.objects[k].evaluated_get(dg);m=o.data
            attr=m.attributes.get('opening_canopy_pigment')
            A=arr(attr.data,'value',1)[:,0] if attr else np.zeros(len(m.vertices))
            p=arr(m.vertices,'co')
            proj+=local_blade_area(o,p,normals[k])*weights[k]
            shapes[k]=(p,int(np.count_nonzero(A>1e-6)),float(A.max(initial=0)))
        P.append((t,phase,h.hexdigest(),fields,shapes,proj,n_mapped))
        print('POSE',which,t,phase,'leaves',sum(fields[k][0]for k in fields if k.startswith('Pioneer |')or k in organ_names[:7]),flush=True)
    return summary,P
a,A=audit('new')
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
b,B=audit('old')
assert a==b,(a,b)
res=[]
for n,p in zip(A,B):
    t,f,geom,stats,shapes,proj,n_mapped=n
    tp,_,prior,previous,old_shapes,old_proj,old_mapped=p
    assert t==tp and geom==prior and stats==previous and n_mapped==old_mapped
    if f in (0.,1.):assert abs(proj-old_proj)<1e-6,(t,proj,old_proj)
    board=[]
    for s in receipt['templates']:
        k=s['name'];a,active,pig=shapes[k];p,_,_=old_shapes[k]
        assert a.shape==p.shape and len(a)==s['vertices']
        q=np.linalg.norm(a-p,axis=1)
        max_delta=float(q.max(initial=0))
        # The original stored petiole collar and geometry are also unchanged
        # in evaluation. Authoring confirms exact zero on the separate tube.
        stem=float(q[s['fixed_petiole_indices']].max(initial=0))
        assert stem<1e-8,(t,k,stem)
        if f in (0.,1.):assert max_delta<1e-8 and active==0,(t,k,f,max_delta,active)
        ax=all_units[k]
        width=float(np.ptp(a@ax)/np.ptp(p@ax))
        # The prior blade itself has timed torsion/winter shape keys. A
        # small projected width change can have either sign when that
        # authored surface is already rolled. Report observed widths rather
        # than silently assuming a flat source at every seasonal date.
        assert .15<width<1.035,(t,k,width)
        if not .37<width<=1.001:print('WIDTH_NOTE',t,k,round(width,7),flush=True)
        board.append(dict(template=k,affected_vertices=int(np.count_nonzero(q>1e-7)),
                          pigment_vertices=active,max_pigment=pig,relative_width=width,
                          max_normalized_vertex_motion=max_delta,max_petiole_motion=stem))
    res.append(dict(frame=t,phase=f,fields={k:v[0]for k,v in stats.items()},
                    wood_and_camera_digest=geom,templates=board,mapped_prototype_instances=n_mapped,
                    projected_local_template_area_before=old_proj,projected_local_template_area_after=proj))
assert any(any(q['affected_vertices']>0 for q in r['templates']) for r in res)
out.write_text(json.dumps(dict(source={new.name:H(new),old.name:H(old)},controls=b,samples=res,
    scope='Independent live Blender viewport readback; exact original mesh position and shape-key hashes; native geometry and cameras for selected stems, roots, shoulders and older leaf/flower field transforms; normalized template coordinates for lamina widths and sum of projected template blade areas on the original leaf-local normals, weighted by each active instance scale squared. This is neither screen-space crown cover nor full surface area. Artist-authored morph, not calibrated cell growth or whole-crown collision clearance.'),indent=2,ensure_ascii=False))
print('PASS',new.name,len(res),'dates, traceable original leaf station transforms and exact selected wood',flush=True)
