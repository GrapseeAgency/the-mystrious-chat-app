"""Independent reopened geometry evidence for the old/new matched editables."""
from pathlib import Path
import hashlib,sys,json,struct
from collections import Counter
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T='TRUNK';O='Scion | extending apical tip';B='Yoshino | first leader integration'
G='Original autumn leaves | What Winter Keeps'
MOD='Living Seam | soft shoulders on evaluated wood';TAG='living_seam_course'
PREP='Living Seam | quiet original ring taper';TAPER='living_seam_radial_taper'
BANKS=('03 • Axillary clusters','04 • Leaf fans','Fan | alternate blades','05 • Scattered petals',
 '06 • Whip and scaffold foliage','Nurse wood | alternating serrate blades','Renewal | petioles and blades','Renewal | flowers','Fan | clustered flowers',G)
WOOD=(T,O,'B01','B03','B05','B08','Bole | living branch collars','Renewal | wood retained over winter',
      'Nurse wood | annual extension and release','Short shoots | nursery forks',*(f'Collar tongue {i:02d}'for i in range(6)))
D=bpy.data;S=bpy.context.scene
def file_sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(v,k,n=3,d='f'):
    a=np.empty(len(v)*n,dtype=d);v.foreach_get(k,a);return a.reshape(-1,n)
def feed(h,*values):
    for v in values:
        if not isinstance(v,bytes):v=repr(v).encode()
        h.update(struct.pack('<I',len(v)));h.update(v)
def action(h,id):
    if not(id.animation_data and id.animation_data.action):return
    a=id.animation_data.action;feed(h,a.name)
    for f in sorted(a.fcurves,key=lambda f:(f.data_path,f.array_index)):
        feed(h,f.data_path,f.array_index,f.extrapolation,[p.interpolation for p in f.keyframe_points],[(m.type,m.mute)for m in f.modifiers])
        for n in ('co','handle_left','handle_right'):feed(h,arr(f.keyframe_points,n,2).tobytes())
def static():
    h,k,g,c=[hashlib.sha256()for _ in range(4)];v=m=ks=0
    assert not D.libraries
    for n in sorted(D.objects.keys()):
        o=D.objects[n];feed(h,n,o.type,o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,
            sorted(x.name for x in o.users_collection),np.asarray(o.matrix_basis,'f').tobytes() if o.type=='CAMERA' else b'')
        if o.type=='CAMERA':
            d=o.data
            feed(c,n,d.type,d.lens,d.sensor_width,d.sensor_height,d.shift_x,d.shift_y,d.dof.use_dof,d.dof.focus_distance,d.dof.aperture_fstop,
                 [(q.name,q.type)for q in o.constraints]);action(c,o);action(c,d)
        if o.type!='MESH':continue
        z=o.data;m+=1;v+=len(z.vertices)
        feed(h,z.name,arr(z.vertices,'co').tobytes(),arr(z.loops,'vertex_index',1,'i').tobytes(),
             arr(z.polygons,'material_index',1,'i').tobytes(),[x.name for x in z.materials if x])
        for a in sorted(z.attributes,key=lambda a:a.name):
            if o.name==B and a.name in (TAG,TAPER):continue
            q={'FLOAT':('value',1),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3),'FLOAT2':('vector',2)}.get(a.data_type)
            feed(h,a.name,a.domain,a.data_type,len(a.data),arr(a.data,*q).tobytes()if q else b'')
        for mod in o.modifiers:
            if o.name==B and mod.name in (MOD,PREP):continue
            feed(h,mod.name,mod.type,mod.show_viewport,mod.show_render)
            if mod.type=='NODES':feed(h,mod.node_group.name)
            if mod.type=='LATTICE':feed(h,mod.object.name,mod.strength,mod.vertex_group,mod.invert_vertex_group)
        if z.shape_keys:
            y=z.shape_keys;feed(k,y.name,y.use_relative);action(k,y)
            for b in y.key_blocks:
                ks+=1;feed(k,b.name,b.frame,b.interpolation,arr(b.data,'co').tobytes())
    action(g,D.objects['Wind | prevailing breeze and crown habit'].data.shape_keys)
    for m0 in D.objects[G].modifiers:
        if m0.type=='NODES':
            n=m0.node_group;feed(g,[(p.name,p.type)for p in n.nodes],
                [(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in n.links]);action(g,n)
    feed(c,S.frame_start,S.frame_end,S.render.resolution_x,S.render.resolution_y,S.render.fps,
         S.camera.name,[(x.name,x.frame,x.camera.name if x.camera else '')for x in S.timeline_markers])
    return dict(objects=len(D.objects),meshes=m,cage_vertices=v,shape_keys=ks,geometry=h.hexdigest(),shapes=k.hexdigest(),
                wind_and_litter=g.hexdigest(),cameras=c.hexdigest())
def world(o):
    x=o.data;x.calc_loop_triangles()
    P=[o.matrix_world@v.co for v in x.vertices];F=[tuple(t.vertices)for t in x.loop_triangles if t.area>1e-13]
    return P,F
def mk(x):
    P,F=x
    return BVHTree.FromPolygons(P,F,all_triangles=True,epsilon=1e-7)if F else None
def contact(t,o,b):
    tt,oo,bb=map(mk,(t,o,b))
    return [len(bb.overlap(donor))if bb is not None and donor is not None else 0 for donor in (tt,oo)]
def lens(points,N,b):
    V=[]
    for p,n in zip(points,N):
        a,c,j,d=b.ray_cast(p+n*.006,-n,.014)
        V.append((d-.006,n.dot(c)) if d is not None else (0,-10.))
    u=np.asarray(V)
    return u
def boundary_statistics(before,after,n,donor,iso,mask):
    # Rays from the same original radial directions over the same exact donor
    # triangles. Only rays that hit the near outward flank in both poses count.
    a=lens(before,n,donor);b=lens(after,n,donor)
    idx=mask&(a[:,1]>.50)&(b[:,1]>.50)&(a[:,0]>-.002)&(a[:,0]<.002)&(b[:,0]>-.002)&(b[:,0]<.002)
    old=np.maximum(0.,a[idx,0])*1000.;new=np.maximum(0.,b[idx,0])*1000.
    return dict(sample_count=int(np.count_nonzero(idx)),before_p90_mm=float(np.quantile(old,.9))if len(old)else None,
        after_p90_mm=float(np.quantile(new,.9))if len(new)else None,
        before_above_020_mm=int(np.count_nonzero(old>.2)),after_above_020_mm=int(np.count_nonzero(new>.2)))
def snapshot(ds,after):
    result=[]
    for f in ds:
        S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        a=hashlib.sha256();allp=[];counts=Counter()
        for n in WOOD:
            z=D.objects[n].evaluated_get(dg);feed(a,n,arr(z.data.vertices,'co').tobytes(),np.asarray(z.matrix_world,'f').tobytes())
        for x in dg.object_instances:
            if not x.is_instance or x.parent is None:continue
            cl=x.parent.original.name
            if cl not in BANKS and not cl.startswith('Fall |'):continue
            A=x.matrix_world.copy()
            if abs(A.to_3x3().determinant())<=1e-12:continue
            counts[cl]+=1;allp.append((cl,x.object.original.name,np.asarray(A,'f').tobytes()))
        h=hashlib.sha256()
        for p in sorted(allp):feed(h,*p)
        t,o,b=[D.objects[n].evaluated_get(dg)for n in (T,O,B)]
        tp,op,bp=[world(z)for z in (t,o,b)]
        if not after:
            # Use the untouched original surface normals, after suppressing
            # axial ridge slopes just as in the editable fit.
            N=[]
            for v in b.data.vertices:
                x=b.matrix_world.to_3x3()@v.normal;N.append(Vector((x.x,x.y,x.z*.23)).normalized())
        else:N=[]
        C=arr(b.data.attributes[TAG].data,'value',1).ravel()if b.data.vertices else np.empty(0)
        mm=dict(frame=f,age=D.objects[B].data.shape_keys.eval_time,woo=a.hexdigest(),
                can=h.hexdigest(),counts=dict(counts),T=tp,O=op,B=bp,N=N,C=C,contacts=contact(tp,op,bp))
        result.append(mm);print('LIVING SEAM NATIVE',after,f,round(mm['age'],3),'vertices',len(bp[0]),'touch',mm['contacts'],'litter',counts[G],flush=True)
    return result
args=sys.argv[sys.argv.index('--')+1:];orig,out=map(Path,args[:2]);which=args[2];current=Path(bpy.data.filepath)
dates={'heel':[1,2,4,7,10,13,22,40,60,113,203],'crown':[337,533,588,614,649,843,949,1282,1382],
       'year':[1456,1498,1522,1549,1567,1593,1623,1646,1702]}[which]
assert MOD in D.objects[B].modifiers
new=static();X=snapshot(dates,True)
bpy.ops.wm.open_mainfile(filepath=str(orig.resolve()),load_ui=False,use_scripts=False)
D=bpy.data;S=bpy.context.scene
assert MOD not in D.objects[B].modifiers
assert new==static()
# Non-saved test attribute; it does not change or redraw any original vertex.
m=D.objects[B].data
l=m.attributes.new(name=TAG,type='FLOAT',domain='POINT');l.data.foreach_set('value',np.repeat(np.linspace(0.,1.,8),22).astype('f'))
bpy.context.view_layer.update()
Y=snapshot(dates,False)
rows=[]
for x,y in zip(X,Y,strict=True):
    for k in ('frame','age','woo','can','counts'):assert x[k]==y[k],(x['frame'],k)
    a={k:x[k]for k in ('frame','age','counts','woo','can')}
    a['previous_native_vertices']=len(y['B'][0]);a['current_native_vertices']=len(x['B'][0])
    a['older_contacts']=y['contacts'];a['current_contacts']=x['contacts']
    if x['age']>=69.9994:
        assert not x['B'][0],(x['frame'],len(x['B'][0]))
    else:
        n=len(x['B'][0]);assert n==len(y['B'][0]) and n>0
        assert np.array_equal(x['C'],y['C'])
        maxpush=float(np.max(np.linalg.norm(np.asarray(x['B'][0])-np.asarray(y['B'][0]),axis=1)))*1000
        assert maxpush<=3.2,(x['frame'],maxpush)
        a['max_tuck_mm']=maxpush
        a['stock']=boundary_statistics(y['B'][0],x['B'][0],y['N'],mk(y['T']),y['C'],y['C']<.42)
        a['scion']=boundary_statistics(y['B'][0],x['B'][0],y['N'],mk(y['O']),y['C'],y['C']>.66)
    rows.append(a)
result=dict(input_sha256=file_sha(orig),output_sha256=file_sha(current),bodies={'input':orig.name,'output':current.name},
            stage=which,exact_inherited=new,rows=rows,
            scope='Sampled outer-flank rays with fixed old directions, not a watertight or cell-growth claim.')
out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('PASS',which,len(rows),flush=True)
