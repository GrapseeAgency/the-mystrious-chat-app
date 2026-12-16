"""Independent native before/after audit. Never saves either input scene."""
from pathlib import Path
from collections import Counter
import sys,json,hashlib,struct,math
import bpy,numpy as np
D=bpy.data;S=bpy.context.scene
TAG='leaf_yield_hinge_weight';MOD='Leaf Yield | living petiole flex'
C='D | Serrate blades with petiole';L='Original autumn leaves | What Winter Keeps'
CONTROL=('TRUNK','Scion | extending apical tip','Yoshino | first leader integration','B01','B03','B05','B08',
    'Bole | living branch collars','Renewal | wood retained over winter','Nurse wood | annual extension and release',
    *(f'Collar tongue {i:02d}'for i in range(6)))
def sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(v,k,n=3,d='f'):
    a=np.empty(len(v)*n,d);v.foreach_get(k,a);return a.reshape(-1,n)
def feed(H,*vals):
    for q in vals:
        if not isinstance(q,bytes):q=repr(q).encode()
        H.update(struct.pack('<I',len(q)));H.update(q)
def act(H,id):
    if not id.animation_data or not id.animation_data.action:return
    a=id.animation_data.action;feed(H,a.name)
    for f in sorted(a.fcurves,key=lambda p:(p.data_path,p.array_index)):
        feed(H,f.data_path,f.array_index,f.extrapolation)
        for q in ('co','handle_left','handle_right'):feed(H,arr(f.keyframe_points,q,2).tobytes())
        feed(H,[(p.interpolation,p.handle_left_type,p.handle_right_type)for p in f.keyframe_points])
def storage():
    M,K,CAM,W=[hashlib.sha256()for _ in range(4)];cnt=0;keys=0
    assert not D.libraries
    for o in sorted(D.objects,key=lambda x:x.name):
        feed(M,o.name,o.type,o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,sorted(s.name for s in o.users_collection))
        if o.type=='CAMERA':
            d=o.data
            feed(CAM,o.name,np.asarray(o.matrix_basis,'f').tobytes(),d.type,d.lens,d.sensor_width,d.sensor_height,
               d.shift_x,d.shift_y,d.dof.use_dof,d.dof.focus_distance,d.dof.aperture_fstop,[(q.name,q.type)for q in o.constraints])
            act(CAM,o);act(CAM,d)
        if o.type!='MESH':continue
        m=o.data;cnt+=len(m.vertices)
        feed(M,m.name,arr(m.vertices,'co').tobytes(),arr(m.loops,'vertex_index',1,'i').tobytes(),
          arr(m.polygons,'material_index',1,'i').tobytes(),[p.name for p in m.materials if p])
        for g in sorted(m.attributes,key=lambda a:a.name):
            if o.name.startswith('Blade ') and g.name==TAG:continue
            p={'FLOAT':('value',1),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3),'FLOAT2':('vector',2)}.get(g.data_type)
            feed(M,g.name,g.domain,g.data_type,len(g.data),arr(g.data,*p).tobytes()if p else b'')
        for v in o.modifiers:
            if o.name.startswith('Blade ') and v.name==MOD:continue
            feed(M,v.name,v.type)
            if v.type=='NODES':feed(M,v.node_group.name)
            if v.type=='LATTICE':feed(M,v.object.name,v.strength)
        if m.shape_keys:
            k=m.shape_keys;feed(K,k.name,k.use_relative);act(K,k)
            for a in k.key_blocks:
                keys+=1;feed(K,a.name,a.frame,a.interpolation,arr(a.data,'co').tobytes())
    wind=D.objects['Wind | prevailing breeze and crown habit'].data.shape_keys;act(W,wind)
    ground=D.objects[L]
    for m in ground.modifiers:
        if m.type!='NODES':continue
        g=m.node_group;act(W,g)
        feed(W,[(p.name,p.bl_idname)for p in g.nodes],[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links])
    feed(CAM,S.frame_start,S.frame_end,S.render.resolution_x,S.render.resolution_y,S.render.fps,S.camera.name,
        [(m.name,m.frame,m.camera.name if m.camera else '')for m in S.timeline_markers])
    return dict(original_cage_vertices=cnt,original_key_blocks=keys,editorial_mesh_cage=M.hexdigest(),
        original_shape_actions=K.hexdigest(),optics=CAM.hexdigest(),original_wind_and_litter=W.hexdigest())
def samples(which,frames):
    objs=sorted(D.collections[C].objects,key=lambda o:o.name);check={}
    assert len(objs)==22
    for o in objs:
        k=o.data.shape_keys
        values=arr(k.key_blocks[0].data,'co').astype(float);tip=values[int(o['blade_tip'])]
        length=float(np.linalg.norm(tip));ax=tip/length
        u=values@ax/length;base=u<=.075
        a=arr(o.data.attributes['petiole_vertex'].data,'value',1,'i').ravel()
        isstalk=((a>=0)&(a<315))|((a>=2000)&(a<2144))|((a>=3000)&(a<3324))
        assert np.count_nonzero(isstalk)==783
        israw=MOD in o.modifiers
        assert israw==which
        check[o.name]=(base,isstalk&~base,length)
    ans=[]
    for f in frames:
        S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        P={}
        for obj in objs:P[obj.name]=arr(obj.evaluated_get(dg).data.vertices,'co')
        g=hashlib.sha256();inst=hashlib.sha256();keys=[];stats=Counter();leafs=Counter();scale={}
        for a in CONTROL:
            o=D.objects[a].evaluated_get(dg);feed(g,a,arr(o.data.vertices,'co').tobytes(),np.asarray(o.matrix_world,'f').tobytes())
        for a in dg.object_instances:
            if not a.is_instance or not a.parent:continue
            p=a.parent.original.name
            o=a.object.original.name;M=a.matrix_world.copy()
            if abs(M.to_3x3().determinant())<1e-12:continue
            stats[p]+=1;keys.append((p,o,np.asarray(M,'f').tobytes()))
            if o in P:
                leafs[o]+=1
                Q=M.to_3x3();axes=[Q.col[j]for j in range(3)]
                a2=[v.length_squared for v in axes]
                # Exact operator norm of orthogonal instance axes. If a scene
                # carries shear, the Frobenius norm is a safe upper bound.
                if any(abs(axes[i].dot(axes[j]))>1.e-6*math.sqrt(a2[i]*a2[j])for i,j in ((0,1),(0,2),(1,2))):
                    bound=math.sqrt(sum(a2))
                else:bound=math.sqrt(max(a2))
                scale[o]=max(scale.get(o,0.),bound)
        for p in sorted(keys):feed(inst,*p)
        ans.append(dict(frame=f,blades=P,wood=g.hexdigest(),instance_matrices=inst.hexdigest(),
          instance_counts=dict(stats),active_leaf_templates=dict(leafs),scale=scale))
        print('LEAF YIELD REOPEN',which,f,sum(leafs.values()),len(leafs),stats[L],flush=True)
    return check,ans
a=sys.argv.index('--');old,out=map(Path,sys.argv[a+1:a+3]);chapter=sys.argv[a+3];new=Path(bpy.data.filepath)
fset={'young':[1,4,5,7,9,13,22,24,40,49,113,203,216,233],
      'crown':[337,533,649,843,949,1282,1327,1382,1403,1419,1449,1456,1469],
      'year':[1480,1498,1522,1549,1567,1623,1632,1640,1646,1670,1699,1702]}[chapter]
A=storage();C1,X=samples(True,fset)
bpy.ops.wm.open_mainfile(filepath=str(old.resolve()),load_ui=False,use_scripts=False);D=bpy.data;S=bpy.context.scene
B=storage();C0,Y=samples(False,fset);assert A==B,(A,B)
assert C0.keys()==C1.keys()
for k in C0:
    for x,y in zip(C0[k],C1[k]):assert np.array_equal(x,y)
rows=[]
for p,q in zip(X,Y,strict=True):
    for a in ('frame','wood','instance_matrices','instance_counts','active_leaf_templates','scale'):assert p[a]==q[a],(p['frame'],a)
    f=p['frame'];mx=ms=world=0.;changed=0;stats=[]
    for k,xx in p['blades'].items():
        yy=q['blades'][k];base,stalk,_=C0[k];d=np.linalg.norm(xx-yy,axis=1)*1000
        assert not np.any(d[base]),(f,k,float(d[base].max(initial=0)))
        z=float(d.max(initial=0));t=float(d[stalk].max(initial=0))
        if k in p['scale']:
            cap=z*p['scale'][k];world=max(world,cap)
            if z>.001:changed+=p['active_leaf_templates'][k]
        mx=max(mx,z);ms=max(ms,t)
        stats.append(dict(template=k,upper_petiole_max_mm=t,blade_max_mm=z,
                         seats_exact=int(np.count_nonzero(base)),instance_count=p['active_leaf_templates'].get(k,0)))
    assert mx<18 and world<26,(f,mx,world)
    if f in (1,24,40,49,1327,1382,1469,1480,1498,1522,1549,1567,1623,1632,1699,1702):
        assert mx==0,(f,mx)
    rows.append(dict(frame=f,maximum_template_mm=mx,maximum_upper_petiole_mm=ms,
        max_world_lamina_bound_mm=world,instances_with_active_geometry=changed,detail=stats,
        counts=p['instance_counts'],ancestors=p['wood'],pose_hash=p['instance_matrices']))
doc=dict(input_sha256=sha(old),output_sha256=sha(new),preserved_controls=A,chapter=chapter,rows=rows,
  qualification='Maximum world displacement is bounded by measured local template delta multiplied by a conservative original instance transform norm. These do not measure CFD, leaf collisions, field timing, or literal orchard aerodynamics.')
out.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
print('PASS',chapter,len(rows),flush=True)
