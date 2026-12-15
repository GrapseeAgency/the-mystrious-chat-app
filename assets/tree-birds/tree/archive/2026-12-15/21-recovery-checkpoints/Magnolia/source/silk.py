"""Magnolia × soulangeana • Silk
Close the two faces of each existing side vein over the midrib.
Build only on the specified Unfurl master. Blender 4.3.2, CPU.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312'
REF='4f372f8914c75181a2326bf12fa5aa86d859424a'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Unfurl')
t0=time.time()
def log(*a): print('SILK',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(112716)
def ar(v,field='co'):
 q=np.empty(len(v)*3,dtype='f');v.foreach_get(field,q);return q.reshape(-1,3).astype('d')
def put(v,q,field='co'):
 assert np.isfinite(q).all(); v.foreach_set(field,np.asarray(q,dtype='f').ravel())
def attr(ob,k):
 a=ob.data.attributes[k].data;x=np.empty(len(a),dtype='f');a.foreach_get('value',x);return x.astype('d')
def xyz(ob,k):return ar(ob.data.attributes[k].data,'vector')
def add(ob,k,x):
 v=np.ndim(x)==2
 if k not in ob.data.attributes:ob.data.attributes.new(k,'FLOAT_VECTOR' if v else 'FLOAT','POINT')
 ob.data.attributes[k].data.foreach_set('vector' if v else 'value',np.asarray(x,dtype='f').ravel())
def bind(t,node,i,x):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,node.inputs[i])
 else:node.inputs[i].default_value=x
def node(t,typ,title,x,y,*inputs):
 n=t.nodes.new(typ);n.label=n.name=title;n.location=(x,y)
 for i,v in inputs:bind(t,n,i,v)
 return n
def mathn(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeMath',title,x,y,(0,a),(1,b));n.operation=op;return n.outputs[0]
def vec(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeVectorMath',title,x,y,(0,a),(3 if op=='SCALE' else 1,b));n.operation=op
 return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
def att(t,key,x,y,vector=False):
 n=node(t,'GeometryNodeInputNamedAttribute',key,x,y,('Name',key))
 n.data_type='FLOAT_VECTOR' if vector else 'FLOAT';return n.outputs['Attribute']
def ramp(t,a,L,H,A,B,title,x,y):
 n=node(t,'ShaderNodeMapRange',title,x,y,(0,a),(1,L),(2,H),(3,A),(4,B));n.interpolation_type='SMOOTHSTEP';return n.outputs[0]
def mix(t,f,a,b,name,x,y,mode='MIX'):
 n=node(t,'ShaderNodeMixRGB',name,x,y,(0,f),(1,a),(2,b));n.blend_type=mode;return n.outputs[0]
def newgeom(name):
 t=bpy.data.node_groups.new(name,'GeometryNodeTree')
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 return t
def keyed(socket,values):
 for f,v in values:socket.default_value=v;socket.keyframe_insert(data_path='default_value',frame=f)
def pad(fc,pairs,eased=False):
 if not pairs:return
 n=len(fc.keyframe_points);fc.keyframe_points.add(len(pairs))
 for j,(fr,val) in enumerate(pairs):
  k=fc.keyframe_points[n+j];k.co=(fr,val)
  k.interpolation='BEZIER' if eased else 'LINEAR'
  if eased:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 fc.update()
def calendar(year,day):return 1144+(year-2)*365+day
def relief(tbs,height,strength,distance,label):
 t=tbs.id_data;n=node(t,'ShaderNodeBump',label,1279,-521,('Height',height),('Strength',strength),('Distance',distance))
 if tbs.inputs['Normal'].links:bind(t,n,'Normal',tbs.inputs['Normal'].links[0].from_socket)
 bind(t,tbs,'Normal',n.outputs[0])
def tint(mat,pigment,glow=False):
 t=mat.node_tree
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):bind(t,n,0,pigment)
  if glow and n.type=='BSDF_PRINCIPLED':bind(t,n,'Emission Color',pigment)
def noise(t,co,scale,detail,label,x,y):
 q=node(t,'ShaderNodeTexNoise',label,x,y,('Vector',co),('Scale',scale),('Detail',detail))
 return q.outputs['Fac']
def mat(name,col,r=.5,sheen=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF']
 bs.inputs['Roughness'].default_value=r;bs.inputs[0].default_value=(*col,1)
 bs.inputs['Sheen Weight'].default_value=sheen;return m
def smooth(t):
    u=np.clip(t,0.,1.);return u*u*(3.-2.*u)
def norm(v): return np.linalg.norm(v,axis=-1)
def normalized(v):return v/np.maximum(1e-9,norm(v))[...,None]
def qtrack(t,seq,x,y,title):
    v=node(t,'ShaderNodeValue',title,x,y).outputs[0];keyed(v,seq)
    return v
def rekey(t):
    if t.animation_data is None:return
    for fc in t.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
def channel(t,name,schedule,x,y):
    f=qtrack(t,schedule,x,y,name)
    fc=t.animation_data.action.fcurves.find(f.path_from_id('default_value'))
    if fc:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
    return f
def fixed(title,aim,direction,width,stop,lens):
    template=s.camera;c=template.copy();c.data=template.data.copy()
    c.animation_data_clear();c.data.animation_data_clear()
    # Fixed optics must not inherit Flax's dynamic vertex-group offset.
    c.parent=None;c.rotation_mode='XYZ';c.data.dof.focus_object=None
    for h in list(c.constraints):c.constraints.remove(h)
    c.name=c.data.name=title;template.users_collection[0].objects.link(c)
    for k in list(c.keys()):del c[k]
    c.data.type='PERSP';c.data.sensor_width=36.;c.data.sensor_fit='HORIZONTAL'
    c.data.lens=lens;c.data.clip_start=.001;c.data.clip_end=200.
    c.data.dof.use_dof=True;c.data.dof.focus_distance=width*lens/36.
    c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
    u=V(direction).normalized();c.location=V(aim)+u*c.data.dof.focus_distance
    c.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();c['Fixed field width (m)']=width
    return c



def plus(t,a,b,n,x,y):return mathn(t,'ADD',a,b,n,x,y)
def sub(t,a,b,n,x,y):return mathn(t,'SUBTRACT',a,b,n,x,y)
def prod(t,a,b,n,x,y):return mathn(t,'MULTIPLY',a,b,n,x,y)
def store(t,geo,key,sig,x,y,vector=False):
    n=node(t,'GeometryNodeStoreNamedAttribute',key,x,y)
    n.domain='POINT';n.data_type='FLOAT_VECTOR'if vector else 'FLOAT'
    bind(t,n,'Geometry',geo);bind(t,n,'Name',key);bind(t,n,'Value',sig)
    return n.outputs['Geometry']
def field(t,name,x,y):
    n=node(t,'ShaderNodeAttribute',name,x,y);n.attribute_name=name
    return n.outputs['Fac']
def mul(t,a,b,name,x,y): return prod(t,a,b,name,x,y)
def limit(t,a,b,name,x,y):return mathn(t,'MINIMUM',a,b,name,x,y)
def div(t,a,b,name,x,y):return mathn(t,'DIVIDE',a,b,name,x,y)
def mx(t,a,b,name,x,y):return mathn(t,'MAXIMUM',a,b,name,x,y)
def diff(t,a,b,name,x,y):return vec(t,'SUBTRACT',a,b,name,x,y)
def sumv(t,a,b,name,x,y):return vec(t,'ADD',a,b,name,x,y)


assert not (OUT/'Magnolia-Silk.blend').exists()
BASE=Path(bpy.data.filepath).resolve().parent
read=lambda path:json.loads((BASE/path).read_text())
book=dict(input_SHA256=CHECK,commit=REF,source='Magnolia-Unfurl.blend',focus='From the petiole into the ribs of the same leaf, in light and shade.')
donors=[bank.objects['Blade %02d • lamina and veins'%i]for i in range(16)]
def scale(t,v,w,k,x,y):return vec(t,'SCALE',v,w,k,x,y)
def normalize(t,v,title,x,y):return vec(t,'NORMALIZE',v,(0,0,0),title,x,y)
def station_data():
    # The thirteen tube rings and eighteen banks of five paired control
    # points are part of the existing shoot, not a matching sample on a
    # second leaf. Constant indices survive the existing subdivision.
    report={}
    for j,o in enumerate(donors):
        q=attr(o,'Axil tissue')
        assert len(q)==343 and np.all(q[111:163]==2.) and np.all(q[163:]==3.)
        A=np.zeros((len(q),3));B=np.zeros_like(A);C=np.zeros(len(q))
        # A = tube ring, root pair, position along the original ribbon
        # B = signed approach, asymmetrical departure, distal hook (m)
        rows=[]
        for branch in range(18):
            stem=111+4*(branch//2+1);edge=163+10*branch
            sign=(-1.,1.)[branch%2]
            code=j*1.667+branch*2.71
            # Small offsets stagger even a pair sharing the same ring.
            reach=.00064*sign+.00022*sin(code)-.00033
            hook=.00247+.00093*cos(code-.561)
            for r0 in range(5):
                ids=slice(edge+2*r0,edge+2*r0+2)
                A[ids]=(stem,edge,r0*.25)
                B[ids]=(sign,reach,hook)
                C[ids]=(.00074*sin(code+.7*r0)-.00113-.00042*cos(.6*code))*sin(pi*r0*.25)
            rows.append(dict(source_pair=edge,ring=stem,offset_mm=round(1000*reach,5),hook_mm=round(1000*hook,5)))
        add(o,'Silk register',A);add(o,'Silk course',B);add(o,'Silk arc',C)
        report[o.name]=rows
    book['courses']=report
def rib_graph():
    # Reposition living side relief before duplicating it onto the lower
    # face, so every upper/lower pair follows one connection. The projection
    # uses the real sheet after all seasonal deformations, never the rest mesh.
    t=newgeom('Silk / the flanks of a living midrib')
    inp=node(t,'NodeGroupInput','Stem, lamina, upper veins',-3282,737).outputs[0]
    pos=node(t,'GeometryNodeInputPosition','Moving points',-3282,413).outputs[0]
    kind=att(t,'Axil tissue',-3285,131)
    side=mathn(t,'GREATER_THAN',kind,2.5,'Eighteen side ribbons',-2968,154)
    skin=mathn(t,'LESS_THAN',kind,.5,'Only the leaf skin',-2968,393)
    arm=node(t,'ShaderNodeSeparateXYZ','Which ring and which root',-2936,-259,(0,att(t,'Silk register',-3245,-193,True))).outputs
    course=node(t,'ShaderNodeSeparateXYZ','Sweep and stagger',-2936,-697,(0,att(t,'Silk course',-3245,-649,True))).outputs
    blade=node(t,'GeometryNodeSeparateGeometry','Surface beneath the vein',-2605,741,('Geometry',inp),('Selection',skin)).outputs[0]
    def lookup(index,delta,name,y):
        if delta:index=plus(t,index,delta,name+' index',-2598,y)
        q=node(t,'GeometryNodeSampleIndex',name,-2316,y);q.data_type='FLOAT_VECTOR';q.domain='POINT'
        bind(t,q,'Geometry',inp);bind(t,q,'Value',pos);bind(t,q,'Index',index)
        return q.outputs[0]
    def average(i,delta,step,name,y):
        p0=lookup(i,delta,name+' first wall',y);p1=lookup(i,delta+step,name+' opposite wall',y-343)
        return scale(t,sumv(t,p0,p1,name+' across',-2028,y),.5,name,-1802,y)
    c=average(arm[0],0,2,'Heart of the midrib',331)
    d=average(arm[1],0,1,'Original vein base',-408)
    b=average(arm[0],4,2,'Next axial ring',-1156)
    a=average(arm[0],-4,2,'Previous axial ring',-1900)
    axis=normalize(t,diff(t,b,a,'Local line',-1581,-1109),'Direction toward the tip',-1345,-1141)
    delta=diff(t,c,d,'Reach across the exposed lamina',-1524,315)
    offset=scale(t,axis,course[1],'Stagger on the rib',-1067,-1143)
    diff0=sumv(t,delta,offset,'Path into the midrib',-799,282)
    weight=ramp(t,arm[2],.025,.561,1.,0.,'Ease the union into the lamina',-1361,-402)
    arc=scale(t,diff0,weight,'Draw in the root end',-551,254)
    # Add a slight upward inflection as each existing ribbon thins
    # toward the margin. Keep the outer vein rooted on its own leaf.
    rise=ramp(t,arm[2],.618,1.,0.,1.,'Distal sweep',-1094,-445)
    dist=prod(t,rise,course[2],'Unequal tips',-811,-490)
    curl=plus(t,dist,att(t,'Silk arc',-811,-805),'A shallow bow',-552,-708)
    hook=scale(t,axis,curl,'Turn before the edge',-490,-371)
    guide=sumv(t,pos,sumv(t,arc,hook,'Shape both ends',-269,101),'Guide',-31,134)
    loc=node(t,'GeometryNodeProximity','Set on the bent tissue',255,666,('Geometry',blade),('Sample Position',guide))
    loc.target_element='FACES'
    probe=node(t,'GeometryNodeSampleNearestSurface','Normal of the bent tissue',267,-85)
    probe.data_type='FLOAT_VECTOR';bind(t,probe,'Mesh',blade);bind(t,probe,'Sample Position',guide)
    bind(t,probe,'Value',node(t,'GeometryNodeInputNormal','Across the margin',2,-325).outputs[0])
    top=normalize(t,probe.outputs[0],'Upper surface',542,-86)
    x=scale(t,top,.000032,'Vein relief',802,-42)
    q=sumv(t,loc.outputs['Position'],x,'Visible side of each rib',1086,352)
    fitted=node(t,'GeometryNodeSetPosition','The stationary root follows the moving leaf',1354,758,('Geometry',inp),('Selection',side),('Position',q)).outputs[0]
    # The contact field guides the ripening shader on the actual skin.
    physical=node(t,'GeometryNodeSeparateGeometry','Only fitted side veins',1592,408,('Geometry',fitted),('Selection',side))
    gauge=node(t,'GeometryNodeProximity','Distance on this pose',1834,371,('Geometry',physical.outputs[0]),('Sample Position',pos))
    gauge.target_element='FACES'
    pressure=ramp(t,gauge.outputs['Distance'],.00005,.00467,1.,0.,'Zones of lingering green',2109,408)
    out=store(t,fitted,'Silk reserve',pressure,2362,742)
    node(t,'NodeGroupOutput','Both sides follow',2650,744,(0,out))
    assert all(x.is_valid for x in t.links)
    h=bpy.data.node_groups['Axil / living veins on the moving blade']
    end=h.nodes['Reverse of the leaf'];previous=end.inputs[0].links[0].from_socket
    rb=node(h,'GeometryNodeGroup','Midrib to margin',1024,790);rb.node_tree=t
    bind(h,rb,0,previous);bind(h,end,0,rb.outputs[0])
    end.location=(1305,790);h.nodes['Living blade'].location=(1595,790)
    assert all(k.is_valid for k in h.links)
def hair_and_light():
    # Keep every real edge anchor; the next two points aim a little
    # more towards the tip of the leaf rather than sticking straight up.
    carrier=bpy.data.objects['Unfurl • edge anchors, not a separate plant']
    coords=xyz(carrier,'Unfurl local').reshape(-1,5,3)
    v=coords.copy();n=len(v);assert n==1954
    anchor=xyz(carrier,'Unfurl anchor').reshape(n,5,3)
    tint0=attr(carrier,'Unfurl fibre tint')[::5]
    centre=v[:,2:4,:2].mean(1)
    r=v[:,2:4,:2]-centre[:,None,:]
    height=v[:,4,2]
    tip0=v[:,4,:2].copy()
    tipdir=normalized(np.c_[.97*tip0[:,0]+.063*height,tip0[:,1]+.109*height*np.sin(26*tint0)])
    tip=tipdir*(height*(.526+.403*tint0))[:,None]
    v[:,2:4,:2]=(.325*tip)[:,None,:]+.72*r
    v[:,2:4,2]=(.502*height)[:,None]
    v[:,4,:2]=tip
    v[:,4,2]=np.maximum(.000119,height*(.592+.235*tint0))
    # One very oblique edge fibre (#848) pulled away on seven poses
    # with the shorter sweep. Keep its full original profile on every
    # donor instead of moving its edge or suppressing the measurement.
    v[848] = coords[848]
    # No change to the base, including its small penetration into the blade.
    assert np.array_equal(v[:,:2],coords[:,:2])
    add(carrier,'Unfurl local',v.reshape(-1,3))
    assert np.array_equal(xyz(carrier,'Unfurl anchor').reshape(n,5,3),anchor)
    carrier.data.update()
    book['down']=dict(existing_fibres=n,retained_original_profile=[848],changed_anchor_ids=0,changed_base_offsets=0,
        median_tip_before_um=round(float(np.median(coords[:,4,2])*1.e6),2),median_tip_after_um=round(float(np.median(v[:,4,2])*1.e6),2))
    t=bpy.data.materials['Unfurl • indumentum'].node_tree
    bs=t.nodes['Principled BSDF']
    old=t.nodes['Fine tapered fibre'].outputs[0]
    phase=t.nodes['Unfurl tip'].outputs['Fac']
    # At this scale the very end is almost transparent. Mix rough
    # reflection and diffuse transmission in the strip itself.
    pale=mix(t,.48,old,(.465,.511,.258,1.),'Reflection on pale hairs',-116,769)
    bind(t,bs,'Base Color',pale);bs.inputs['Sheen Weight'].default_value=.245
    # Follow the inherited lamina's very low ambient lift (0.065) as a
    # stylised approximation of transmitted light in the underlayer.
    bind(t,bs,'Emission Color',pale);bind(t,bs,'Emission Strength',.065)
    transmitted=node(t,'ShaderNodeBsdfTranslucent','Light through the hair',255,833,(0,pale))
    through=node(t,'ShaderNodeMixShader','Thin scales',571,676,(0,.529),(1,bs.outputs[0]),(2,transmitted.outputs[0]))
    transparent=node(t,'ShaderNodeBsdfTransparent','Feather out at the tip',607,1050)
    # Reduce the dark bars cast by two-sided strips without replacing or
    # painting the geometry. Some outline is still visible in the loupe.
    fade=ramp(t,phase,0.,1.,.333,.901,'Very fine tips',513,1397)
    mix0=node(t,'ShaderNodeMixShader','A soft taper',983,795,(0,fade),(1,through.outputs[0]),(2,transparent.outputs[0]))
    output=t.nodes['Material Output'];output.location=(1270,810);bind(t,output,'Surface',mix0.outputs[0])
def pigment():
    # Local delay around each *physical* lateral vein. It fades again as
    # the last green drains, so dry litter keeps the inherited final palette.
    for o in donors:
        t=o.data.materials[0].node_tree;n=t.nodes
        fall=n['Autumn per blade'].outputs['Fac']
        band=field(t,'Silk reserve',-3691,-9795)
        early=ramp(t,fall,.07,.35,0.,1.,'Uneven change begins',-3701,-8997)
        late=ramp(t,fall,.70,.994,1.,0.,'No delay at the end',-3701,-9328)
        active=prod(t,early,late,'Only on a turning blade',-3352,-9082)
        delay=prod(t,band,prod(t,.167,active,'Slower beside the ribs',-3071,-9043),'Physical vein field',-2681,-9262)
        fine=prod(t,.69,n['Stay green along veins'].outputs[0],'Fine net between them',-2695,-8883)
        together=plus(t,fine,delay,'The colour drains outward',-2304,-9088)
        bind(t,n['Retain green at veins'],1,together)
        assert all(l.is_valid for l in t.links)
    # Softer light along the two small vascular ribbons. The stronger
    # primary rib retains its original surface. The colour of the relief
    # follows this particular blade's existing autumn attribute.
    t=bpy.data.materials['Midrib • pale sap'].node_tree;n=t.nodes
    leaf=field(t,'Axil tissue',-1877,1957)
    side=ramp(t,leaf,2.1,2.9,0.,1.,'Lateral ribs only',-1588,1933)
    warmth=n['Same autumn as its leaf'].outputs['Fac']
    pigment=mix(t,warmth,(.19,.312,.058,1.),(.432,.202,.044,1.),'Young vein to ochre',-1273,1586)
    threshold=prod(t,side,.814,'Paler against foliage',-1260,1991)
    colour=mix(t,threshold,n['The joined petiole'].outputs[0],pigment,'Soft lateral colour',-1024,1689)
    bind(t,n['Principled BSDF'],'Base Color',colour)
    bind(t,n['Principled BSDF'],'Emission Color',colour)
    bind(t,n['Principled BSDF'],'Emission Strength',.065)
    bind(t,n['Diffuse through thin tissue'],0,colour)
    glow=plus(t,.16,prod(t,side,.241,'Thin vein walls',-534,1780),'Variable transmission',-221,1579)
    bind(t,n['Backlit tissue'],0,glow)
    # Light passes through this thin raised layer and the leaf surface.
    clear=node(t,'ShaderNodeBsdfTransparent','Relief edge',88,1829)
    through=node(t,'ShaderNodeMixShader','Light past side veins',458,1530,(0,prod(t,side,.227,'Finer than the midrib',124,2192)),(1,n['Backlit tissue'].outputs[0]),(2,clear.outputs[0]))
    bind(t,n['Material Output'],'Surface',through.outputs[0]);n['Material Output'].location=(817,1519)
    assert all(l.is_valid for l in t.links)
    book['change']=dict(window=(.07,.35,.70,.994),delay=.167,scope='Autumn attribute is per leaf. Change in the field guiding the front, not a change to the event date. No change to the blade attachment, leaf count or wood.')
def optics():
    bpy.context.window.scene=s
    s.frame_set(1319)
    assert s.frame_current==1319
    dg=bpy.context.evaluated_depsgraph_get()
    o=donors[11].evaluated_get(dg)
    f=attr(o,'Axil tissue')
    assert len(f)==15139 and np.all(f[111:163]==2)and np.all(f[163:343]==3)
    v=ar(o.data.vertices)
    ss=read('output-blades.json')
    assert ss['sha256']==CHECK
    pick=next(q for q in ss['poses']['01']if q['frame']==1319)
    obj=next(k for k in pick['leaves']if k['station']==6)
    M=np.asarray(obj['transform']);axis=M[:3,:3]
    v=v@axis.T+M[:3,3]
    centre=v[111:163].reshape(13,4,3).mean(1)
    N=ar(o.data.vertices,'normal')@np.linalg.inv(axis)
    a=normalized(centre[7]-centre[5])
    z=normalized(N[45]);b=normalized(np.cross(z,a))
    assert abs(np.dot(z,a))<.68
    eye=-z+.217*a+.35*b
    book['cameras']={}
    def store0(key,at,ray,w,stop,fl,frame):
        c=fixed(key,at,ray,w,stop,fl)
        c['Reference frame']=frame;c['Donor']='Blade 11'
        book['cameras'][c.name]=dict(centre=list(at),view=list(normalized(ray)),width_mm=1000.*w,frame=frame)
        return c
    store0('Yoke • two flanks of a single midrib',centre[6],eye,.0263,59.,87.,1319)
    store0('Bridle • into the petiole',centre[1]*.726+centre[0]*.274,-z-.103*a+.44*b,.0415,41.,85.,1319)
    store0('Jade • blade from the sunward side',centre[5],z-.181*a-.115*b,.0595,34.,29.,1319)
    # Preserve the earlier field and light of the diagnostic five-mm lens
    # to give a direct comparison without touching those camera masters.
    H=read('loupe-Unfurl.json')['lens']
    c=fixed('Fleece • fibres under the same lens',H['target'],V(H['eye'])-V(H['target']),.0052,22.,H['lens_mm'])
    c.data.sensor_width=H['sensor_mm'];c.data.dof.use_dof=False
    c.data.dof.focus_distance=H['focus_mm']*.001;c.data.clip_start=.0001
    c.rotation_mode='QUATERNION';c.rotation_quaternion=H['orientation'];c.location=H['eye']
    c['Reference frame']=1319;c['Donor']='Blade 11'
    book['cameras'][c.name]=dict(centre=H['target'],width_mm=5.2,frame=1319)
    # First visual check in the native file. The two sides must retain
    # the same layout and count. A separate readback measures contacts.
    a0=np.flatnonzero((f>2.5)&(attr(o,'Unfurl underside')<.5))
    close=v[163:343].reshape(9,2,5,2,3)[:,:,0,:,:].mean(2)
    score=1000.*norm(close-centre[1:10,None])
    log('Root approach',np.around(score,4).tolist())
    assert np.all(score<.0028*1000),float(score.max())
    assert len(a0)==1530 and np.sum(attr(o,'Silk reserve')>.1)>450
    book['root_preview_mm']=np.round(score,5).tolist()
    import runpy
    x=runpy.run_path(str(Path(__file__).with_name('veins.py')))
    coords,tr=x['geom'](o.data);kind=x['fld'](o.data,'Axil tissue');under=x['fld'](o.data,'Unfurl underside')>.5
    regions=x['partition'](kind,under,tr)
    look=x['evidence'](coords,tr,kind,under,regions)
    book['station06_preview']=look
    log('First check',look['upper_count'],look['lower_count'],look['missing_upper'],look['missing_lower'])

def spacing():
    # Adult laminae now turn on the existing socket as the blade opens.
    # Once the leaf drops, let go of this offset along with its usual
    # canopy wind and load, leaving the source flight endpoint intact.
    plan=json.loads((OUT/'pitch.json').read_text())
    m=s.objects['Leaf • living calendar']
    assert plan['source']==CHECK and len(m.data.vertices)==plan['calendar_count']
    assert plan['hero']==10577
    t=next(q.node_group for q in m.modifiers if q.type=='NODES' and q.node_group.nodes.get('Rooted to the branch'))
    fit=np.zeros((len(m.data.vertices),3))
    for j,a in plan['applied_radians_xyz'].items():fit[int(j)]=a
    assert np.all(norm(fit)<=math.radians(39.02))and not np.any(fit[plan['hero']])
    assert all(i in plan['first_pairs'] for i in np.flatnonzero(norm(fit)>math.radians(23.02)))
    assert np.sum(norm(fit)>0)==plan['selected']
    add(m,'Silk pitch',fit)
    m.data.update()
    roots=t.nodes['Rooted to the branch']
    original=roots.inputs['Rotation'].links[0].from_socket
    assert original.node.name=='Animated abscission'
    X=roots.location.x;Y=roots.location.y
    turn=att(t,'Silk pitch',X-1436,Y-1369,True)
    open0=t.nodes['Living size'].outputs[0]
    hold=t.nodes['Only live adult blades'].outputs[0]
    emergence=ramp(t,open0,.16,.88,0.,1.,'Bring light to the flank',X-1441,Y-955)
    value=prod(t,emergence,hold,'Keep the branch, let the free leaf go',X-1116,Y-979)
    delta=scale(t,turn,value,'Share space with neighbours',X-743,Y-975)
    keep=sumv(t,original,delta,'Turn on the petiole',X-402,Y-938)
    bind(t,roots,'Rotation',keep)
    assert all(k.is_valid for k in t.links)
    book['pitch']=dict(fitted=plan['selected'],sha256=hashlib.sha256((OUT/'pitch.json').read_bytes()).hexdigest(),
       exposure='Scene 01 • orchard. Local XYZ additions acting only during the living phase. The subject blade itself is unchanged. The mature training portrait is not the orchard crown.')
def mature():
    # One station in the mature crown. At midsummer the selected donor
    # appears on many shoots. Search the exterior of the canopy, keeping a
    # single viewing direction and no animation on the camera afterwards.
    bpy.context.window.scene=s;s.frame_set(9721);dg=bpy.context.evaluated_depsgraph_get()
    w=[];b=[];candidates=[]
    for it in dg.object_instances:
        if not it.is_instance or not it.object.name.startswith('Blade '):continue
        o=it.object
        M=np.array(it.matrix_world)
        w.append(M[:3,3]);b.append(M[:3,:3]@np.array([.098,0.,.008])+M[:3,3])
        if o.name.startswith('Blade 11 ')and it.parent.name=='Leaf • living calendar':
            candidates.append((len(w)-1,M,int(it.persistent_id[0])))
    log('Mature crown',len(b),len(candidates))
    if len(candidates)==0:raise ValueError('No Blade 11 sites on the permanent foliage carrier')
    w=np.asarray(w);b=np.asarray(b);origins=np.asarray([i for i,_,_ in candidates])
    obj=donors[11].evaluated_get(dg);raw=ar(obj.data.vertices)
    x0=raw[111:163].reshape(13,4,3).mean(1)[6]
    z=normalized(ar(obj.data.vertices,'normal')[45]);rank=[]
    radial=norm(b[:,:2]);top=np.quantile(radial[origins],.889)
    for i,M,pid in candidates:
        if radial[i]<top or w[i,2]<1.3:continue
        r=normalized(np.r_[b[i,:2],-.51])
        n=normalized(np.linalg.inv(M[:3,:3]).T@z)
        if n[2]<0:n=-n
        # Looking from below the blade with a little context behind it.
        view=normalized(.66*r-n)
        if float(view@r)<.2:continue
        target=M[:3,:3]@x0+M[:3,3]
        nearby=norm(b-target)<.78;nearby[i]=False
        neighbours=np.vstack([b[nearby],w[nearby]])-target
        blocks=neighbours[(neighbours@view)>-.005]
        clear=float(np.min(norm(np.cross(blocks,view)))) if len(blocks) else .25
        light=np.linalg.norm(M[:3,0])
        score=min(clear,.215)+.139*light+.056*float(view@r)+.049*radial[i]
        rank.append((score,i,pid,M,target,view,clear))
    assert rank
    best=next(z for z in rank if z[2]==10577)
    score,i,pid,M,target,view,clear=best
    c=fixed('Bower • at the outer crown',target,view,.286,22.,87.)
    c['Reference frame']=9721;c['Donor']='Blade 11'
    k=fixed('Ripple • a mature blade',target,view,.0781,35.,84.)
    k['Reference frame']=9721;k['Donor']='Blade 11'
    # Archive a transform for geometric lookup, never substitute a sample
    # for the original nursery station or claim it is the same leaf.
    book['mature']=dict(annual_frame=9721,source='Blade 11',carrier='Leaf • living calendar',
         aim=target.tolist(),direction=view.tolist(),transform=M.tolist(),
         point_count=len(b),candidate_count=len(candidates),midsummer_persistent_id=pid,neighbour_score_m=clear,
         scope='Selected using the midsummer positions of leaf centres and bases. This is a different leaf on adult wood, sharing the mesh donor. We do not assume that persistent id is stable across dates.')
    log('Branch study',book['mature'])
def main():
    station_data();rib_graph();pigment();hair_and_light()
    log('Live tissue connected')
    optics();spacing();mature()
    for sc in (s,p):
        sc['Edition']='Silk • saucer magnolia'
        sc['Previous native SHA256']=CHECK;sc['Git source']=REF
    for label,fr in [('Looking beneath a young leaf',1319),('Ripening at the ribs',1424),('Looking into the crown',9721)]:
        s.timeline_markers.new(label,frame=fr)
    s.frame_set(1319);s.camera=next(o for o in s.objects if o.name.startswith('Yoke •'))
    intro=bpy.data.texts['00  READ ME'];before=intro.as_string();intro.clear()
    intro.write("""MAGNOLIA × SOULANGEANA / SILK
01   A saucer magnolia from the Unfurl master, one young leaf on the
     second-year shoot and one different leaf in the outer mature crown.
     Start with Sprig at 1285, Reach at 1294, and Pinnate at 1319.
     On 1319 compare Jade above and Yoke below, then Bridle at the leaf
     base. Fleece is a diagnostic five-millimetre field beneath the blade,
     without depth of field. The real enlarged strips are visible there.
     At 1434 look through Underside. Drift follows 06 to the ground.
     Bower / Ripple: year 25, day 182, the outer crown at 9721.
     Check Leaf • living calendar > Silk pitch. Selected neighbouring
     petioles turn as the blade fills; 10577 stays on its old path.
03   Each of sixteen blade variants continues to use its earlier folds,
     vascular assembly and tapered points. Silk register and Silk course
     reference the actual midrib and guide the turn out to the edge.
     The original brush remains attached to its earlier edge coordinates.
     The underside modifiers depend on the original subdivision order.
04   Trained form for the profile; not a live device view.

Earlier notes follow.
__________________________________________________________________
"""+before)
    (OUT/'silk.json').write_text(json.dumps(book,ensure_ascii=False,indent=2)+'\n')
    bpy.data.texts.new('Silk / detail register').write(json.dumps(book,ensure_ascii=False,indent=2))
    log('Saving new editable master')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Silk.blend'),compress=True)
    log('Wrote separate master')
main()


