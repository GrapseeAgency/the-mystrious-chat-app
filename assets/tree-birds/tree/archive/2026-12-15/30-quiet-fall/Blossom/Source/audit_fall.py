"""Compare the actual leaf field geometry and endpoints against Opening Canopy.

No changes from the taps are saved. Mesh station indices are kept, so attached,
moving, and landed counts compare the same inherited leaves, not render pixels.
"""
import bpy,numpy as np,sys,hashlib,json
from pathlib import Path
D=bpy.data
z=sys.argv.index('--')
old,output=map(lambda p:Path(p).resolve(),sys.argv[z+1:z+3])
new=Path(D.filepath).resolve()
subset='--quick' in sys.argv
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=[1,49,217,533,843,949,1278,1327,1382,1403,1456,1480,1490,1498,1503,1507,1510,1512,1514,1516,
1518,1520,1522,1524,1526,1528,1530,1532,1534,1536,1538,1540,1543,1546,1549,1555,1560,1567,1623,1702]
if subset:P=[949,1456,1480,1498,1507,1514,1522,1528,1538,1549,1560,1567,1623,1702]
banks=['04 • Leaf fans','Fan | alternate blades']
protect=('TRUNK','B01','B03','B05','B08','Bole | living branch collars','Nurse wood | annual extension and release',
         'Short shoots | nursery forks','Renewal | wood retained over winter','Renewal | petioles and blades',
         '03 • Axillary clusters','Fan | clustered flowers','05 • Scattered petals')
protect+=tuple(f'Collar tongue {j:02d}'for j in range(6))
def arr(v,k,sz=3,dt='f'):
    a=np.empty(len(v)*sz,dt);v.foreach_get(k,a);return a.reshape(-1,sz) if sz>1 else a
def A(q):
    return np.asarray(q,'f').tobytes()
def compare_stored(D,S):
    P=hashlib.sha256();K=hashlib.sha256();n=kn=0
    for o in sorted((o for o in D.objects if o.type=='MESH'),key=lambda o:o.name):
        x=o.data;n+=len(x.vertices);P.update(o.name.encode());P.update(arr(x.vertices,'co').tobytes())
        P.update(arr(x.loops,'vertex_index',1,'i').tobytes())
        for a in sorted(x.attributes,key=lambda q:q.name):
            if a.domain not in ('POINT','FACE','CORNER','EDGE'):continue
            q={'FLOAT':('value',1,'f'),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f')}.get(a.data_type)
            P.update(repr((a.name,a.domain,a.data_type,len(a.data))).encode())
            if q:P.update(arr(a.data,*q).tobytes())
        if x.shape_keys:
            for k in x.shape_keys.key_blocks:
                kn+=1;K.update(repr((k.name,k.frame,k.interpolation)).encode());K.update(arr(k.data,'co').tobytes())
    return dict(stored_vertices=n,shape_keys=kn,geometry=P.hexdigest(),shapes=K.hexdigest(),
                timeline=[S.frame_start,S.frame_end,S.render.fps],camera=[S.camera.name,S.render.resolution_x,S.render.resolution_y])
def tap(o,m):
    g=m.node_group.copy();m.node_group=g
    N=g.nodes;L=g.links.new
    called=[n for n in N if n.bl_idname=='GeometryNodeStoreNamedAttribute' and n.inputs['Name'].default_value=='quiet_fall_litter']
    assert len(called)<2
    out=called[0].outputs['Geometry'] if called else N['Set Position'].outputs['Geometry']
    for key,v in [('quiet_debug_progress',N['Map Range.004'].outputs['Result']),
                  ('quiet_debug_size',N['Math.024'].outputs[0])]:
        n=N.new('GeometryNodeStoreNamedAttribute');n.domain='POINT';n.data_type='FLOAT';n.inputs['Name'].default_value=key
        L(out,n.inputs['Geometry']);L(v,n.inputs['Value']);out=n.outputs['Geometry']
    L(out,N['Group Output'].inputs['Geometry'])
def take(which):
    b=bpy.data;s=bpy.context.scene
    assert s['revision']==('The Quiet Fall' if which=='new' else 'Opening Canopy')
    assert not b.libraries
    static=compare_stored(b,s)
    for k in banks:
        o=b.objects[k]
        old_name='Yoshino • 04 • Leaf fans'
        choices=[m for m in o.modifiers if m.type=='NODES' and (m.node_group.name==old_name or m.node_group.name.startswith('Quiet Fall | earlier landing'))]
        assert len(choices)==1
        tap(o,choices[0])
    out=[]
    for t in P:
        s.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        h=hashlib.sha256()
        for k in protect:
            e=b.objects[k].evaluated_get(dg)
            h.update(arr(e.data.vertices,'co').tobytes());h.update(A(e.matrix_world))
        C=s.camera.evaluated_get(dg);h.update(A(C.matrix_world));h.update(A((C.data.lens,C.data.dof.focus_distance)))
        leaf_numbers={}
        for q in dg.object_instances:
            if not q.is_instance or not q.parent or q.parent.original.name not in protect:continue
            if abs(q.matrix_world.to_3x3().determinant())<1.e-12:continue
            k=q.parent.original.name
            r=leaf_numbers.setdefault(k,[0,hashlib.sha256()])
            r[0]+=1;r[1].update(A(q.matrix_world));r[1].update(q.object.original.name.encode())
        sums={k:[n,hx.hexdigest()]for k,(n,hx)in leaf_numbers.items()}
        meas={}
        for k in banks:
            o=b.objects[k].evaluated_get(dg);m=o.data
            tval=arr(m.attributes['quiet_debug_progress'].data,'value',1)
            scale=arr(m.attributes['quiet_debug_size'].data,'value',1)
            pos=arr(m.vertices,'co')
            assert np.isfinite(tval).all() and np.isfinite(scale).all() and np.isfinite(pos).all()
            measured=scale>1.e-4
            s0=measured&(tval<=1e-6);s1=measured&(tval>=.999999)
            s2=measured&~(s0|s1)
            above=s2&(pos[:,2]>.13)
            attr=m.attributes.get('quiet_fall_litter')
            pigment=arr(attr.data,'value',1) if attr else np.zeros(len(tval))
            assert np.all(pigment[tval<.999999]<=1e-6),(t,k,'mature pigment on an attached or flying blade')
            note=dict(total=int(measured.sum()),attached=int(s0.sum()),airborne=int(above.sum()),
                      passing_grass=int((s2&~above).sum()),settled=int(s1.sum()),
                      older_litter_visible=int(np.count_nonzero(measured&(pigment>.08))),
                      estimated_height_of_settled_m=np.quantile(pos[s1,2],[0,.1,.5,.9,1]).tolist()if s1.any()else[],
                      airborne_height_m=np.quantile(pos[above,2],[0,.1,.5,.9,1]).tolist()if above.any()else[])
            meas[k]=(tval,scale,pos,note)
        out.append((t,h.hexdigest(),sums,meas))
        print('SAMPLE',which,t,*[meas[k][3]for k in banks],flush=True)
    return static,out
def hpoints(p,q,m):
    return float(np.linalg.norm(p[m]-q[m],axis=1).max(initial=0))
Astatic,A0=take('new')
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
Bstatic,B0=take('old');assert Astatic==Bstatic
rows=[]
for A1,B1 in zip(A0,B0):
    frame,geo,unchanged,x=A1
    f,orig,ykeep,y=B1
    assert frame==f and geo==orig and unchanged==ykeep,frame
    out={}
    for k in banks:
        s,scale,pos,note=x[k]
        t,sz,p,prior=y[k]
        assert np.array_equal(scale,sz),(frame,k)
        assert len(s)==len(t)==len(pos)==len(p)
        before_attach=t==0.
        before_settle=t==1.
        # For the older shoots being assessed here, both original socket and
        # eventual grass endpoint are identical. These are geometric limits
        # on the inherited animation, not collision-solver assertions.
        assert np.array_equal((s==0.),(t==0.)),(frame,k,'release')
        assert np.all(s>=t-1.e-6),(frame,k,'travel reversal',float((s-t).min()))
        d0=hpoints(pos,p,before_attach);d1=hpoints(pos,p,before_settle)
        assert d0<1.e-6 and d1<1.e-6,(frame,k,d0,d1)
        if frame<=1480:
            assert np.array_equal(s,t) and np.array_equal(pos,p),(frame,k)
        # Once a leaf is at the current stabilized ground endpoint it must
        # never jump backwards on subsequent fall dates.
        out[k]=dict(before=prior,after=note,same_actual_site_count=int(len(s)),unchanged_socket_max_m=d0,
                    unchanged_late_endpoint_max_m=d1,max_transit_progress_gain=float((s-t).max(initial=0)))
    rows.append(dict(frame=frame,protected_digest=geo,untouched_instance_banks={k:v[0]for k,v in unchanged.items()},banks=out))
def tot(r,ward,k):return sum(z[ward][k]for z in r['banks'].values())
core=[r for r in rows if 1498<=r['frame']<=1549]
air0=max(tot(r,'before','airborne')for r in core);air1=max(tot(r,'after','airborne')for r in core)
stats=dict(sampled_airborne_peak_before=air0,sampled_airborne_peak_after=air1,
    unchanged_release_membership=True,unchanged_presence_and_original_endpoints=True)
assert air0>0 and air1<air0*.78,(air0,air1)
output.write_text(json.dumps(dict(input={new.name:H(new),old.name:H(old)},stored=Astatic,stats=stats,poses=rows,
    scope='Two main old leaf banks only. Airborne means rendered sized leaf points between their original socket and settling, whose insertion origin is more than 0.13m from ground plane. Low descending points and resting points are counted separately. The underlying trajectories are authored and not a collision/wind simulation. Earlier seasons, original positions and final leaf endpoints remain intact.'),indent=2,ensure_ascii=False))
print('PASS',new.name,len(rows),'dates',stats,flush=True)
