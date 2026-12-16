"""A seated first leader on the exact What Winter Keeps Blender bodies.

Usage: blender -b ORIGINAL.blend -t 4 --python-exit-code 6 --python leader.py -- OUTPUT.blend RECEIPT.json
Read-only on the input. The first 11 vertices of the old scion are seated with
one native modifier, and a separate absolute-key bark strip follows their
existing age through the same lattice. Neither edit changes the old tree cage.
"""
from pathlib import Path
import sys,json,hashlib,math
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import bpy,np,Vector,arr,attribute,Nodes,schema
D=bpy.data;S=bpy.context.scene
T=D.objects['TRUNK'];O=D.objects['Scion | extending apical tip']
NAME='Yoshino | first leader integration'
BAND='first_leader_bark_transition'
COORD='first_leader_rest_fibres'
SLOTS=11; SIDES=22
K=O.data.shape_keys;TK=T.data.shape_keys
args=sys.argv[sys.argv.index('--')+1:];out,receipt=map(Path,args[:2])
assert not K.use_relative and not TK.use_relative and len(O.data.vertices)==66 and len(T.data.vertices)==374
assert O.parent==T.parent and np.max(np.abs(np.array(O.matrix_world)-np.array(T.matrix_world)))<1e-7
assert NAME not in D.objects
OLD_SKIN=O.data.materials[0];HOST=D.materials['Stem | scars of the first shoots']
assert len(O.data.materials)==1

def digest(f):
    with open(f,'rb') as a:return hashlib.file_digest(a,'sha256').hexdigest()

def frac(x,a,b):
    u=max(0.,min(1.,(x-a)/(b-a)));return u*u*(3-2*u)

def mean(v):return v.mean(axis=0)
def unit(v):
    a=np.linalg.norm(v);return v/a if a>1e-11 else np.zeros(3)
def mix(a,b,t):return a*(1.-t)+b*t

def tube(ts,os):
    """Fit the incoming cortex to the real stem axis, then steer onto the new axis."""
    rr=ts[:110].reshape(10,11,3);sr=os.reshape(6,11,3)
    end=mean(rr[-1]);base=mean(sr[0]);first=mean(sr[1])
    host_radius=float(np.linalg.norm(rr[-1]-end,axis=1).mean())
    scion_radius=float(np.linalg.norm(sr[0]-base,axis=1).mean())
    stem_length=np.linalg.norm(first-base)
    prior=next((mean(r)for r in rr[-2::-1] if np.linalg.norm(mean(r)-end)>.005),end-np.array((0,0,.1)))
    a0=unit(end-prior);a1=unit(first-base)
    if scion_radius<1e-6 or stem_length<1e-6:return np.tile(end,(8*SIDES,1)),dict(active=False)
    assert np.dot(a0,a1)>.2 and host_radius>1e-6
    hostv=rr[-1][0]-end
    u0=unit(hostv-a0*np.dot(hostv,a0))
    v0=unit(np.cross(a0,u0))
    u1=unit(u0-a1*np.dot(u0,a1))
    end_rel=float(np.dot(end-base,a1))
    # Everything under the first low ring is older wood. The first high chord
    # departs the old cap in a short ridge, then lies below the new shoot.
    extent=min(stem_length*.69,host_radius*4.0)
    rel=0.0 if host_radius<1e-8 else scion_radius/host_radius
    # Wider stock at the last driver station is already overtaking the young tip.
    widths=(.79,.985,1.036,1.058,mix(.95,1.04,frac(rel,.57,.98)),1.015,.995,.79)
    rings=[]
    for r,(along,shift,blend) in enumerate(zip((-1.93,-.93,-.28,.035,.54,1.06,1.75,3.), (0,0,.035,.12,.35,.58,.85,1.),(0,0,0,0,.27,.67,1,1.))):
        distance=along*host_radius if along<=0 else min(extent*along/3,stem_length-end_rel-.00015)
        b=max(0.,min(1.,(end_rel+distance)/stem_length))
        c=mix(end+a0*distance, mix(base,first,b),shift)
        ax=unit(mix(a0,a1,shift));u=unit(mix(u0,u1,shift));u=unit(u-ax*np.dot(u,ax));v=np.cross(ax,u)
        radius=mix(host_radius,scion_radius,blend)*widths[r];radius*=1.014
        for j in range(SIDES):
            ang=2*math.pi*j/SIDES
            raised=1+.020*math.cos(ang-.35)*math.sin(math.pi*r/7)+.012*math.cos(3*ang+.67)*math.sin(math.pi*r/7)
            rings.append(c+radius*raised*(math.cos(ang)*u+math.sin(ang)*v))
    return np.asarray(rings),dict(active=True,host_radius_mm=host_radius*1000,scion_radius_mm=scion_radius*1000,
        axis_bend_deg=float(math.degrees(math.acos(max(-1.,min(1.,np.dot(a0,a1)))))),after_extent_mm=extent*1000)

def fit_foot():
    G=D.node_groups.new('First leader | seat eleven scion heel vertices','GeometryNodeTree');G.description='Seats only the lowest old ring; all other growth key positions and the rooted breeze are retained.'
    schema(G,'Geometry');schema(G,'Geometry',io='OUTPUT')
    n=Nodes(G);g=n.add('NodeGroupInput','Original scion',-670,230).outputs[0]
    pos=n.add('GeometryNodeInputPosition','The current age, not the basis pose',-670,-130).outputs[0]
    group=n.add('NodeGroupOutput','Same scion, seated heel',1060,230)
    J=n.add('GeometryNodeInputIndex','Original ring index',-170,-780).outputs[0]
    sel=n.math('LESS_THAN',J,11,'Only ring zero',150,-680)
    center=None
    for i in range(11):
        z=n.add('GeometryNodeSampleIndex',f'Original heel point {i}',-440,-170-i*150)
        z.data_type='FLOAT_VECTOR';z.domain='POINT'
        n.feed(g,z.inputs['Geometry']);n.feed(pos,z.inputs['Value']);z.inputs['Index'].default_value=i
        center=z.outputs[0] if center is None else n.vector('ADD',center,z.outputs[0],'Mean of heel ring',-165+i*36,-135-i*110)
    center=n.vector('SCALE',center,1/11,'Evaluated heel center',420,-270)
    rel=n.vector('SUBTRACT',pos,center,'Each heel point from center',600,-200)
    # Keep the old axis, pull the protruding raw skirt inside the stock.
    off=n.vector('SCALE',rel,-.50,'Retain half the original heel radius',770,-180)
    setp=n.add('GeometryNodeSetPosition','Seat the original scion heel',860,230)
    for u,w in zip((g,sel,off),('Geometry','Selection','Offset')):n.feed(u,setp.inputs[w])
    n.feed(setp.outputs[0],group.inputs[0])
    m=O.modifiers.new('First leader | seated heel','NODES');m.node_group=G;O.modifiers.move(len(O.modifiers)-1,0)

def bark_group():
    G=D.node_groups.new('First leader | shared fine cortex','ShaderNodeTree')
    for nm,kind in [('Colour','Color'),('Roughness','Float'),('Normal','Vector'),('Specular','Float')]:
        G.interface.new_socket(name=nm,in_out='OUTPUT',socket_type='NodeSocket'+kind)
    ns=G.nodes;L=G.links;N=Nodes(G)
    def put(a,b):N.feed(a,b)
    O=ns.new('NodeGroupOutput');O.location=(960,120)
    p=ns.new('ShaderNodeAttribute');p.attribute_name=COORD;p.label='The same rest fibres in both stocks';p.location=(-760,190)
    chart=p.outputs['Vector']
    def noise(X,scale,detail,x,y,nm):
        n=N.add('ShaderNodeTexNoise',nm,x,y)
        put(X,n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.73
        return n.outputs['Fac']
    streams=N.vector('MULTIPLY',chart,(1.35,1.35,.64),'Irregular longitudinal tissue',-590,250)
    n=noise(streams,1450,3,-400,255,'Subtle diffuse bark movement')
    pores=noise(chart,4120,2,-405,-95,'Fine shell and pore topography')
    streak=N.vector('MULTIPLY',chart,(.8,.8,5.8),'Short tangential pores',-595,-450)
    lent=noise(streak,820,1.8,-400,-445,'Sparse muted lenticels')
    threshold=N.map(lent,.53,.72,0,.19,'Only the stronger pores tint the surface',-130,-423,'SMOOTHSTEP')
    col=N.add('ShaderNodeMixRGB','Brown-gray younger cortex',10,275)
    put(n,col.inputs[0])
    col.inputs[1].default_value=(.053,.036,.024,1.)
    col.inputs[2].default_value=(.154,.113,.079,1.)
    tint=N.add('ShaderNodeMixRGB','Quiet cork markings',380,270)
    put(threshold,tint.inputs[0]);put(col.outputs[0],tint.inputs[1]);tint.inputs[2].default_value=(.073,.049,.033,1.)
    longitudinal=N.add('ShaderNodeSeparateXYZ','Across the old-to-young junction',-578,630)
    put(chart,longitudinal.inputs[0])
    broken=N.math('MULTIPLY',N.math('SUBTRACT',n,.5,'Natural variation at the join',-113,630),.00165,'Quietly uneven flaking',106,628)
    height=N.math('ADD',longitudinal.outputs['Z'],broken,'An irregular fading boundary',292,629)
    tone=N.map(height,-.002,.009,.74,.93,'Dark continuation of the old lower stock to younger bark',515,595)
    fade=N.add('ShaderNodeMixRGB','Same bark warms gently above the joint',760,310);fade.blend_type='MULTIPLY'
    fade.inputs[0].default_value=1.
    put(tint.outputs[0],fade.inputs[1]);put(tone,fade.inputs[2]);put(fade.outputs[0],O.inputs['Colour'])
    rough=N.map(pores,0,1,.67,.90,'Diffuse matte finish',430,40,'LINEAR')
    put(rough,O.inputs['Roughness']);O.inputs['Specular'].default_value=.19
    brush=N.math('ADD',N.math('MULTIPLY',n,.62,'Coarser fibre',-69,25),
             N.math('MULTIPLY',pores,.38,'Fine pore relief',-70,-163),'Nested fibre heights',160,-90)
    bump=N.add('ShaderNodeBump','Very fine raised structure',460,-175)
    relief=N.map(height,-.001,.009,.45,.34,'Younger bark has finer relief',451,-357)
    put(relief,bump.inputs['Strength']);bump.inputs['Distance'].default_value=.00026
    put(brush,bump.inputs['Height']);put(bump.outputs['Normal'],O.inputs['Normal'])
    return G

def bark_material(G):
    mat=D.materials.new('Yoshino | first leader joining tissue');mat.use_nodes=True
    mat.diffuse_color=(.103,.075,.054,1.)
    n=mat.node_tree.nodes.new('ShaderNodeGroup');n.node_tree=G;n.location=(-260,120)
    nt=mat.node_tree;bs=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED')
    for result,target in (('Colour','Base Color'),('Roughness','Roughness'),('Normal','Normal'),('Specular','Specular IOR Level')):
        nt.links.new(n.outputs[result],bs.inputs[target])
    return mat

def shade_scion(G):
    # Same colour, fine texture and rest coordinates on both sides of the fit.
    # The distal original reddish bark is blended back in gradually.
    mat=OLD_SKIN.copy();mat.name='Yoshino | first leader, older wood to fresh tip';O.data.materials[0]=mat
    nt=mat.node_tree;ns=nt.nodes;L=nt.links;N=Nodes(nt)
    bs=next(u for u in ns if u.type=='BSDF_PRINCIPLED')
    A=ns.new('ShaderNodeAttribute');A.attribute_name=BAND;A.label='Fully seated old bark to the distal shoot';A.location=(-1000,660)
    P=ns.new('ShaderNodeGroup');P.node_tree=G;P.location=(-1300,420)
    h=A.outputs['Fac']
    def blend_socket(name,new,he):
        s=bs.inputs[name];prev=s.links[0].from_socket if s.is_linked else None
        old=s.default_value[:] if not isinstance(s.default_value,float) else s.default_value
        if isinstance(old,float):
            mixn=ns.new('ShaderNodeMix');mixn.data_type='FLOAT';mixn.inputs[2].default_value=old;dest=mixn.inputs[2]
            L.new(new,mixn.inputs[3]);result=mixn.outputs[0]
        else:
            mixn=ns.new('ShaderNodeMixRGB');mixn.blend_type='MIX';mixn.inputs[1].default_value=old;dest=mixn.inputs[1]
            L.new(new,mixn.inputs[2]);result=mixn.outputs[0]
        mixn.location=(-490,he);mixn.label='Old cortex thinning into the original new bark';L.new(h,mixn.inputs[0])
        if prev:L.new(prev,dest)
        L.new(result,s)
    blend_socket('Base Color',P.outputs['Colour'],660)
    blend_socket('Roughness',P.outputs['Roughness'],405)
    blend_socket('Specular IOR Level',P.outputs['Specular'],195)
    normal=bs.inputs['Normal']
    before=normal.links[0].from_socket if normal.is_linked else N.add('ShaderNodeNewGeometry','Keep the old surface normal',-1120,-90).outputs['Normal']
    prev=N.vector('SCALE',before,N.math('SUBTRACT',1.,h,'Distal weight',-905,-100),'Old bark normal',-680,-125)
    now=N.vector('SCALE',P.outputs['Normal'],h,'Shared proximal normal',-680,-405)
    L.new(N.vector('NORMALIZE',N.vector('ADD',prev,now,'Natural transition',-475,-195),None,'Renormalize skin',-250,-195),normal)
    basis=arr(K.key_blocks[0].data,'co')
    T0=arr(TK.key_blocks[0].data,'co')[99:110].mean(axis=0)
    attribute(O.data,BAND,np.repeat([1.,1.,.90,.64,.43,.28],SLOTS))
    attribute(O.data,COORD,basis-T0,'FLOAT_VECTOR')
    return mat.name

def make_bridge(rings,material):
    verts0=rings[0];faces=[]
    for i in range(7):
        for j in range(SIDES):
            q=(j+1)%SIDES;faces.append((i*SIDES+j,i*SIDES+q,(i+1)*SIDES+q,(i+1)*SIDES+j))
    faces.append(tuple(range(SIDES-1,-1,-1)));faces.append(tuple(7*SIDES+j for j in range(SIDES)))
    mesh=D.meshes.new('First leader | tapered living cortex');mesh.from_pydata(verts0.tolist(),[],faces);mesh.update()
    obj=D.objects.new(NAME,mesh)
    for c in O.users_collection:c.objects.link(obj)
    obj.hide_render=O.hide_render;obj.hide_viewport=O.hide_viewport
    obj.parent=O.parent;obj.matrix_parent_inverse=O.matrix_parent_inverse.copy();obj.matrix_basis=O.matrix_basis.copy()
    # Small new cortex shares the scion's local rest chart and shader.
    mesh.materials.append(material)
    # Register the original host's angular cork chart; never restart its
    # material at (0,0,0) or use the new skin's tiny generated bounds.
    t0=arr(TK.key_blocks[0].data,'co').astype(float).reshape(-1,3)
    p=t0[99:110];c=p.mean(axis=0);previous=t0[22:33].mean(axis=0)
    attribute(mesh,COORD,verts0-c,'FLOAT_VECTOR')
    az=unit(c-previous);u=unit(p[0]-c-az*np.dot(p[0]-c,az));v=np.cross(az,u)
    if 'yd_cork_chart' in T.data.attributes and 'yd_cork_tissue' in T.data.attributes:
        orientation=1 if np.dot(p[1]-c,v)>0 else -1
        for name in ('yd_cork_chart','yd_cork_tissue'):
            carrier=arr(T.data.attributes[name].data,'vector').astype(float)[99:110]
            values=[]
            for i,V in enumerate(verts0):
                j=i%SIDES;u0=(orientation*j*SLOTS/SIDES)%11
                x=int(u0);a=u0-x
                q=mix(carrier[x],carrier[(x+1)%SLOTS],a).copy()
                if name=='yd_cork_chart':q[2]+=float(np.dot(V-c,az))
                values.append(q)
            attribute(mesh,name,values,'FLOAT_VECTOR')
    for p in mesh.polygons:p.use_smooth=len(p.vertices)==4
    for j,(old,coords) in enumerate(zip(K.key_blocks,rings,strict=True)):
        new=obj.shape_key_add(name=old.name,from_mix=False)
        if j==0:obj.data.shape_keys.use_relative=False
        new.interpolation=old.interpolation
        new.data.foreach_set('co',np.ascontiguousarray(coords,'f').ravel())
        assert abs(new.frame-old.frame)<1e-5,(old.frame,new.frame)
    k=mesh.shape_keys;k.name='First leader | the original shoot clock'
    a=k.animation_data_create();old=K.animation_data
    a.action=old.action
    if hasattr(a,'action_slot') and old.action_slot:a.action_slot=old.action_slot
    k.eval_time=K.eval_time
    mod0=obj.modifiers.new('First leader | quiet bark radius','SUBSURF')
    mod0.levels=1;mod0.render_levels=1;mod0.show_only_control_edges=True
    for mod in O.modifiers:
        if mod.type=='LATTICE':
            m=obj.modifiers.new(mod.name,mod.type);m.object=mod.object;m.strength=mod.strength;m.vertex_group=mod.vertex_group;m.invert_vertex_group=mod.invert_vertex_group
    obj['Purpose']='Reversible, graduated joining tissue on the original terminal seat. No new shoot, trunk or root.'
    obj['Readback']='Shape stations and the rooted breeze come from the old scion. Collapses with the original temporary terminal shoot.'
    return obj

rings=[];states=[]
for i,sk in enumerate(K.key_blocks):
    tk=TK.key_blocks[i]
    assert sk.name==tk.name and abs(sk.frame-tk.frame)<1e-5
    R,info=tube(arr(tk.data,'co').astype(float),arr(sk.data,'co').astype(float))
    rings.append(R);states.append(dict(name=sk.name,shape_age=sk.frame,**info))
assert states[-1]['active'] is False and all(v['active'] for v in states[:-1])
group=bark_group();skin=shade_scion(group);fit_foot();bridge=make_bridge(rings,bark_material(group))
# Update the viewport only to settle deps, leaving the original saved frame and cameras.
bpy.context.view_layer.update()
result=dict(incoming_sha256=digest(bpy.data.filepath),studied_commit='32e9f50541782528caaa21d853642a24752f088b',
    original_trunk=T.name,original_scion=O.name,contact=bridge.name,scope='terminal young leader, not the low root graft',
    added_bridge_vertices=len(bridge.data.vertices),preserved_scion_vertices=len(O.data.vertices),
    base_ring_points=SLOTS,base_radius_gain=.5,older_surface=HOST.name,scion_edited_material=skin,joining_material=bridge.data.materials[0].name,shared_rest_chart=COORD,
    shared_cortex_graph=[(n.name,n.type)for n in group.nodes],
    original_action=K.animation_data.action.name,
    copied_action_slot=getattr(getattr(bridge.data.shape_keys.animation_data,'action_slot',None),'identifier',None),
    bridge_shape_stations=states)
out.parent.mkdir(parents=True,exist_ok=True);receipt.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True, check_existing=False)
result['output_sha256']=digest(out);result['output_bytes']=out.stat().st_size
receipt.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('NATIVE FIRST LEADER SAVED', len(bridge.data.vertices),skin,out,flush=True)

if len(args)>2:
    import runpy
    capture=Path(__file__).resolve().with_name('capture.py')
    sys.argv=[str(capture),'--',args[2],'shoot@1','loupe-back@1']
    runpy.run_path(str(capture),run_name='__main__')
