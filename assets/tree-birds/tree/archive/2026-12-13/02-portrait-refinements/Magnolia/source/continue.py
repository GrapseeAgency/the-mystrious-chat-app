"""Continue Magnolia.blend in place in memory. Save a new, self-contained portrait edition.
Usage: blender -b --disable-autoexec Magnolia.blend --python-exit-code 1 --python portrait.py -- OUTPUT_DIR
"""
from pathlib import Path
import os,sys,json,hashlib,math,random,collections
import numpy as np
import bpy
from mathutils import Quaternion, Vector as V
from math import pi,tau,sin,cos
D=Path(sys.argv[sys.argv.index('--')+1]).resolve();D.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;old=Path(bpy.data.filepath)
before=hashlib.sha256(old.read_bytes()).hexdigest()
assert before=='26bf242552e8f153dc3dd2be57d1bf872351c1cf4e8871b26eda33d6d7fe90bd'
bpy.context.preferences.edit.use_global_undo=False;bpy.context.preferences.filepaths.save_version=0
s.name='01 • Magnolia | Long spring';s['Previous native SHA256']=before
def msg(*a):print('PORTRAIT',*a,flush=True)
meta=json.loads(bpy.data.texts['Station index • JSON'].as_string())
wood=sorted([o for o in s.objects if o.get('V67 ID')],key=lambda o:len(o.name))
assert len(wood)==1016
def arr(data,field='co'):
    a=np.empty(len(data)*3,dtype='f');data.foreach_get(field,a);return a.reshape(-1,3).astype(float)
def put(data,xyz,field='co'):
    assert np.isfinite(xyz).all()
    data.foreach_set(field,np.asarray(xyz,dtype='f').ravel())
def ease(x):
    x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def birth(k):return int(k.name.split()[-1])
def unit(v):return v/max(np.linalg.norm(v),1e-12)
def nearest(points,old,new):
    first=old[:-1];v=np.diff(old,axis=0)
    delta=points[:,None,:]-first[None,:,:]
    t=np.clip(np.einsum('ijk,jk->ij',delta,v)/np.maximum((v*v).sum(axis=1)[None,:],1.e-16),0,1)
    diff=delta-t[:,:,None]*v[None,:,:];i=np.argmin(np.einsum('ijk,ijk->ij',diff,diff),axis=1)
    return new[i]+t[np.arange(len(points)),i,None]*(new[i+1]-new[i])
def bend(xyz,order,y,sample):
    # The younger axes stay close to the previous study. The upper canopy reaches into
    # light while the basal limbs remain open. Segment lengths stay explicit.
    pts=[sample]
    for j,ds in enumerate(np.diff(xyz,axis=0)):
        length=np.linalg.norm(ds);h=np.linalg.norm(ds[:2])
        elev=math.atan2(ds[2],h);az=math.atan2(ds[1],ds[0])
        a=ease((y-2)/6);bias=(0,.447,.334,.198,.092)[order]*a
        weight=1.0-.7*ease((elev-.76)/.81)
        lift=min(max(.0,1.48-elev),bias*weight)
        z=elev+lift
        # Primary leaders extend a little farther than fine shoots.
        extra=1.+(0,.105,.049,.022,.0)[order]*a
        bent=np.array([cos(z)*cos(az),cos(z)*sin(az),sin(z)])
        pts.append(pts[-1]+bent*length*extra)
    return np.array(pts)
def leader(xyz,y):
    z=xyz[:,2].copy();out=xyz.copy()
    # New clear bole below the first fork; trunk centre follows a twin sweep. No
    # global scaling is applied to the tree or to any of the flower/leaf templates.
    for j,h in enumerate(z):
        a=ease((y-2)/4.4);b=ease((y-3)/7.5)
        neck=ease(max(0.,h-.034)/.365)
        extension=1.78*neck*a+1.11*max(0,(h-.39)/2.796)*b
        H=h+extension
        out[j,2]=H
        out[j,0]+=a*(.088*sin(H*1.67)+.039*sin(H*.89))*ease(h/.12)
        out[j,1]+=a*(.083*sin(H*1.02)+.043*sin(H*2.03))*ease(h/.11)
    return out
def move_rings(p,q,r,order,y):
    ref=np.gradient(p,axis=0);dst=np.gradient(q,axis=0);verts=[]
    for j,(u,v) in enumerate(zip(ref,dst)):
        rot=np.array(V(u).rotation_difference(V(v)).to_matrix()) if np.linalg.norm(u)>1e-8 and np.linalg.norm(v)>1.e-8 else np.eye(3)
        gain=1+(0.102,.085,.048,.042,.02)[order]*ease((y-3)/11)
        if order==0 and p[j,2]<.23:gain=1+(gain-1)*ease((p[j,2]-.063)/.19)
        verts.append(q[j]+(r[j]-p[j])@rot.T*gain)
    return np.array(verts)
def smoothing(shape,n=0):
    # Interpolate the original samples, with straight onset for new tissues.
    for j,k in enumerate(shape.key_blocks):
        k.interpolation='KEY_CATMULL_ROM' if j>=n else 'KEY_LINEAR'
    if shape.animation_data and shape.animation_data.action:
        for fc in shape.animation_data.action.fcurves:
            for p in fc.keyframe_points:
                p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
cage={y:{}for y in range(2,26)}
for ob in wood:
    k=ob.data.shape_keys;order=ob['branch order'];n=(28,16,11,8,6)[order]
    for key in k.key_blocks:
        y=birth(key);p=arr(key.data).reshape(-1,n,3);before_axis=p.mean(axis=1)
        if order==0:q=leader(before_axis,y)
        else:
            pair=cage[y].get(ob['support']);a=nearest(before_axis[:1],*pair)[0] if pair is not None else before_axis[0]
            if np.max(abs(before_axis[-1]-before_axis[0]))<1.e-7:q=np.broadcast_to(a,before_axis.shape).copy()
            else:q=bend(before_axis,order,y,a)
        cage[y][ob.name]=(before_axis,q)
        new=move_rings(before_axis,q,p,order,y)
        put(key.data,new)
    put(ob.data.vertices,new)
    smoothing(k,2 if order else 0)
    if order==2:
        mod=ob.modifiers.new('Feathered forks','SUBSURF');mod.levels=1;mod.render_levels=1
    ob.data.update()
msg('Inherited axes',len(wood),'max height',max(np.max(q[:,2]) for p,q in cage[25].values()))
leaf=s.objects['Leaf • living calendar'];flower=s.objects['Flower • before leaves'];bud=s.objects['Bud • winter casing']
def transfer(o,names):
    groups=collections.defaultdict(list)
    for i,name in enumerate(names):groups[name.split(':')[0]].append(i)
    keys=o.data.shape_keys;source=[(birth(k),k.data) for k in keys.key_blocks] if keys else [(25,o.data.vertices)]
    for y,dat in source:
        anchors=arr(dat);out=anchors.copy()
        for parent,idx in groups.items():
            while parent not in cage[y]:parent=s.objects[parent]['support']
            out[idx]=nearest(anchors[idx],*cage[y][parent])
        put(dat,out)
    if keys:smoothing(keys);put(o.data.vertices,out)
    o.data.update();return out
leaf25=transfer(leaf,meta['Leaf']);cup25=transfer(flower,meta['Flower and bud']);bud25=transfer(bud,meta['Flower and bud'])
assert np.max(np.abs(cup25-bud25))<.0001
# Minimize extreme drift near the phone edges. Detached tissue settles on the same floor.
rng=np.random.default_rng(92381);attrs=leaf.data.attributes
drift=arr(attrs['drift'].data,'vector');drift[:,:2]=drift[:,:2]*.22-leaf25[:,:2]*.31
drift[:,2]=-leaf25[:,2]+rng.uniform(.012,.031,len(leaf25));put(attrs['drift'].data,drift,'vector')
spin=arr(attrs['spin'].data,'vector');spin[:,0]*=.84;put(attrs['spin'].data,spin,'vector')
air=np.empty(len(leaf25),dtype='f');attrs['airborne'].data.foreach_get('value',air)
attrs['airborne'].data.foreach_set('value',(air*(rng.uniform(size=len(air))<.41)).astype('f'))
msg('Re-seated the annual rig',len(leaf25),len(cup25))
# Locations in source space: the main specimen origin has the source import's 180-degree correction.
direction=V((math.cos(math.radians(263)),math.sin(math.radians(263)),.088)).normalized()
u=V((-direction.y,direction.x,0)).normalized();v=u.cross(-direction).normalized()
def display(X):return X*np.array([-1.,-1.,1.])
def project(X):
    q=display(X);return q@np.asarray([u,v,direction]).T
def camfit():
    allgeom=np.concatenate([leaf25,cup25]+[q for p,q in cage[25].values()])
    proj=project(allgeom);lo=proj.min(0);hi=proj.max(0)
    lo[0]-=.239;hi[0]+=.239;lo[1]=-.19;hi[1]+=.235
    span=hi-lo;center=(lo+hi)*.5
    camera=s.camera;camera.name='Anuxeve • 390 × 844';profiles=[]
    for w,h,header,footer,pad in [(390,844,81,108,17),(360,640,62,84,16),(430,932,89,118,19)]:
        visible=h-header-footer
        scale=max(span[0]/(w-2*pad),span[1]/(visible-16))
        bottom=h-footer-7;top=bottom-span[1]/scale;unused=max(0,top-header-8)
        # Split any extra height between header and lower controls without shifting the root at runtime.
        bottom-=unused*.38
        look=u*center[0]+v*(lo[1]+(bottom-h/2)*scale)
        if w!=390:
            cam=camera.copy();cam.data=camera.data.copy();camera.users_collection[0].objects.link(cam)
            cam.name=f'Anuxeve • {w} × {h}'
        else:cam=camera
        cam.data.type='ORTHO';cam.data.sensor_fit='VERTICAL';cam.data.ortho_scale=h*scale
        cam.location=look+direction*61;cam.data.clip_end=640.;cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
        cam['profile width']=w;cam['profile height']=h;cam['assumed top reserve']=header;cam['assumed bottom reserve']=footer
        profiles.append(dict(width=w,height=h,header=header,footer=footer,minSidePad=pad,camera=cam.name,metresPerPixel=scale,projectionHeight=span[1]/scale,occupiedHeight=span[1]/scale/h,bottom=bottom,top=bottom-span[1]/scale))
    for o in s.objects:
        if o.type!='CAMERA':continue
        if o.name.startswith('Cup '):
            index=int(np.argmin(np.linalg.norm(display(arr_data)-np.array((-.407279,-3.7002125,4.352208)),axis=1)))
            pos=V(display(cup25[index]))+V((0,0,.10))
            o.location=pos+V((-.4069662,-.8727419,.2696299))*1.18
        if o.name.startswith('Fixed source framing'):
            o.name='Studio • complete specimen';o.data.ortho_scale=span[1]*1.13;o.location=u*center[0]+v*center[1]+direction*61;o.data.clip_end=640.;o.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    return dict(profiles=profiles,projectionEnvelopeMetres=[float(span[0]),float(span[1])],bearing=263,
                forkHeightM=min(q[0,2] for name,(p,q) in cage[25].items() if s.objects[name]['branch order']==1),
                initialForkHeightM=min(p[0,2] for name,(p,q) in cage[25].items() if s.objects[name]['branch order']==1),
                ageHeightM={y:max(q[:,2].max() for name,(p,q) in year.items()) for y,year in cage.items()})
arr_data=np.array([cage[25][name.split(':')[0]][0][-1] for name in meta['Flower and bud']])
profile=camfit();msg('Phone fit',profile)
s.render.resolution_x=780;s.render.resolution_y=1688;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//renders/Magnolia-portrait-'
s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.objects['Neutral review ground'].scale=(9,9,1)
for o in s.objects:
    if o.type=='LIGHT' and o.data.type=='AREA':
        o.location.z+=3.;o.data.energy*=1.55
        o.rotation_euler=(V((0,0,5))-o.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.dof.use_dof=False
# The inherited rig is amended, not replaced. A second complete bud-break and
# leaf expansion let the viewer follow the same scaffold across two springs.
def link(nt,x,port):
    if isinstance(x,bpy.types.NodeSocket):nt.links.new(x,port)
    else:port.default_value=x
def node(nt,kind,label,x,y):
    n=nt.nodes.new(kind);n.name=n.label=label;n.location=(x,y);return n
def mathnode(nt,kind,a,b,label,x,y):
    n=node(nt,'ShaderNodeMath',label,x,y);n.operation=kind;link(nt,a,n.inputs[0])
    if b is not None:link(nt,b,n.inputs[1])
    return n.outputs[0]
def vector(nt,kind,a,b,label,x,y):
    n=node(nt,'ShaderNodeVectorMath',label,x,y);n.operation=kind;link(nt,a,n.inputs[0]);link(nt,b,n.inputs[3 if kind=='SCALE' else 1]);return n.outputs[0]
def channel(nt,key,x,y,kind='FLOAT'):
    n=node(nt,'GeometryNodeInputNamedAttribute',key,x,y);n.data_type=kind;n.inputs['Name'].default_value=key;return n.outputs['Attribute']
def smooth(nt,val,a,b,x,y,label,reverse=False):
    n=node(nt,'ShaderNodeMapRange',label,x,y);n.data_type='FLOAT';n.interpolation_type='SMOOTHSTEP';n.clamp=True
    for i,c in enumerate((val,a,b,1. if reverse else 0.,0. if reverse else 1.)):link(nt,c,n.inputs[i])
    return n.outputs[0]
def putfield(ob,name,values,kind='FLOAT'):
    attr=ob.data.attributes.new(name,kind,'POINT');field='vector' if kind=='FLOAT_VECTOR' else 'value'
    attr.data.foreach_set(field,np.asarray(values,dtype='f').ravel())
def second_cycle(tree):
    if not tree.animation_data:return
    for fc in tree.animation_data.action.fcurves:
        pts=[(p.co.x,p.co.y,p.interpolation) for p in fc.keyframe_points]
        for fr,vl,interp in pts:
            if 415<=fr<=779:
                p=fc.keyframe_points.insert(fr+365,vl,options={'FAST'});p.interpolation=interp
        fc.update()
        if 'day of year' in fc.data_path:
            for p in fc.keyframe_points:
                if int(p.co.x) in (414,779):p.interpolation='CONSTANT'
def shift_local(nt,inst,breeze):
    axis=inst.inputs['Rotation'].links[0].from_socket
    wiggle=vector(nt,'SCALE',(.14,.087,.061),breeze,'Wind at the insertion',590,200)
    shaken=vector(nt,'ADD',axis,wiggle,'Attached rotation',828,115)
    link(nt,shaken,inst.inputs['Rotation'])
def broadwind(obj,nt):
    n=len(obj.data.vertices);putfield(obj,'wind phase',rng.uniform(-1.47,1.47,n))
    clock=node(nt,'GeometryNodeInputSceneTime','Frame time',-100,-1650).outputs['Frame']
    pos=node(nt,'GeometryNodeInputPosition','Canopy position',-140,-1420).outputs[0]
    dot=node(nt,'ShaderNodeVectorMath','Travelling gust',100,-1420);dot.operation='DOT_PRODUCT';link(nt,pos,dot.inputs[0]);link(nt,(.93,.66,1.06),dot.inputs[1])
    t=mathnode(nt,'MULTIPLY',clock,.092,'Gentle wind',95,-1680)
    m=mathnode(nt,'ADD',t,dot.outputs['Value'],'Time and height',295,-1430)
    phase=channel(nt,'wind phase',300,-1690)
    k=mathnode(nt,'ADD',m,phase,'Independent blade phase',496,-1430)
    return mathnode(nt,'SINE',k,None,'Pendulum',710,-1440)
for ob in (leaf,flower,bud):
    nt=ob.modifiers[0].node_group;ns=nt.nodes;second_cycle(nt)
    inst=ns.get('Rooted to the branch')
    if ob==leaf:
        ns['Extend'].inputs[2].default_value=.90
        ns['Unfurl'].inputs[2].default_value=27.
        ns['Abscission'].inputs[1].default_value=-5.0
        ns['Detach'].inputs[2].default_value=12.
        ns['Wind clears the ground'].inputs[1].default_value=13.0
        ns['Wind clears the ground'].inputs[2].default_value=27.0
        breeze=broadwind(ob,nt);shift_local(nt,inst,breeze)
        fall=ns['Detach'].outputs[0];step=mathnode(nt,'MULTIPLY',fall,pi,'Part of the arc',820,-1020)
        wave=mathnode(nt,'SINE',step,None,'At rest on landing',1040,-1050)
        loft=mathnode(nt,'MULTIPLY',wave,breeze,'Tumbling drift',1210,-1040)
        dev=vector(nt,'SCALE',(.15,-.12,.061),loft,'Side wind',1360,-1040)
        target=ns['Release & settle'].inputs['Offset'];prev=target.links[0].from_socket
        link(nt,vector(nt,'ADD',prev,dev,'Release path',950,-380),target)
    if ob==flower:
        ns['Spring opening'].inputs[2].default_value=9.
        ns['Spent'].inputs[1].default_value=-6.3
        ns['Spent'].inputs[2].default_value=1.5
        breeze=broadwind(ob,nt);shift_local(nt,inst,mathnode(nt,'MULTIPLY',breeze,.51,'Petal response',675,-545))
    if ob==bud:ns['Silvery envelope'].inputs[2].default_value=5.
    inst.location=(1450,830);next(n for n in ns if n.type=='GROUP_OUTPUT').location=(1790,830)
for m in bpy.data.materials:
    if m.name.startswith('Blade ') and m.use_nodes:second_cycle(m.node_tree)
library=next(sc for sc in bpy.data.scenes if sc.name.startswith('03 '))
for ob in list(library.objects):
    if ob.name.startswith('Cup '):
        second_cycle(ob.data.shape_keys)
        soft=ob.modifiers.new('Soft edges • tepal membrane','SUBSURF');soft.levels=0;soft.render_levels=1
    if ob.name.startswith('Blade '):
        form=int(ob.name.split()[1]);orig=arr(ob.data.vertices)
        ob.shape_key_add(name='Summer spread');roll=ob.shape_key_add(name='Opening blade');tip=ob.shape_key_add(name='Drying margins')
        x=orig[:,0].copy();span=np.clip((x-.025)/.155,0,1);side=orig[:,1].copy()
        curled=orig.copy();curled[:,1]*=1.-.76*span**.48;curled[:,2]+=abs(side)*.74*span+.032*span**2
        put(roll.data,curled);dry=orig.copy();dry[:,2]+=.41*abs(side)*span-.029*span**2;dry[:,1]*=1.-.18*span
        put(tip.data,dry)
        start=116+form*.86;fade=283+form*2.25
        for fr,val in [(1,0.),(441,0.),(510,1.),(414+start+2,1.),(414+start+27,0.),(806,0.),(875,1.),(779+start+2,1.),(779+start+27,0.)]:
            roll.value=val;roll.keyframe_insert('value',frame=fr)
        for fr,val in [(1,0.),(49+fade-22,0.),(49+fade+1,1.),(435,0.),(414+fade-22,0.),(414+fade+1,1.),(800,0.)]:
            tip.value=val;tip.keyframe_insert('value',frame=fr)
# Tepal fall: reuse one double surface of a real cup, rooted at that cup. It is
# a separately timed seasonal shard, not a second tree or a screen-space sprite.
src=next(o for o in library.objects if o.name.startswith('Cup 05'))
vtx=arr(src.data.vertices)[:126];vtx-=vtx[:7].mean(axis=0)
polys=[p for p in src.data.polygons if max(p.vertices)<126]
mesh=bpy.data.meshes.new('Abscised tepal • cup 05');mesh.from_pydata(vtx.tolist(),[],[tuple(p.vertices) for p in polys]);mesh.update()
for m in list(src.data.materials)[:2]:mesh.materials.append(m)
uv=mesh.uv_layers.new(name='Surface')
for p,orig in zip(mesh.polygons,polys):
    p.material_index=orig.material_index;p.use_smooth=True
    for m1,m2 in zip(p.loop_indices,orig.loop_indices):uv.data[m1].uv=src.data.uv_layers[0].data[m2].uv
pet=bpy.data.objects.new('Tepal • release form',mesh);library.collection.objects.link(pet);pet.location=(1.15,-.3,0)
# Sampling is deterministic; only selected flowers shed visible, tumbling tepals.
idx=np.nonzero(rng.random(len(cup25))<.33)[0];P=cup25[idx].copy();P[:,2]+=.059
pm=bpy.data.meshes.new('Petal release stations');pm.from_pydata(P.tolist(),[],[]);pm.update()
po=bpy.data.objects.new('Falling tepals • spring',pm);flower.users_collection[0].objects.link(po);po.parent=flower.parent
ends=np.empty(len(cup25),dtype='f');flower.data.attributes['end'].data.foreach_get('value',ends)
putfield(po,'release',ends[idx]-rng.uniform(2.,6.,len(idx)))
putfield(po,'source index',idx)
delta=np.column_stack([rng.uniform(-.58,.36,len(idx))-.11*P[:,0],rng.uniform(-.62,.62,len(idx))-.13*P[:,1],.013-P[:,2]])
putfield(po,'petal drift',delta,'FLOAT_VECTOR')
spin=np.column_stack([rng.uniform(-1,1,len(idx)),rng.uniform(-1,1,len(idx)),rng.uniform(-4,4,len(idx))])
putfield(po,'petal spiral',spin,'FLOAT_VECTOR')
nt=bpy.data.node_groups.new('Tepals • grounded release','GeometryNodeTree')
nt.interface.new_socket(name='Stations',in_out='INPUT',socket_type='NodeSocketGeometry')
nt.interface.new_socket(name='Petals',in_out='OUTPUT',socket_type='NodeSocketGeometry')
input_=node(nt,'NodeGroupInput','V67 stations',-1300,800).outputs[0]
day=node(nt,'ShaderNodeValue','Season • day of year',-1440,105).outputs[0]
for f,x in [(1,182),(231,182),(414,365),(415,1),(779,365)]:
    day.default_value=x;day.keyframe_insert(data_path='default_value',frame=f)
for fc in nt.animation_data.action.fcurves:
    for p in fc.keyframe_points:p.interpolation='LINEAR'
second_cycle(nt)
when=channel(nt,'release',-1440,-155);a=mathnode(nt,'SUBTRACT',day,when,'Release day',-1190,80)
fall=smooth(nt,a,0.,12.,-925,390,'Float down');arrive=smooth(nt,a,-1.8,1.5,-925,60,'Abscise')
vanish=smooth(nt,a,13.,22.,-925,-300,'Clear',True);size=mathnode(nt,'MULTIPLY',arrive,vanish,'Shedding',-610,10)
selection=mathnode(nt,'GREATER_THAN',size,.001,'Visible',-384,10)
drift=vector(nt,'SCALE',channel(nt,'petal drift',-895,665,'FLOAT_VECTOR'),fall,'Descent',-585,690)
rot=vector(nt,'SCALE',channel(nt,'petal spiral',-530,-390,'FLOAT_VECTOR'),fall,'Tumbling',-208,-390)
wind=broadwind(po,nt);phase=mathnode(nt,'MULTIPLY',fall,pi,'Flutter arc',-50,-930)
amp=mathnode(nt,'MULTIPLY',mathnode(nt,'SINE',phase,None,'Arc',180,-930),wind,'Turning wind',425,-930)
curl=vector(nt,'SCALE',(.21,.11,.054),amp,'Tepal swing',690,-930)
offset=vector(nt,'ADD',drift,curl,'Curved path',267,520)
swing=vector(nt,'SCALE',(3.1,2.34,1.2),amp,'Spiral',455,-405);rotation=vector(nt,'ADD',rot,swing,'Flutter axis',705,-400)
pos=node(nt,'GeometryNodeSetPosition','Wind off the branch',620,800)
link(nt,input_,pos.inputs['Geometry']);link(nt,offset,pos.inputs['Offset'])
form=node(nt,'GeometryNodeObjectInfo','Original double surface',474,244);form.inputs['Object'].default_value=pet;form.transform_space='ORIGINAL'
inst=node(nt,'GeometryNodeInstanceOnPoints','Tepals in flight',1000,800)
for key,val in [('Points',pos.outputs[0]),('Selection',selection),('Instance',form.outputs['Geometry']),('Rotation',rotation),('Scale',size)]:link(nt,val,inst.inputs[key])
link(nt,inst.outputs[0],node(nt,'NodeGroupOutput','Geometry',1320,800).inputs[0]);po.modifiers.new('Tepal fall','NODES').node_group=nt
profile['visibleTepalSources']=len(idx)
s.frame_end=961
for fr,title in [(512,'Petal fall'),(780,'Second new year'),(857,'Renewed blossom'),(915,'Second leaf out'),(961,'Renewed canopy')]:s.timeline_markers.new(title,frame=fr)
msg('Annual renewal',s.frame_end,'frames • tepal release',len(idx))
s.frame_set(492)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        z=area.spaces.active;z.overlay.show_overlays=False;z.region_3d.view_perspective='CAMERA';z.region_3d.view_camera_zoom=8
(D/'camera-fit.json').write_text(json.dumps(profile,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Magnolia-Portrait.blend'),compress=True)
