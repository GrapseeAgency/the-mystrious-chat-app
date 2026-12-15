"""A separate portrait of the native silhouette, with no rescaling of the tree."""
import math
from first_green_utils import *
NS='Still Under the Sky | '
def basis(deg,elevation=7.5):
    psi=math.radians(deg);e=math.radians(elevation)
    eye=V((math.sin(psi)*math.cos(e),-math.cos(psi)*math.cos(e),math.sin(e)))
    rot=(-eye).to_track_quat('-Z','Y')
    return rot,rot@V((1.,0.,0.)),rot@V((0.,1.,0.)),eye
def length(A,axis):
    p=np.asarray(A)@np.asarray(axis);return float(p.max()-p.min())
def fit(scene,orig,source):
    early={int(k):np.asarray(a['points'])for k,a in source['origin'].items()}
    main={int(k):np.asarray(a['points'])for k,a in source['poses'].items()}
    mature=np.concatenate([x for t,x in main.items()if t>=2540])
    candidates=range(-12,55,3)
    yen={a:length(mature,basis(a)[1])+.014*abs(a-12)for a in candidates}
    az=min(yen,key=yen.get)
    rotation,right,up,back=basis(az)
    aspect=844./390.
    def setup(s,tag):
        c=D.cameras.new(NS+tag+' · 390 × 844');c.type='ORTHO';c.sensor_fit='HORIZONTAL';c.ortho_scale=1.
        c.clip_start=.002;c.clip_end=280.;c.dof.use_dof=False
        o=D.objects.new(c.name,c);s.collection.objects.link(o)
        o.rotation_mode='QUATERNION';o.rotation_quaternion=rotation
        # Native view_frame, not an assumed aspect convention, establishes
        # the model-independent world extents of one unit of lens scale.
        r=s.render;scale=(r.resolution_x,r.resolution_y,r.resolution_percentage)
        r.resolution_x=390;r.resolution_y=844;r.resolution_percentage=100
        v=np.array([tuple(p)for p in c.view_frame(scene=s)])
        r.resolution_x,r.resolution_y,r.resolution_percentage=scale
        w=float(np.ptp(v[:,0]));h=float(np.ptp(v[:,1]))
        assert abs(h/w-aspect)<.00001
        return o,w,h
    A,w,h=setup(scene,'PL · The whole maple in portrait');B,wb,hb=setup(orig,'PO · From the seed in portrait')
    assert abs(w-wb)<1.e-7 and abs(h-hb)<1.e-7
    def boxes(P,pose):
        _,r,u,b=pose
        px=P@np.asarray(r);py=P@np.asarray(u);d=P@np.asarray(b)
        return (float(px.min()),float(px.max()),float(py.min()),float(py.max()),float(d.max()))
    def target(P,minimum,margin,elevation=7.5):
        pose=basis(az,elevation)
        x0,x1,y0,y1,d=boxes(P,pose)
        height=y1-y0;width=x1-x0
        lens=max(minimum,(width+margin)/(.87*w),(height+margin)/(.63*h))
        cx=(x0+x1)*.5
        cy=(y0+y1)*.5 + .07*(lens*h)
        # In a tall orthographic photo, the lower rays otherwise start
        # below the stage even with a camera looking down. Move rebased
        # along the same optical axis to keep every ray above the terrain.
        depth=d+max(2.,lens*1.38/math.sin(math.radians(elevation)))
        return dict(x=cx,y=cy,lens=lens,depth=depth,elevation_deg=elevation)
    steady=target(mature,1.2,.40)
    motion={}
    clipmain=[*main]
    for j,t in enumerate(clipmain):
        P=main[t]
        if t>=2540:
            motion[t]=steady.copy()
        else:
            motion[t]=target(P,1.13,.13+(.04 if t<760 else .15))
    # Avoid an optical pulse that would reverse perceived growth at leaf drop.
    width=0.
    for t,q in motion.items():
        q['lens']=max(width,q['lens']);width=q['lens']
    native={}
    for t,P in early.items():
        e=31.5-24.*ramp_share(t,66,158)
        q=target(P,.058,.014 if t<65 else .034,e)
        width0=motion[1]['lens']*ramp_share(t,112,160)
        q['lens']=max(q['lens'],width0)
        if t>=140:
            k=ramp_share(t,128,160)
            for name in ('x','y','depth'):
                q[name]=q[name]*(1.-k)+motion[1][name]*k
        if t>=160:q=motion[1].copy()
        native[t]=q
    def keys_for(ob,rows):
        for t,q in rows.items():
            rr,rt,uu,bb=basis(az,q['elevation_deg'])
            ob.location=rt*q['x']+uu*q['y']+bb*q['depth']
            ob.rotation_quaternion=rr
            ob.data.ortho_scale=q['lens']
            ob.keyframe_insert(data_path='location',frame=t)
            ob.keyframe_insert(data_path='rotation_quaternion',frame=t)
            ob.data.keyframe_insert(data_path='ortho_scale',frame=t)
        for b in (ob,ob.data):
            for c in b.animation_data.action.fcurves:
                for k in c.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    keys_for(A,motion);keys_for(B,native)
    floors=[floor(scene,'Whole maple portrait'),floor(orig,'Whole origin portrait')]
    return dict(whole=A.name,origin=B.name,azimuth_deg=az,size=[390,844],view_per_ortho_unit=[w,h],portrait_layers=floors,
                steady_after_frame=2540,poses=motion,early=native,
                checked_source_points=dict(main={t:len(P)for t,P in main.items()},origin={t:len(P)for t,P in early.items()}))
def ramp_share(t,a,b):
    u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3.-2.*u)


def floor(s,title):
    # The old studio floor has a finite edge outside its original lenses.
    # Only the new opt-in portrait layer receives this low photographic
    # fill. The signed camera view layers are never changed.
    c=D.collections.new(NS+title+' floor extension')
    s.collection.children.link(c)
    m=D.materials.new(NS+'Unbroken low meadow under the portrait');m.use_nodes=True
    N=m.node_tree;p=N.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.95
    v=new(N,'ShaderNodeTexCoord','Ground coordinates',-840,290).outputs['Object']
    n=new(N,'ShaderNodeTexNoise','Broad moss undertones',-638,281);attach(N,n,'Vector',v);n.inputs['Scale'].default_value=.81;n.inputs['Detail'].default_value=2.4
    j=new(N,'ShaderNodeTexNoise','Low short grass grain',-595,22);attach(N,j,'Vector',v);j.inputs['Scale'].default_value=71.;j.inputs['Detail'].default_value=2.1
    z=blend(N,n.outputs['Fac'],(.008,.017,.004,1.),(.035,.056,.011,1.),'Distant moss beside the original lawn',-406,318)
    Z=blend(N,j.outputs['Fac'],z,(.026,.049,.010,1.),'Diffuse ground in the depth of the photograph',-195,240)
    attach(N,p,0,Z)
    bump=new(N,'ShaderNodeBump','Texture never changes the plant',-168,-23);bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.24
    attach(N,bump,'Height',j.outputs['Fac']);attach(N,p,'Normal',bump.outputs[0])
    r=125.;z0=-.036
    fill=obj(c,NS+title+' only, behind signed ground',[(-r,-r,z0),(r,-r,z0),(r,r,z0),(-r,r,z0)],[(0,1,2,3)],[m])
    # Use the original native grass mesh and pigment references as shared
    # instances; the native portrait's deep foreground is not a flat card.
    grass=D.objects['Clearing | low grass between patches of moss'];tiles=[]
    for j in range(8):
        y=-8.12-j*8.42
        patch=D.objects.new(NS+title+' fringe %02d'%j,grass.data);c.objects.link(patch)
        patch.location=(.055*abs(y)+.16*math.sin(2.1*j),y,-.020+.0031*math.sin(1.7*j))
        patch.scale=(1.81,1.21,1.07+.07*math.sin(1.9*j))
        patch.rotation_euler.z=.018*math.sin(2.6*j)+(math.pi if j%2 else 0.)
        patch['shared_native_meadow_mesh']=grass.data.name
        tiles.append(patch.name)
    v=s.view_layers.new(title);v.use=False
    for a in s.view_layers:
        layer=next(x for x in a.layer_collection.children if x.collection==c)
        layer.exclude=a!=v
    if 'origin' in s.name:
        olds=next(a for a in s.view_layers if a.name=='Above the soil')
        # Match the regular outdoor selection and keep the cutaway wall out.
        for a in olds.layer_collection.children:
            if a.exclude and a.collection!=c:
                local=next(q for q in v.layer_collection.children if q.collection==a.collection)
                local.exclude=True
    return dict(scene=s.name,layer=v.name,object=fill.name,name_of_collection=c.name,foreground_tiles=tiles,shared_native_grass=grass.data.name)
