"""Read both saved bodies independently. No inputs are edited."""
import hashlib,sys,json,math,struct
from pathlib import Path
from collections import Counter
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
N='Yoshino | first leader integration';T='TRUNK';O='Scion | extending apical tip'
G='Original autumn leaves | What Winter Keeps'
OMIT=('first_leader_bark_transition','first_leader_rest_fibres')
BANKS=('03 • Axillary clusters','04 • Leaf fans','Fan | alternate blades','05 • Scattered petals',
       '06 • Whip and scaffold foliage','Nurse wood | alternating serrate blades','Renewal | petioles and blades','Renewal | flowers','Fan | clustered flowers',G)
MESHES=(T,'B01','B03','B05','B08','Bole | living branch collars','Renewal | wood retained over winter',
        'Nurse wood | annual extension and release','Short shoots | nursery forks',*(f'Collar tongue {i:02d}'for i in range(6)))
def digest(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(v,k,n,d='f'):
    a=np.empty(len(v)*n,dtype=d);v.foreach_get(k,a);return a.reshape(-1,n)
def record(H,*vals):
    for v in vals:
        if not isinstance(v,bytes):v=repr(v).encode()
        H.update(struct.pack('<I',len(v)));H.update(v)
def action(H,A):
    record(H,A.name)
    for f in sorted(A.fcurves,key=lambda f:(f.data_path,f.array_index)):
        record(H,f.data_path,f.array_index,f.extrapolation,
          [p.interpolation for p in f.keyframe_points],[(m.type,m.mute)for m in f.modifiers])
        for n in ('co','handle_left','handle_right'):record(H,arr(f.keyframe_points,n,2).tobytes())
def anim(H,id):
    if id.animation_data and id.animation_data.action:action(H,id.animation_data.action)
def copy_static(after):
    global D
    D=bpy.data;S=bpy.context.scene
    h=hashlib.sha256();keys=hashlib.sha256();graphs=hashlib.sha256();cameras=hashlib.sha256()
    np_=nm=nb=0
    assert not bpy.data.libraries
    objs=[]
    for o in sorted(x for x in bpy.data.objects.keys()if x!=N):
        x=D.objects[o];objs.append(o)
        record(h,x.name,x.type,x.parent.name if x.parent else '',x.hide_render,x.hide_viewport,list(sorted(u.name for u in x.users_collection)))
        if x.type!='MESH':
            if x.type=='CAMERA':
                mat=np.asarray(x.matrix_basis,'f').tobytes()
                record(cameras,x.name,mat,x.data.type,x.data.lens,x.data.sensor_width,x.data.sensor_height,
                  x.data.shift_x,x.data.shift_y,x.data.dof.use_dof,x.data.dof.focus_distance,
                  x.data.dof.aperture_fstop,[(q.name,q.type)for q in x.constraints])
                anim(cameras,x);anim(cameras,x.data)
            continue
        m=x.data;nm+=1;np_+=len(m.vertices)
        record(h,m.name,arr(m.vertices,'co',3).tobytes(),arr(m.loops,'vertex_index',1,'i').tobytes(),
            arr(m.polygons,'material_index',1,'i').tobytes(),[q.name for q in m.materials if q] if x.name!=O else [])
        for a in sorted(m.attributes,key=lambda a:a.name):
            if x.name==O and after and a.name in OMIT:continue
            k={'FLOAT':('value',1),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3),'FLOAT2':('vector',2)}.get(a.data_type,None)
            record(h,a.name,a.domain,a.data_type,len(a.data),arr(a.data,*k).tobytes()if k else b'')
        for j in x.modifiers:
            if x.name==O and after and j.name=='First leader | seated heel':continue
            record(h,j.name,j.type,j.show_viewport,j.show_render)
            if j.type=='NODES':record(h,j.node_group.name)
            if j.type=='LATTICE':record(h,j.object.name,j.strength,j.vertex_group,j.invert_vertex_group)
        if m.shape_keys:
            k=m.shape_keys;record(keys,k.name,k.use_relative);anim(keys,k)
            for p in k.key_blocks:
                nb+=1;record(keys,p.name,p.frame,p.interpolation,arr(p.data,'co',3).tobytes())
    wind=D.objects['Wind | prevailing breeze and crown habit'].data.shape_keys
    anim(graphs,wind)
    k=D.objects[G]
    for m in k.modifiers:
        if m.type=='NODES':
            node=m.node_group;anim(graphs,node)
            record(graphs,[(u.name,u.type)for u in node.nodes],[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in node.links])
    record(cameras,S.render.resolution_x,S.render.resolution_y,S.render.fps,S.frame_start,S.frame_end,S.camera.name,
      [(x.name,x.frame,x.camera.name if x.camera else '')for x in S.timeline_markers])
    return dict(inherited_objects=len(objs),mesh_count=nm,vertex_count=np_,key_count=nb,
        geometry=h.hexdigest(),inherited_keys=keys.hexdigest(),wind_and_litter_graph=graphs.hexdigest(),inherited_cameras=cameras.hexdigest())

def bvh(e):
    q=e.data;q.calc_loop_triangles()
    verts=[e.matrix_world@v.co for v in q.vertices]
    tris=[tuple(t.vertices)for t in q.loop_triangles if t.area>1e-13]
    return (BVHTree.FromPolygons(verts,tris,all_triangles=True,epsilon=1e-7) if tris else None),len(tris),sum(t.area for t in q.loop_triangles)
def pts(obj):
    return np.array([obj.matrix_world@v.co for v in obj.data.vertices])
def snapshot(dates,after):
    global D
    D=bpy.data;S=bpy.context.scene;rows=[]
    for f in dates:
        S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
        d=bpy.context.evaluated_depsgraph_get()
        h=hashlib.sha256()
        for key in MESHES:
            v=D.objects[key].evaluated_get(d)
            record(h,key,np.asarray(v.matrix_world,'f').tobytes(),arr(v.data.vertices,'co',3).tobytes())
        e=D.objects[O].evaluated_get(d)
        P=pts(e);ftrack=[];counts=Counter();allp=[]
        for it in d.object_instances:
            if not it.is_instance or it.parent is None:continue
            name=it.parent.original.name
            if name in BANKS or name.startswith('Fall |'):
                M=it.matrix_world.copy()
                if abs(M.to_3x3().determinant())<1e-12:continue
                target=it.object.original.name
                counts[name]+=1;allp.append((name,target,np.asarray(M,'f').tobytes()))
        m=hashlib.sha256()
        for x in sorted(allp):record(m,*x)
        bridge=dict()
        if after:
            q=D.objects[N].evaluated_get(d)
            bridge_shape=D.objects[N].data.shape_keys
            assert abs(bridge_shape.eval_time-D.objects[O].data.shape_keys.eval_time)<1.e-5,(f,bridge_shape.eval_time,D.objects[O].data.shape_keys.eval_time)
            bone=D.objects[T].evaluated_get(d)
            B,n,area=bvh(q)
            bridge=dict(triangles=n,area_mm2=area*1e6)
            if area>1e-10:
                # Tangential height and seams are read from the current saved
                # shape; overlap is between real triangulated skin surfaces.
                b,_,_=bvh(bone);s,_,_=bvh(e)
                cap=np.max(np.linalg.norm(pts(q)-P[:11].mean(axis=0),axis=1))
                bridge.update(stock_triangle_pairs=len(B.overlap(b)),scion_triangle_pairs=len(B.overlap(s)),
                              support_radius_mm=float(cap*1000))
        age=D.objects[O].data.shape_keys.eval_time
        rows.append(dict(frame=f,age=age,protected_wood=h.hexdigest(),cohort_pose_hash=m.hexdigest(),
                         org_counts=counts,scion=P.tolist(),**bridge))
        print('NATIVE FIRST-LEADER READBACK',after,f,round(age,4),bridge,counts.get(G,0),flush=True)
    return rows

p=sys.argv.index('--');infile,outfile,phase=sys.argv[p+1:p+4]
src=Path(infile);dst=Path(outfile);curr=Path(bpy.data.filepath)
dates={'onset':[1,1.5,2,4,7,13,22,40,60],
       'growing':[113,203,337,533,649,741,843,949],
       'turns':[1282,1382,1456,1522,1549,1567,1623,1702]}[phase]
assert N in bpy.data.objects
A=copy_static(True);X=snapshot(dates,True)
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False,use_scripts=False)
assert bpy.data.objects.get(N) is None
B=copy_static(False);Y=snapshot(dates,False)
assert A==B,(A,B)
rows=[]
for a,b in zip(X,Y,strict=True):
    for k in ('frame','age','protected_wood','cohort_pose_hash','org_counts'):
        assert a[k]==b[k],(k,a['frame'],a[k],b[k])
    f=a['frame'];new=np.array(a.pop('scion'));old=np.array(b.pop('scion'))
    r=np.linalg.norm(new-old,axis=1)*1000
    assert np.max(r[11:])==0,(f,np.max(r[11:]))
    assert np.max(r[:11])<4,(f,max(r[:11]))
    a['largest_scion_heel_motion_mm']=float(max(r[:11]))
    a['unchanged_scion_upper_points']=len(r[11:])
    if a['age']>=69.9994:assert a['area_mm2']<.00025 and max(r[:11])<.001,(f,a,max(r[:11]))
    rows.append(a)
assert next(row for row in rows if row['frame']==1)['stock_triangle_pairs']>0 if phase=='onset' else True
assert next(row for row in rows if row['frame']==1)['scion_triangle_pairs']>0 if phase=='onset' else True
report=dict(old=src.name,old_sha256=digest(src),new=curr.name,new_sha256=digest(curr),stage=phase,exact_inherited=A,
    notes='Evaluated tests at sampled times, not proof of cambial cell behavior. Contact is real triangle overlap at a shared old/new seat, not a watertight topology claim. Plant remains the same planted Yoshino.',
    rows=rows)
dst.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('PASS',phase,len(rows),flush=True)
