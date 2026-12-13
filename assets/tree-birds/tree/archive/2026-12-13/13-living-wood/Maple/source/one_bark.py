"""One bark | Acer palmatum. Add growth-driven shape keys and age colours to Rootward's original organs.
Only the new destination is saved. No handlers, linked files or runtime scripts are required.
"""
import bpy, numpy as np, sys, json, hashlib, time
from pathlib import Path
from mathutils import Vector as V
from math import pi
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here));sys.dont_write_bytecode=True
from bark_fit import fit, collar, norm, smooth
D=bpy.data;C=D.collections;s=bpy.context.scene
src=Path(D.filepath).resolve();dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert src!=dest and not dest.exists()
parent=hashlib.sha256(src.read_bytes()).hexdigest()
assert parent=='086d05d30e5265a87e60c016e94bc8e3fcaad1c8cccd98c9d17b68285a0b92d3'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
def say(*args):print('BARK',*args,flush=True)
def find(group,prefix):return next(x for x in group if x.name.startswith(prefix))
def read(o,k):
    pts=o.data.shape_keys.key_blocks[k].data;A=np.empty(len(pts)*3,'f')
    pts.foreach_get('co',A);return A.reshape(-1,3)
def channel(o,k,n=1):
    a=np.empty(len(o.data.vertices)*n,'f')
    o.data.attributes[k].data.foreach_get('vector'if n==3 else'value',a)
    return a if n==1 else a.reshape(-1,3)
def put(o,k,values,n=1):
    o.data.attributes.new(k,'FLOAT'if n==1 else 'FLOAT_VECTOR','POINT')
    o.data.attributes[k].data.foreach_set('vector'if n==3 else'value',np.asarray(values,'f').ravel())
W={x['source_organ_id']:x for x in C['Source woody axes'].objects}
S=[find(s.objects,'Cambium | fluted collar')]+sorted((x for x in s.objects if x.name.startswith('Silver branch')),key=lambda x:x.name)
routes=[o['leader_organs'if i==0 else'axes'].split(',') for i,o in enumerate(S)]
ids=[j for route in routes for j in route]
assert len(set(ids))==114 and len(S)==4 and s.frame_end==2772 and len(W)==2889
s.name='Maple | One Bark'
s['parent_maple_sha256']=parent
s['starting_commit']='b789642c589e4a047a21df6cd878f24f302c9862'
s.frame_set(1)
# Sample the exact authoring coefficients before touching any action.
def model(o,n):
    basis=read(o,0).reshape(-1,n,3).astype(float)
    motion=o.data.shape_keys.animation_data.action.fcurves
    modes=[]
    for k in list(o.data.shape_keys.key_blocks)[1:]:
        f=motion.find(k.path_from_id('value'))
        modes.append(((read(o,k.name)-read(o,k.relative_key.name)).reshape(basis.shape),
           f.evaluate if f else lambda t,v=k.value:v))
    def evaluate(t):
        A=basis.copy()+np.asarray(o.location)
        for delta,curve in modes:
            weight=curve(t)
            if abs(weight)>1e-9:A+=weight*delta
        return A
    return basis,evaluate
core={k:model(W[k],16)[1] for k in ids}
skin=[model(o,76 if i==0 else 24)for i,o in enumerate(S)]
dispatch={}
def raw(k,t):
    ref,current=skin[k]
    T=current(t)
    p=np.vstack([core[v](t).reshape(-1,3)for v in routes[k]])
    jacket=fit(ref,T,p,k==0)
    if k:
        parent_id=W[routes[k][0]]['source_parent_id']
        ring=core[parent_id](t)
        pos=min(len(ring)-1,int(W[routes[k][0]]['attachment_along']*len(ring)))
        width=norm(ring[pos]-ring[pos].mean(0)).mean()
    else:width=0
    delta=collar(ref,T+jacket,k==0,width)
    return jacket,delta
def attach(o,label,base,offset,weights):
    k=o.shape_key_add(name=label,from_mix=False)
    k.data.foreach_set('co',np.asarray(base+offset,dtype='f').ravel())
    act=o.data.shape_keys.animation_data.action
    f=act.fcurves.new(k.path_from_id('value'),action_group='One Bark | radial response')
    for t,v in weights:
        p=f.keyframe_points.insert(t,v,options={'FAST'});p.interpolation='LINEAR'
    f.update()
def width(t):
    ring=core[ids[0]](t)[0]
    return norm(ring[:8]-ring[8:]).mean()
chron=[(t,width(t)) for t in range(1,2773,3)]
# The four original skins have independent onsets. Early bark gradually
# envelops the internal growth; once settled, the weights change with
# that tree's own ring deposition, including its still winter intervals.
schedules=[
    [720,752,781,813,849,890,930,960,1029,1129,1309,1489,1669],
    [1579,1617,1645,1669,1709,1749],
    [1610,1635,1654,1669,1709,1749],
    [1395,1442,1489,1527,1570,1610,1669]]
for k,o in enumerate(S):
    base,calc=skin[k]
    begin=schedules[k][0]
    ts=schedules[k]+[1801,1848,1952,1998,2036,2133,2190,2218,2316,2370,2400,2500,2554,2580]
    lag=[110,90,93,116][k]
    rows=[]
    for i,t in enumerate(ts[1:],start=1):
        a=ts[i-1];b=ts[i+1]if i+1<len(ts)else 2772
        jacket,ridge=raw(k,t)
        gain=float(smooth((t-begin)/lag))
        # The ridges appear later than the first layer of closed bark.
        answer=float(smooth((t-begin-44)/(lag*1.6)))
        delta=gain*jacket+answer*ridge
        def interval(a,b):
            if a<=(960 if k==0 else 1749):return [(a,0.),(b,1.)]
            lo=width(a);high=width(b)
            if high-lo<1.e-6:return[(a,0.),(b,1.)]
            u=[(t,float(np.clip((z-lo)/(high-lo),0.,1.)))for t,z in chron if a<t<b]
            return [(a,0.)]+u+[(b,1.)]
        points=interval(a,t)
        if b<2772:points+=[(j,1.-v)for j,v in interval(t,b)[1:]]
        tag='Undercurrent | %04d'%t
        attach(o,tag,base,delta,points)
        rows.append(dict(frame=t,layer=tag,max_mm=round(float(1000*norm(delta).max()),6),
            seam_mm=round(float(1000*norm(answer*ridge).max()),6),points=len(points)))
    o['periderm_routes']=','.join(routes[k])
    dispatch[o.name]=dict(rows=rows,start=begin,route=routes[k],n=len(base))
    # Rest-space pore map follows the stitched bark. Store all original
    # coordinates as well: the old surface is still available by name.
    before=channel(o,'outer_grain',3);put(o,'grain_before_closure',before,3)
    o.data.attributes['outer_grain'].data.foreach_set('vector',np.asarray(before+delta.reshape(-1,3),'f').ravel())
    say(o.name,len(rows),rows[-1])
s['sleeve_fits']=sum(len(v['rows'])for v in dispatch.values())
D.texts.new('One Bark | four sleeves').from_string(json.dumps(dispatch,indent=2,ensure_ascii=False))
def node(nt,typ,name,x,y):
    n=nt.nodes.new(typ);n.label=n.name=name;n.location=(x,y);return n
def connect(nt,sock,q):
    if isinstance(sock,(int,float,tuple)):q.default_value=sock
    else:nt.links.new(sock,q)
def calc(nt,typ,a,b,title,x,y):
    m=node(nt,'ShaderNodeMath',title,x,y);m.operation=typ
    connect(nt,a,m.inputs[0])
    if b!=None:connect(nt,b,m.inputs[1])
    return m.outputs[0]
def span(nt,a,p,q,u,v,title,x,y):
    r=node(nt,'ShaderNodeMapRange',title,x,y);r.clamp=True;r.interpolation_type='SMOOTHSTEP'
    connect(nt,a,r.inputs[0])
    for i,t in enumerate((p,q,u,v)):r.inputs[i+1].default_value=t
    return r.outputs[0]
def mix(nt,f,a,b,title,x,y,kind='MIX'):
    q=node(nt,'ShaderNodeMixRGB',title,x,y);q.blend_type=kind
    for j,d in enumerate((f,a,b)):connect(nt,d,q.inputs[j])
    return q.outputs[0]
def ramp(nt,f,items,title,x,y):
    q=node(nt,'ShaderNodeValToRGB',title,x,y);r=q.color_ramp;r.interpolation='EASE'
    for j,(pos,c) in enumerate(items):
        a=r.elements[j] if j<2 else r.elements.new(pos);a.position=pos;a.color=(*c,1.)
    nt.links.new(f,q.inputs[0]);return q.outputs[0]
def noise(nt,coord,scale,depth,dist,title,x,y):
    a=node(nt,'ShaderNodeTexNoise',title,x,y)
    a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=depth
    a.inputs['Distortion'].default_value=dist;a.inputs['Roughness'].default_value=.64
    nt.links.new(coord,a.inputs[0]);return a.outputs[0]
def attribute(nt,name,x,y):
    v=node(nt,'ShaderNodeAttribute',name,x,y);v.attribute_name=name;return v
def axis(nt,V,q,x,y):
    a=node(nt,'ShaderNodeSeparateXYZ',q,x,y);nt.links.new(V,a.inputs[0]);return a.outputs
def stretch(nt,V,w,q,x,y):
    a=node(nt,'ShaderNodeVectorMath',q,x,y);a.operation='MULTIPLY';a.inputs[1].default_value=w
    nt.links.new(V,a.inputs[0]);return a.outputs[0]

# Each original shoot carries its own local opening date. The upper
# surface of a new twig is warmer; by the second growing season the red
# colour has mostly passed. More substantial wood greys over several years.
strong=[]
for uid,o in W.items():
    start=o['spring_frame'];tip=o['tip_frame']
    n=len(o.data.vertices)//16
    pos=read(o,'Annual cambium').reshape(-1,16,3)+np.asarray(o.location)
    d=pos-pos.mean(1,keepdims=True)
    exposed=(d[:,:,2]/np.maximum(norm(d),.0000001))*.5+.5
    # Encode time relative to a positive baseline. The zero field on
    # non-shoot material users is intentionally given no juvenile pigment.
    born=np.linspace(start,tip,n)[:,None]*np.ones((1,16))
    put(o,'bark_birth',born+100.)
    put(o,'bark_light',.19+.66*exposed+float(int(hashlib.sha256(uid.encode()).hexdigest()[:3],16)/4095.)*.15)
    if o['full_collar_m']>=.005 or uid in ids:
        strong.append(uid)
        tip_scale=.25+.75*smooth((norm(d)-.00065)/.0075)
        put(o,'grey_branch',tip_scale)
        put(o,'outer_grain',pos,3)
    assert len(o.data.vertices)==n*16
s['bark_organs']=len(W);s['bark_main_axes']=len(strong)
say('maturation',len(W),len(strong))
nt=W[s['tree_root_id']].data.materials[0].node_tree;N=nt.nodes
old=N['old_arm'].outputs['Fac'];destinations=[link.to_socket for link in list(old.links)]
birth=attribute(nt,'bark_birth',-4900,-10010).outputs['Fac']
sun=attribute(nt,'bark_light',-4900,-10260).outputs['Fac']
wood=attribute(nt,'grey_branch',-4900,-10510).outputs['Fac']
season=node(nt,'ShaderNodeValue','Calendar of the shoot',-4900,-9790).outputs[0]
for t in [1,2772]:
    season.default_value=t+100.;season.keyframe_insert('default_value',frame=t)
clock=nt.animation_data.action.fcurves.find(season.path_from_id('default_value'))
for p in clock.keyframe_points:p.interpolation='LINEAR'
clock.update()
age=calc(nt,'SUBTRACT',season,birth,'Time since extension',-4550,-9800)
live=calc(nt,'GREATER_THAN',birth,.5,'Original stem',-4550,-10180)
bronze=span(nt,age,47.,270.,.85,0.,'From red to olive',-4190,-9930)
cutin=span(nt,age,173.,676.,0.,.995,'Skin closes slowly',-4190,-10470)
amount=calc(nt,'MULTIPLY',wood,cutin,'From the sheltered node',-3820,-10430)
wrap=calc(nt,'MAXIMUM',old,amount,'Wood and skin',-3490,-10460)
for sk in destinations:nt.links.new(wrap,sk)
glow=calc(nt,'MULTIPLY',live,bronze,'First sun',-3850,-9800)
chestnut=mix(nt,sun,(.121,.171,.039,1.),(.246,.024,.015,1.),'Wine on the sunny side',-3760,-10040)
coord=N['outer_grain'].outputs['Vector']
run=stretch(nt,coord,(43.,46.,172.),'Slightly transverse',-3600,-10950)
dots=noise(nt,run,1.88,1.45,.185,'Small cork islands',-3310,-10930)
halo=span(nt,dots,.612,.678,0.,.62,'Pale margins',-2920,-10970)
dimple=span(nt,dots,.675,.71,0.,.58,'Darker pore',-2530,-10940)
rim=calc(nt,'MULTIPLY',wrap,halo,'Attached to the older skin',-2170,-10870)
lip=calc(nt,'MULTIPLY',wrap,dimple,'A deeper centre',-2160,-11130)
socket=N['Principled BSDF'].inputs['Base Color']
young=mix(nt,glow,socket.links[0].from_socket,chestnut,'The colour of opening twigs',-2620,-9870)
silver=mix(nt,rim,young,(.332,.293,.224,1.),'Cork at the edge',-1790,-10100)
mature=mix(nt,lip,silver,(.066,.048,.033,1.),'Pits in the grain',-1380,-10130)
nt.links.new(mature,socket)
bump=node(nt,'ShaderNodeBump','Low cross grain on the boughs',-1350,-10810)
bump.inputs['Distance'].default_value=.00061
nt.links.new(calc(nt,'MULTIPLY',wrap,.46,'Grain on hardened wood',-1670,-10780),bump.inputs['Strength'])
nt.links.new(calc(nt,'SUBTRACT',halo,dimple,'Raised edge',-2020,-11310),bump.inputs['Height'])
normsock=N['Principled BSDF'].inputs['Normal']
nt.links.new(normsock.links[0].from_socket,bump.inputs['Normal']);nt.links.new(bump.outputs[0],normsock)
# Three independent camera studies of the same lower bough, not changes
# to the inherited R/D/A/F lenses or profile framing.
C1=C.new('20 | At the fork · three studies');s.collection.children.link(C1)
def optic(label,target,eye,mm,fnum,focus):
    aim=V(target);p=V(eye)
    cam=D.cameras.new(label);cam.lens=mm;cam.clip_start=.0015;cam.clip_end=65.
    cam.dof.use_dof=True;cam.dof.focus_distance=(aim-p).length+focus;cam.dof.aperture_fstop=fnum;cam.dof.aperture_blades=9
    o=D.objects.new(label,cam);C1.objects.link(o);o.rotation_mode='QUATERNION'
    o.rotation_quaternion=(aim-p).to_track_quat('-Z','Y');o.location=p
optic('V · The first fork',(-.056,-.011,.288),(.089,-1.52,.613),83.,18.,-.077)
optic('W · The shaded union',(-.084,.042,.285),(-.38,1.33,.44),95.,17.,-.066)
optic('X · The old elbow',(.139,-.028,.578),(.658,-1.611,.813),70.,19.,-.087)
s.render.filepath='//frames/One-Bark-'
for t,l in [(720,'The sleeve starts'),(949,'Over the first bend'),(1579,'Across the old elbow'),(1801,'The three arms are clothed'),(2190,'The low collar'),(2596,'Late summer at the fork')]:
    s.timeline_markers.new(l,frame=t)
D.texts.new('One Bark | first look').from_string("""Camera R: compare frames 1260, 1801, 2190 and 2546. Keep the first fork in view.
V, W and X watch the lower wood at closer range. A remains fixed and F follows the crown.
The new Undercurrent keys on the Cambium and Silver branch meshes are corrective offsets
to fit the bough over the existing wood. Each key responds to the same ring growth.
The old shape keys remain editable. The material traces time from each shoot's own birth.
The age sequence is interpretive; these are sleeves around real geometry, not one welded solid.
""")
for fn in ['one_bark.py','bark_fit.py']:D.texts.new('Source · '+fn).from_string((here/fn).read_text())
s.frame_set(1);bpy.context.view_layer.update()
say('saving',len(s.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
say('saved',dest.stat().st_size)

