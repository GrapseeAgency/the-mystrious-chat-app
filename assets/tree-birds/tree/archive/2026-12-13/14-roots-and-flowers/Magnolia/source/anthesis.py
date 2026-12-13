"""Magnolia × soulangeana / Anthesis. A different flowering hour at each terminal.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='72f2610fcd22ac4b02f0369742e9d9a357e56aff7ba8809e74693c8ff2c5e36c'
REF='8b856e2c1b5c39c35fd34c474627875f8a8c3686'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Understory')
t0=time.time()
def log(*a): print('FLOWER',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(271002)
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
# The first internodes
# Annual key cages remain verbatim. Early extension is native downstream
# geometry: the lower wood stays in place, the stem tip puts on length,
# and the two daughter shoots have different flush dates.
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
    c.name=c.data.name=title;template.users_collection[0].objects.link(c)
    for k in list(c.keys()):del c[k]
    c.data.type='PERSP';c.data.sensor_width=36.;c.data.sensor_fit='HORIZONTAL'
    c.data.lens=lens;c.data.clip_start=.001;c.data.clip_end=200.
    c.data.dof.use_dof=True;c.data.dof.focus_distance=width*lens/36.
    c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
    u=V(direction).normalized();c.location=V(aim)+u*c.data.dof.focus_distance
    c.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();c['Fixed field width (m)']=width
    return c



# The full cups stay editable in scene 03. In the orchard and profile a heel,
# a chamber and nine singly pivoted tepals come from each existing specimen.
def plus(t,a,b,n,x,y):return mathn(t,'ADD',a,b,n,x,y)
def sub(t,a,b,n,x,y):return mathn(t,'SUBTRACT',a,b,n,x,y)
def prod(t,a,b,n,x,y):return mathn(t,'MULTIPLY',a,b,n,x,y)
def store(t,geo,key,sig,x,y,vector=False):
    n=node(t,'GeometryNodeStoreNamedAttribute',key,x,y)
    n.domain='POINT';n.data_type='FLOAT_VECTOR'if vector else 'FLOAT'
    bind(t,n,'Geometry',geo);bind(t,n,'Name',key);bind(t,n,'Value',sig)
    return n.outputs['Geometry']
def col(n):
    c=bpy.data.collections.new(n);bank.collection.children.link(c);return c
stamens=col('Around the eye • separate filaments')
parts=col('The nine tepals • single parts')
centres=col('Receptacles • anthers and carpels')
tables=col('Phenology • controls')
def mapdata(a,name,fields):
    m=bpy.data.meshes.new(name);m.vertices.add(len(a));put(m.vertices,a);m.update()
    o=bpy.data.objects.new(name,m);tables.objects.link(o)
    for k,q in fields.items():add(o,k,q)
    return o
def copy_materials():
    result={}
    for src in list(bpy.data.materials):
        if not src.name.startswith('Tepal •'):continue
        m=src.copy();m.name=src.name.replace('Tepal','Wax')
        result[src.name]=m;outer='reverse' in src.name
        t=m.node_tree;bs=t.nodes['Principled BSDF']
        def at(k,x,y):
            n=node(t,'ShaderNodeAttribute',k,x,y);n.attribute_type='INSTANCER';n.attribute_name=k
            return n.outputs['Fac']
        age=at('Tissue age',-2340,-1672)
        dry=at('Fine decay',-2340,-1900)
        shade=at('Blush of this flower',-2340,-2143)
        scale=at('Speckle on each lip',-2340,-2434)
        uv=t.nodes['Texture Coordinate'].outputs['UV']
        vein=vec(t,'MULTIPLY',uv,(1.,5.7,1.),'Lengthwise capillaries',-2092,-2825)
        tissue=noise(t,vein,6.87,4.4,'Papery grain',-1847,-2745)
        freckle=noise(t,uv,29.2,4.8,'Drying clusters',-1835,-2995)
        q=noise(t,uv,3.2,5.,'Uneven blush',-1910,-3330)
        lip=t.nodes['Root to lip'].outputs['X']
        end=ramp(t,lip,.49,.985,0.,1.,'Over the rim',-1649,-2508)
        base=ramp(t,lip,.08,.925,.91,.067,'Basal flush',-1746,-2080)
        pink=prod(t,shade,base,'Rank and age',-1431,-2048)
        membrane=mix(t,.49,t.nodes['Separate flowers'].outputs[0],(1.0,.9,.86,1.)if outer else (1.,.995,.93,1.),'Light inside the cup',-1523,-1580)
        shell=mix(t,pink,membrane,(.683,.039,.173,1.)if outer else (.921,.451,.561,1.),'Rose through ivory',-1284,-1661)
        veinMix=mix(t,tissue,(.85,.73,.73,1.),(1.09,1.07,1.065,1.),'Vein tint',-1304,-2770)
        wax=mix(t,.73,shell,veinMix,'Dense veins',-1021,-1744,'MULTIPLY')
        margin=plus(t,prod(t,q,.33,'Stain shape',-1316,-3300),prod(t,freckle,.32,'Stain edges',-1330,-3051),'Dry lip',-1020,-3117)
        heat=plus(t,margin,prod(t,end,.334,'Tissue at tip',-994,-2455),'Near the edge',-703,-2548)
        variation=prod(t,scale,.15,'Separate bruises',-1490,-2270)
        pressure=plus(t,prod(t,age,.235,'Senescence',-1502,-1900),variation,'Gradual marking',-1040,-2133)
        mark=ramp(t,plus(t,heat,pressure,'Dry spots',-418,-2531),.837,1.03,.0,.85,'Bruising near the tip',-172,-2502)
        oak=mix(t,prod(t,mark,age,'Tissue becomes fragile',10,-2267),wax,(.421,.178,.058,1.),'Senescent stain',264,-1882)
        patch=mix(t,q,(.124,.045,.018,1.),(.53,.284,.119,1.),'Dry after contact',34,-2869)
        final=mix(t,dry,oak,patch,'From silk to paper',583,-2062)
        tint(m,final,True)
        bind(t,bs,'Roughness',plus(t,.428,prod(t,dry,.264,'Not waxy at rest',579,-2439),'Surface moisture',782,-2315))
        bind(t,bs,'Emission Strength',sub(t,.126,prod(t,dry,.108,'Dim at the base',550,-2772),'Veiled sun',801,-2702))
        if t.nodes.get('Backlit tissue'):
            bind(t,t.nodes['Backlit tissue'],0,sub(t,.37,prod(t,dry,.199,'Dry opacity',562,-3083),'A translucent margin',846,-3020))
        relief(bs,tissue,.191,.00014,'Long fibres')
    return result
mats=copy_materials()
# Slice by vertex index, retaining the old bevels, seams, UV set and material
# index on every inherited polygon. Cross-cut faces would fail this check.
def organ(old,name,group,first,coords):
    M=old.data;last=first+len(coords)
    faces=[];indices=[];loops=[]
    for f in M.polygons:
        if not first<=f.vertices[0]<last:continue
        a=[k-first for k in f.vertices];assert min(a)>=0 and max(a)<len(coords)
        faces.append(a);indices.append(f.material_index);loops.extend(f.loop_indices)
    m=bpy.data.meshes.new(name);m.from_pydata(coords.tolist(),[],faces);m.update()
    for mat0 in M.materials:m.materials.append(mats.get(mat0.name,mat0))
    for f,i in zip(m.polygons,indices):f.material_index=i;f.use_smooth=True
    for layer in M.uv_layers:
        l=m.uv_layers.new(name=layer.name);z=np.empty(len(layer.data)*2,dtype='f')
        layer.data.foreach_get('uv',z);l.data.foreach_set('uv',z.reshape(-1,2)[loops].ravel())
    o=bpy.data.objects.new(name,m);group.objects.link(o)
    o['Cup source']=old.name;o['First vertex']=first
    mod=o.modifiers.new('Soften wax','SUBSURF');mod.levels=1;mod.render_levels=1
    return o
def sculpt():
    refs=sorted([o for o in bank.objects if o.name.startswith('Cup ')],key=lambda x:x.name)
    assert len(refs)==16
    socket=[];pitch=[];spin=[];radius=[];foot=[];phase=[];residual=[]
    for i,orig in enumerate(refs):
        assert int(orig.name.split()[1])==i and len(orig.data.vertices)==1620
        keys=orig.data.shape_keys.key_blocks;u=ar(keys[0].data)
        # Choose a characteristic open profile from the original sculpt.
        # Opening and release are henceforth local rather than scene-wide.
        q=u.copy()
        for k,w in [('Outer flare',.93),('Inner whorl',.77),('Spent • outer lips',.184)]:
            q+=(ar(keys[k].data)-u)*w
        core=organ(orig,f'Cup {i:02} • exposed heart',centres,1134,q[1134:1176])
        pivot=q[1152:1160].mean(0)+np.array([0.,0.,.0046])
        ring=organ(orig,f'Stamen {i:02} • ring of 37',stamens,1176,q[1176:]-pivot)
        ring['Local seat']=pivot.tolist()
        if i==0:log('YOUNG RECEPTACLE',q[1152:1176].reshape(3,8,3).mean(1),q[1152:1176].reshape(3,8,3).ptp(1) if hasattr(q,'ptp')else np.ptp(q[1152:1176].reshape(3,8,3),axis=1))
        for j in range(9):
            idx=j*126;a=q[idx:idx+126].reshape(2,9,7,3)
            heel=a[:,0,3].mean(0);apex=a[:,-1,3].mean(0)
            e=apex-heel;length=norm(e);e/=length
            side=normalized(np.array([-e[1],e[0],0.]))
            up=np.cross(e,side);basis=np.column_stack([e,side,up])
            local=(a-heel)@basis
            residual.append(abs((local@basis.T+heel-a)).max())
            # The two faces and their free rim flex as one sheet.
            t=np.linspace(0.,1.,9)[None,:,None]
            v=np.linspace(-1.,1.,7)[None,None,:]
            c=i*3.119+j*.885
            local[:,:,:,2]+=.0019*np.sin(c+v*5.4)*t**4+.0015*np.cos(4.8*t+c)*v**2*t
            local[:,:,:,1]+=.0012*np.sin(c+t*3.08)*t*t
            local[:,:,:,0]-=.0018*t**5*v**2
            part=organ(orig,f'Tepal {i:02}.{j:02} • attached to ground',parts,idx,local.reshape(-1,3))
            part['Heel index']=j;part['Parent form']=i
            socket.append(heel);pitch.append(math.atan2(norm(e[:2]),e[2]));spin.append(math.atan2(e[1],e[0]))
            radius.append(length);foot.append(max(.0,-float(local[:,:,:,2].min())))
            phase.append([i,j,j//3])
        assert len(q)==len(ring.data.vertices)+sum(len(v.data.vertices)for v in list(parts.objects)[-9:])+len(core.data.vertices)
    assert len(socket)==144
    obj=mapdata(np.array(socket),'Heel index • from 16 source flowers',
        {'Hinge':socket,'Natural angle':pitch,'Wheel':spin,'Lift above grass':foot,'Length':radius,'Identity':phase,'Stamen seat':np.array([o['Local seat'] for o in sorted(stamens.objects,key=lambda x:x.name)]).repeat(9,axis=0)})
    arr=np.array(pitch).reshape(-1,9)
    log('Articulation',len(socket),'angle',arr.mean(0),'height',np.array(socket).mean(0),'tip',np.mean(radius))
    return obj,dict(forms=16,parts=len(socket),socket_frame_error_mm=float(max(residual)*1000),
       open_pitch_deg=np.degrees(arr).round(3).tolist(),length_mm=(np.array(radius)*1000).round(3).tolist(),heel_xyz=np.array(socket).round(7).tolist())
book,shape=sculpt()

# A resting tepal no longer follows the tip that carried it. Read once per
# station from a native lookup of the SAME dormant wood used in spring.
focus=s.objects['Flower • before leaves'].modifiers[0].node_group
def atlas():
    rows=[];bookrows=[];cloud=[];b=0
    for sc in (s,p):
        tree=sc==s;front='Field / ' if tree else 'Profile / ';stem='' if tree else 'P / '
        fruit=sc.objects[front+'Fruit set'];ids=attr(fruit,'terminal index').astype(int)
        for k,key in enumerate([stem+'Flower • before leaves',front+'Side flowers',front+'Early cups']):
            o=sc.objects[key];assert o.modifiers[0].node_group==focus
            z=len(o.data.vertices);cages=o.data.shape_keys.key_blocks
            assert len(cages)==24
            pts=np.stack([ar(q.data) for q in cages]);cloud.append(pts.transpose(1,0,2).reshape(-1,3))
            az=pts[-1];n=len(az)
            pressure=np.sin(az[:,0]*1.1-az[:,2]*.49)*.55+np.cos(az[:,1]*.92+az[:,2]*.187)*.44
            drift=g.uniform(-.28,.28,n)
            lot=np.clip(.463+.232*pressure+g.normal(.0,.093,n),.172,.893)
            add(o,'Blush of this flower',lot)
            add(o,'Dry spring',g.uniform(-.26,.26,n)+.75*pressure)
            add(o,'Orchard',np.full(n,1. if tree else 0.))
            add(o,'Flower number',np.arange(n,dtype=float));add(o,'Ledger row',np.arange(n)*24+b)
            add(o,'Gust timing',drift)
            bare=np.full(n,16777215.)
            take=np.zeros(n)
            if k==0:bare[ids]=attr(fruit,'rest seasons');take[ids]=1.
            add(o,'Unfertile',bare);add(o,'Possible fruit',take)
            add(o,'Sequence',g.uniform(.21,79.82,n))
            rows.append(dict(name=key,sites=n,source_first_row=b,median_size=round(float(np.median(attr(o,'size'))),4)))
            b+=n*24
        for name in (stem+'Falling tepals • spring',front+'Outermost tepals',front+'First fallen tepals'):
            older=sc.objects.get(name)
            if older:
                older.hide_render=True;older.hide_viewport=True
                older['Archive']='Earlier scattering study; folded away after connecting the original nine pieces directly.'
                bookrows.append(dict(name=name,replaced_trajectories=len(older.data.vertices)))
    coords=np.concatenate(cloud,axis=0)
    obj=mapdata(coords,'Last winter • individual flower sites',{'Winter site':coords})
    return obj,dict(links=rows,old=bookrows,cages=len(coords))
ledger,species=atlas()
log('Registers',species)
# All six original carriers share the existing clock and hierarchy.
# Use small field helpers to keep every part of the graph editable.
def create():
    t=focus;ns=t.nodes
    out=ns['Group Output'];out.location=(9064,602)
    centre=ns['Rooted to the branch'];centre.location=(3557,3065)
    incoming=ns['Bend with branch'].outputs[0];axis=ns['Attached rotation'].outputs[0]
    day=ns['Season • day of year'].outputs[0]
    start=ns['Math'].outputs[0];end=ns['Math.001'].outputs[0];form=ns['form'].outputs['Attribute']
    age=node(t,'ShaderNodeValue','Dormant support • age',-3802,5126).outputs[0]
    keyed(age,[(1,25.),(1144,25.)]+[(calendar(y,1),float(max(2,y-1)))for y in range(2,26)])
    f=t.animation_data.action.fcurves.find(age.path_from_id('default_value'))
    for key in f.keyframe_points:key.interpolation='CONSTANT'
    bind(t,ns['After establishment'],0,age);bind(t,ns['Before retirement'],1,age)
    # Full-sized for the last days of a flower. The petals leave the cup
    # rather than scaling the cup to nothing as a substitute for release.
    weight=ns['On flowering wood'].outputs[0];live=ns['In flower'].outputs[0]
    base=prod(t,prod(t,ns['Spring opening'].outputs[0],weight,'Wood capacity',-330,3541),ns['size'].outputs['Attribute'],'Unspent flower',-89,3524)
    tip=prod(t,base,live,'Eligible base',124,3524)
    mask=ns['Bud record • year'].outputs[0]
    word=att(t,'Unfertile',-661,4480)
    bit=mathn(t,'FLOOR',prod(t,mask,word,'Crop history',-359,4471),0.,'Old crops',-122,4473)
    failed=mathn(t,'MODULO',bit,2.,'No fruit',153,4577)
    setfruit=prod(t,sub(t,1.,failed,'A retained centre',371,4543),att(t,'Possible fruit',233,4291),'Keep for the seed',639,4407)
    # A selected ovary persists until the prior aggregate has begun to swell.
    # The other hearts fade once their last inner segments are gone.
    faded=ramp(t,end,1.7,9.1,1.,0.,'Spent flower centre',833,4136)
    forming=ramp(t,day,107.,137.,1.,0.,'Transition to aggregate',913,4494)
    keep=mathn(t,'MAXIMUM',faded,prod(t,forming,setfruit,'Fruit follows the flower',1292,4336),'Residue',1575,4266)
    dim=prod(t,tip,keep,'Receptacle size',1806,3960)
    bind(t,centre,'Scale',dim);bind(t,centre,'Selection',mathn(t,'GREATER_THAN',dim,.0005,'Living heart',2059,3967))
    origin=node(t,'GeometryNodeCollectionInfo','Source hearts',2249,3745,('Collection',centres),('Separate Children',True),('Reset Children',True))
    bind(t,centre,'Instance',origin.outputs['Instances'])
    # Do not recalculate eligibility as branches extend after flowering.
    ok=mathn(t,'GREATER_THAN',tip,.0005,'On last summer’s wood',485,2669)
    alive=prod(t,ok,mathn(t,'LESS_THAN',end,22.,'Before the tissue has gone',525,2402),'Spring only',785,2565)
    cut=node(t,'GeometryNodeSeparateGeometry','Old or new wood',1067,2635,('Geometry',incoming),('Selection',alive));cut.domain='POINT'
    cp=node(t,'GeometryNodeDuplicateElements','The nine parts',1389,2643);cp.domain='POINT'
    bind(t,cp,'Geometry',cut.outputs['Selection']);bind(t,cp,'Amount',9)
    geo=store(t,cp.outputs['Geometry'],'Whorl number',cp.outputs['Duplicate Index'],1673,2592)
    j=att(t,'Whorl number',-2617,-2776)
    idx=plus(t,prod(t,form,9.,'Flower form',-2644,-2486),j,'Tepal index',-2382,-2612)
    whorl=mathn(t,'FLOOR',prod(t,j,.33333334,'Three at a time',-2538,-3125),0.,'Three ranks',-2304,-3002)
    ageid=sub(t,age,2.,'Cage years since planting',-2464,-3486)
    station=plus(t,ageid,att(t,'Ledger row',-2477,-3795),'The same spot on the standing wood',-2183,-3551)
    def table(obj,x,y,label):
        n=node(t,'GeometryNodeObjectInfo',label,x,y,('Object',obj),('As Instance',False));n.transform_space='ORIGINAL'
        return n.outputs['Geometry']
    data=table(book,-2401,-1931,'Heel atlas')
    history=table(ledger,-2475,-4072,'From last summer')
    def lookup(geo,index,tag,x,y,vecs=False):
        n=node(t,'GeometryNodeSampleIndex','Read '+tag,x,y)
        n.data_type='FLOAT_VECTOR' if vecs else 'FLOAT';n.domain='POINT'
        bind(t,n,'Geometry',geo);bind(t,n,'Index',index);bind(t,n,'Value',att(t,tag,x-183,y-127,vecs))
        return n.outputs['Value']
    native=lookup(data,idx,'Natural angle',-1869,-1362)
    mount=lookup(data,idx,'Hinge',-1869,-1767,True)
    wheel=lookup(data,idx,'Wheel',-1869,-2233)
    floor=lookup(data,idx,'Lift above grass',-1869,-2650)
    winter=lookup(history,station,'Winter site',-1772,-3830,True)
    # Different aspect, duration and wear for every separate member. A rank
    # is a timing bias, not a promise that three adjacent parts move alike.
    seq=att(t,'Sequence',-2470,-4900);fund=plus(t,seq,prod(t,j,2.396,'Turn between petals',-2459,-5168),'Family phase',-2142,-4897)
    dry=att(t,'Dry spring',-2021,-5341)
    def mult(a,m,n,x,y):return prod(t,a,m,n,x,y)
    def addf(a,b,n,x,y):return plus(t,a,b,n,x,y)
    def mm(a,b,n,x,y):return sub(t,a,b,n,x,y)
    def rnd(m,n,y):
        z=mathn(t,'SINE',mult(fund,m,'Rhythm '+n,-1783,y),0.,n,-1553,y)
        return addf(.5,mult(z,.5,'Swing '+n,-1343,y),'Stagger '+n,-1117,y)
    blush=rnd(1.17,'Tissue',-4663);free=rnd(2.766,'Fall',-5000)
    pitch=rnd(3.883,'Reflex',-5313);settle=rnd(1.85,'Litter',-5647)
    cross=rnd(2.453,'Crosswind',-6111)
    # First daylight opens each outer rank. Width comes after length.
    offset=addf(mult(whorl,1.55,'Rank delay',-1219,-208),mult(blush,2.87,'Spread opening',-1260,-518),'First movement',-950,-339)
    time=mm(start,offset,'Time open',-720,-438)
    cup=ramp(t,time,1.13,10.88,0.,1.,'Petal lifts',-492,-353)
    unfurl=ramp(t,time,-1.32,10.28,.319,1.,'Edges let go',-489,-654)
    # Earlier outer release, occasional inner outlier, gradual loss of turgor.
    off=addf(mult(whorl,1.74,'Outer rank loses first',-771,-1365),mult(free,3.24,'Individual interval',-645,-1760),'Sequence of release',-417,-1489)
    shift=addf(off,addf(-5.18,mult(dry,.62,'Shelter',-735,-2175),'Flower-specific shift',-430,-2077),'Late rank',-174,-1744)
    span=mathn(t,'MINIMUM',mm(end,shift,'Late tissue',7,-1355),mm(start,17.1,'Time to finish growing',-65,-1078),'Days since release',172,-1545)
    loss=ramp(t,span,-7.8,-.14,0.,1.,'Beginning to fade',408,-1653)
    relaxed=ramp(t,span,-4.33,.37,.0,.375,'Droop before release',410,-2042)
    natural=mathn(t,'MINIMUM',mathn(t,'MAXIMUM',native,.543,'Avoid folding inward',-1262,-972),1.62,'Natural flare limit',-1013,-969)
    tilt=addf(mult(mm(natural,.119,'Room to open',-670,-1008),cup,'Hinge lift',-404,-953),.119,'Resting angle',-125,-1041)
    wear=mult(addf(mult(pitch,.76,'Different lips',457,-2545),.63,'Tissue weight',701,-2180),relaxed,'Visible droop',943,-2018)
    a=addf(tilt,wear,'Actual hinge',1227,-1464)
    def combine(xv,yv,zv,name,x,y):return node(t,'ShaderNodeCombineXYZ',name,x,y,(0,xv),(1,yv),(2,zv)).outputs[0]
    local=combine(0.,mm(a,pi/2,'Inclination',1476,-1533),wheel,'Local coordinate frame',1695,-1353)
    def asrot(v,n,x,y):return node(t,'FunctionNodeEulerToRotation',n,x,y,(0,v)).outputs[0]
    def rotmul(r,q,n,x,y):
        t1=node(t,'FunctionNodeRotateRotation',n,x,y,(0,r),(1,q));t1.rotation_space='LOCAL'
        return t1.outputs[0]
    parent=asrot(axis,'Current flower pose',1716,-634)
    axisr=rotmul(parent,asrot(local,'Hinge frame',1928,-1356),'Moving with the stem',2152,-839)
    socket=node(t,'FunctionNodeRotateVector','Heel anchored to cup',1930,-406,(0,vec(t,'SCALE',mount,tip,'From the flower centre',1670,-251)),(1,parent)).outputs[0]
    # A stopped leaf is in specimen coordinates, not the wind field. Read
    # the old wood only for its landing site and let moving heels stay local.
    h=node(t,'ShaderNodeSeparateXYZ','Prior height',-1412,-3712,(0,winter)).outputs[2]
    mature=att(t,'Orchard',-1395,-4147)
    timeScale=addf(.28,mult(mature,.72,'Longer at garden scale',-1182,-4213),'Profile dispersal',-950,-3949)
    reach=ramp(t,h,.55,8.,.36,1.04,'Height increases flight time',-935,-3701)
    duration=mult(mult(reach,timeScale,'Available descent',-707,-3755),addf(.42,mult(settle,.493,'Light or heavy',-825,-3319),'Catch the breeze',-601,-3375),'Time in transit',-330,-3685)
    flight=ramp(t,span,0.,duration,0.,1.,'Free of the spur',-72,-3337)
    airborne=mathn(t,'SINE',mult(flight,pi,'Turn over',189,-3731),0.,'Tumble and still',408,-3690)
    elapsed=mm(span,duration,'Days at rest',172,-3129)
    wet=mult(addf(.12,mult(mature,.88,'Faster clearing in profile',531,-3219),'Retention',760,-3153),
        addf(3.2,mult(settle,5.7,'Different shelter',443,-2870),'Pause on the grass',707,-2741),'Weight after landing',1013,-2975)
    endTime=addf(wet,addf(.48,mult(mature,5.84,'Dispersal',769,-3519),'End of hold',1046,-3432),'Gone',1256,-3063)
    remain=ramp(t,elapsed,wet,endTime,1.,0.,'Let the floor clear',1500,-3132)
    tissue=ramp(t,elapsed,-.5,5.1,0.,1.,'Discolour after landing',1477,-2612)
    # Land under the same source limb. A turbulent roll disappears at both
    # ends. Spatial and rotational drift share a phase during the fall.
    ux=addf(.21,mult(mm(free,.5,'Left or right',-721,-4573),1.94,'Gust spread',-464,-4462),'Prevailing wind',-182,-4385)
    uy=addf(att(t,'Gust timing',-716,-5102),mult(mm(cross,.5,'Side',-716,-5350),1.31,'Cross pull',-473,-5349),'Sideways path',-171,-4897)
    vel=combine(ux,uy,0.,'Move out from the crown',109,-4523)
    tar=vec(t,'ADD',winter,vec(t,'SCALE',vel,mult(reach,timeScale,'On the leeward side',268,-4775),'Drift',473,-4676),'Landing XY',804,-4427)
    zoff=addf(mult(floor,tip,'Width of tepal',512,-4064),addf(.006,mult(blush,.023,'Grass depth',723,-4005),'Ground clearance',1005,-3914),'Sole height',1247,-3926)
    xy=node(t,'ShaderNodeSeparateXYZ','Out of the shade',1018,-4496,(0,tar))
    land=combine(xy.outputs[0],xy.outputs[1],zoff,'Point on the floor',1404,-4461)
    tempo=addf(mult(flight,13.35,'Rock back and forth',753,-5382),fund,'Flutter phase',1089,-5344)
    roll=mathn(t,'SINE',tempo,0.,'Broadside',1277,-5224)
    skew=mathn(t,'COSINE',mult(tempo,.817,'Narrower period',1171,-5718),0.,'Narrow side',1369,-5751)
    slip=combine(mult(roll,.071,'Drift left',1535,-5108),mult(skew,.042,'Drift right',1591,-5435),.022,'Cross the breeze',1879,-5061)
    pos=ns['Canopy position'].outputs[0]
    root=vec(t,'ADD',pos,socket,'Attached heel',2072,-84)
    def blend(f,u,v,typ,label,x,y):
        n=t.nodes.new('ShaderNodeMix');n.data_type=typ;n.name=n.label=label;n.location=(x,y)
        for name,sig in [('Factor',f),('A',u),('B',v)]:
            k=next(j for j,i in enumerate(n.inputs)if i.name==name and i.enabled)
            bind(t,n,k,sig)
        return next(i for i in n.outputs if i.enabled)
    raw=blend(flight,root,land,'VECTOR','Continuous flight',2358,-2727)
    position=vec(t,'ADD',raw,vec(t,'SCALE',slip,airborne,'Lose energy',2193,-4561),'Plant to floor',2600,-3097)
    heading=asrot(combine(0.,0.,mult(cross,2*pi,'Rest direction',1697,-3908),'Lie flat',1904,-3800),'Still orientation',2154,-3693)
    turn=blend(flight,axisr,heading,'ROTATION','Swing toward the ground',2617,-1288)
    rolling=combine(mult(roll,1.61,'Roll across the width',1727,-5956),mult(skew,.731,'Bob in a gust',1912,-6241),mult(roll,.266,'Rotation in wind',2019,-5802),'Flight wobble',2253,-5609)
    qrot=asrot(vec(t,'SCALE',rolling,airborne,'Swing damper',2588,-5060),'Flight orientation',2772,-4621)
    turned=rotmul(turn,qrot,'Falling member',2940,-1531)
    asvec=node(t,'FunctionNodeRotationToEuler','Tepal pose',3201,-1609,(0,turned)).outputs[0]
    wide=combine(1.,unfurl,1.,'Width opens',1682,451)
    amount=mult(tip,remain,'Settled scale',2016,624)
    display=vec(t,'SCALE',wide,amount,'Size on this day',2480,810)
    # Save point fields BEFORE changing position. Sampling a travelling
    # rotation after moving its point would feed back into the wind phase.
    series=[('Tepal type',idx),('Folding into a cup',cup),('Days loose',span),('Lost contact',flight),
            ('Clearance',zoff),('Age after flight',elapsed),('Tissue age',loss),('Fine decay',tissue),
            ('Speckle on each lip',blush),('Tepal base size',amount),('Hinge at insertion',root),
            ('Actual pose',asvec),('Pose scale',display),('Destination',land),('From mount to ground',position)]
    for i,(key,sig) in enumerate(series):
        geo=store(t,geo,key,sig,2019+i*295,2314-i*40,i>=10)
    trim=node(t,'GeometryNodeSeparateGeometry','Visible tissue',6511,1724,('Geometry',geo),('Selection',mathn(t,'GREATER_THAN',att(t,'Tepal base size',5906,1314),.0005,'Not invisible',6277,1235)))
    trim.domain='POINT'
    moved=node(t,'GeometryNodeSetPosition','Trajectory',6844,1756,('Geometry',trim.outputs[0]),('Position',att(t,'From mount to ground',6500,887,True)))
    coll=node(t,'GeometryNodeCollectionInfo','Nine × sixteen',7088,970,('Collection',parts),('Separate Children',True),('Reset Children',True))
    leaf=node(t,'GeometryNodeInstanceOnPoints','One instance from cup to ground',7809,1620,('Points',moved.outputs[0]),('Pick Instance',True),('Instance',coll.outputs[0]),('Instance Index',att(t,'Tepal type',7241,566)),('Rotation',att(t,'Actual pose',7262,251,True)),('Scale',att(t,'Pose scale',7253,-48,True)))
    # The ring of stamens leaves the cup before a fertilised centre
    # becomes a fruit. Preserve the 37 donor filaments on their own seat.
    seat=lookup(data,prod(t,form,9.,'Heart number',2122,5582),'Stamen seat',2469,5653,True)
    foot=node(t,'FunctionNodeRotateVector','Stamen seat',2824,5495,(0,vec(t,'SCALE',seat,dim,'Insertion',2591,6113)),(1,parent)).outputs[0]
    flour=mult(dim,ramp(t,end,-1.,4.,1.,0.,'Release the stamen ring',2365,4702),'Fading filaments',2657,4828)
    baseRing=store(t,incoming,'Stamen pose',axis,3141,5296,True)
    loaded=node(t,'GeometryNodeSetPosition','Seat in the heart',3477,5477,('Geometry',baseRing),('Offset',foot))
    ringLib=node(t,'GeometryNodeCollectionInfo','Flower filaments',3740,5072,('Collection',stamens),('Separate Children',True),('Reset Children',True))
    liveRing=node(t,'GeometryNodeInstanceOnPoints','Slender filaments',4301,5542,('Points',loaded.outputs[0]),('Pick Instance',True),('Instance',ringLib.outputs[0]),('Instance Index',form),('Rotation',att(t,'Stamen pose',3956,4458,True)),('Scale',flour),('Selection',mathn(t,'GREATER_THAN',flour,.0005,'Active ring',3830,5705)))
    join=node(t,'GeometryNodeJoinGeometry','Flower parts',8602,2244,('Geometry',centre.outputs[0]))
    bind(t,join,'Geometry',liveRing.outputs[0]);bind(t,join,'Geometry',leaf.outputs[0]);bind(t,out,0,join.outputs[0])
    log('Field size',len(t.nodes))
create()

# Dedicated camera studies. The terminal is an existing fertile site,
# number 558 in the mature survey. Preserve every other lens and crop.
def rig():
    b=s.objects['First light • 558 / flower']
    # Parent of the flower centres lives in specimen coordinates. Follow
    # the known survey sway and preserve the open air around this cup.
    for name,diam,bearing,delta,fstop in [
        ('April • nine to none',.355,(.58,-.94,.34),(-.009,.010,-.037),14.),
        ('Honey • anther ring',.146,(.27,-.63,1.84),(-.018,.013,-.049),21.),
        ('Pearl • young fruit',.16,(.57,-.98,.22),(-.016,.017,-.052),18.),
        ('Spray • opening branch',1.05,(.57,-1.01,.19),(-.011,.024,-.023),12.)]:
        cam=fixed(name,(0,0,0),bearing,diam,fstop,91.)
        old_d=.476*b.data.lens/36.;new_d=cam.data.dof.focus_distance
        earlier=V((.58,-.94,.34)).normalized()
        for k in range(414,783,3):
            pos=V(tuple(fc.evaluate(float(k))for fc in sorted((f for f in b.animation_data.action.fcurves if f.data_path=='location'),key=lambda f:f.array_index)))
            cam.location=pos-old_d*earlier+V(delta)+new_d*V(bearing).normalized()
            cam.keyframe_insert('location',frame=k)
        cam['station']=558;cam['Study']='Mature survey 415–779, same moving tip'
rig()
detail={'input_SHA256':CHECK,'input_commit':REF,'model':shape,'terminals':species}
(OUT/'anthesis.json').write_text(json.dumps(detail,indent=2,ensure_ascii=False)+'\n')
for sc in [s,p]:
    sc['Edition']='Anthesis • 01';sc['Previous native SHA256']=CHECK;sc['Git source']=REF
    sc['Flower cycle']='One insertion and a single instance from opening to rest. Reproductive history comes from the same bud.'
    for label,d in [('Pink through the casing',57),('Opening flowers',68),('Full cups',76),('Falling tepals',92),('First leaves',112)]:
        sc.timeline_markers.new(label,frame=calendar(25,d))
    sc.frame_set(485)
bpy.context.window.scene=s
bpy.data.texts.new('Flowering registers').write(json.dumps(species,indent=2,ensure_ascii=False)+'\n')
book0=bpy.data.texts['00  READ ME'];previous=book0.as_string();book0.clear()
book0.write("""MAGNOLIA × SOULANGEANA  /  ANTHESIS
01    April follows one terminal (558) in the mature survey.
      Frames 463–495: a casing gives way to nine individually hinged
      tepals. Each one falls away on its own, leaving an exposed heart.
      Honey looks into the open flower. Pearl follows its new fruit.
      Years keeps the full tree in view at 9602, 9617, 9631 and 9645.
03    The original whole cups remain here. The new collections split
      each cup at its existing insertion points. The old sparse fall
      layers remain in the source file with their visibility disabled.
04    Mirror is the original trained-profile camera.

Ground retention and contact heights are a visual study. The descent
is compressed into plant time. Use subframes to review an individual fall.
_______________________________________________________________________
"""+previous)
# A source verification, not a substitute for the reopened-file checks.
coverage=[]
for inst in bpy.context.evaluated_depsgraph_get().object_instances:
    if inst.is_instance and inst.object.name.startswith('Tepal ') and inst.parent.name=='Flower • before leaves':
        coverage.append(tuple(inst.matrix_world.translation))
q=np.asarray(coverage);log('Bounds at 485',len(q),q.min(0),q.max(0))
assert len(q)>10000 and q[:,2].min()>-.001 and np.abs(np.corrcoef(q.T)[0,1])<.9
log('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Anthesis.blend'),compress=True)
log('Saved')

