"""Advance the verified native Maple scene. No replacement objects, rest meshes,
external caches, scripted drivers, view-dependent scaling or automatic Python."""
import bpy,math,sys,json,hashlib,random
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi
import numpy as np
s=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
src=Path(bpy.data.filepath).resolve()
assert src!=out and hashlib.sha256(src.read_bytes()).hexdigest()=='b0bdcea359f32a1b29430375089de91786ad6d722ee87d7bc3b809ee9588bded'
assert s['source_day']==1800
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
def log(*v):print('MAPLE2',*v,flush=True)
def smooth(fc):
    for k in fc.keyframe_points:
        k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
    fc.update()
def textblock(name,text):
    obj=bpy.data.texts.new(name);obj.from_string(text)
def saturate(x):return max(0.,min(1.,x))
def ease(t):t=saturate(t);return t*t*(3.-2.*t)
s['previous_blend_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
s['portrait_scope']='Camera and reserved-band studies only. No change to the native Profile card.'
s['motion_scope']='Time-compressed growth; field deformation carries both mounts and wood. Simulated breezes, not physical load or collision guarantees.'
s.name='Maple | On the wind'
s.render.fps=18
# Smooth the shared cambium / growth actions once, preserving their key poses.
seen=set()
for key in bpy.data.shape_keys:
    act=key.animation_data and key.animation_data.action
    if not act or act.name in seen:continue
    seen.add(act.name)
    for f in act.fcurves:smooth(f)
for mat in bpy.data.materials:
    if mat.node_tree and mat.node_tree.animation_data and mat.node_tree.animation_data.action:
        for f in mat.node_tree.animation_data.action.fcurves:smooth(f)
# A shared 3D lattice moves every existing attachment and annual extension.
# Four independently phased editable shape keys; the bottom control rows
# explicitly stay fixed at and below the root collar. No rigid-tree rotation.
rig=bpy.data.collections.new('09 | Field and cameras');s.collection.children.link(rig)
L=bpy.data.lattices.new('Acer · shared bending envelope')
L.points_u=6;L.points_v=6;L.points_w=12
L.interpolation_type_u='KEY_BSPLINE';L.interpolation_type_v='KEY_BSPLINE';L.interpolation_type_w='KEY_BSPLINE'
field=bpy.data.objects.new('Acer | breeze field · anchored at grade',L);rig.objects.link(field)
field.location=(0,0,1.925);field.scale=(1.63,1.63,.55)
field.hide_render=True;field.display_type='WIRE'
base=field.shape_key_add(name='Basis')
labels=['01 | Low prevailing gust','02 | Side-to-side release','03 | Canopy lag','04 | Leeward tips']
keys=[field.shape_key_add(name=label,from_mix=False) for label in labels]
for j,p in enumerate(base.data):
    x,y,z=(p.co[i]*field.scale[i]+field.location[i] for i in range(3))
    h=saturate((z-.36)/4.35);r=saturate(math.hypot(x,y)/3.8)
    main=h**1.74
    sprig=(h**1.14)*(.20+.8*r)
    lateral=((h**.85)*r)
    offsets=[(.151*main,.023*main,-.008*x*main),
             (-.024*main,.119*main,-.008*y*main),
             (.055*sin(.91*y+1.52*z)*sprig,.041*cos(.96*x+.83*z)*sprig,.059*sin(x*.97)*sprig),
             (.076*cos(y+.67*x)*lateral,.032*sin(1.5*x-.92*z)*lateral,.091*cos(.82*y+1.47*x)*lateral)]
    for k,delta in zip(keys,offsets):
        k.data[j].co=p.co+Vector(tuple(delta[i]/field.scale[i] for i in range(3)))
for k in keys:k.slider_min=-1.;k.slider_max=1.
for f in list(range(1,973,3))+[972]:
    ramp=ease((f-1)/26.)
    gust=(.69+.20*cos(f*.029)+.10*sin(.109*f))
    wave=[.61*sin(.097*f)+.33*sin(.041*f+.28),
          .58*sin(.084*f-.6)+.27*cos(.037*f),
          .62*sin(.158*f-.76)+.31*cos(.097*f+.41),
          .68*sin(.212*f+.81)+.27*sin(.311*f-.11)]
    for i,(k,v) in enumerate(zip(keys,wave)):
        k.value=v*gust*ramp;k.keyframe_insert(data_path='value',frame=f)
for fc in L.shape_keys.animation_data.action.fcurves:smooth(fc)
L.shape_keys.animation_data.action.name='Acer | travelling breeze · four delayed components'
field['note']='Edit the four lattice shape key tracks to change the breeze. The lowest rows are still.'
# Significantly cheaper to insert through the RNA modifier list than to select
# and apply operators; no conversion or destruction of the original mesh data.
total=0
for name in ('Source woody axes','Editable leaf organs','Recorded compact buds','Permanent leaf scars','05 | Annual extensions · four flushes','06 | Leaf stations · select by point'):
    seq=bpy.data.collections[name].objects
    for o in seq:
        mod=o.modifiers.new('Breeze | shared branch space','LATTICE')
        mod.object=field
        if len(o.modifiers)>1:o.modifiers.move(len(o.modifiers)-1,0)
        total+=1
    log(name,len(seq))
s['breeze_bound_objects']=total
# Rephase shedding and bud break, favouring nearby nodes and exposure. The
# dynamic landing destination below is absolute: fallen litter does not sway
# with a moving parent. Petiole local motion remains separate from wood.
R=random.Random(117205)
for o in bpy.data.collections['06 | Leaf stations · select by point'].objects:
    mesh=o.data;n=len(mesh.vertices)
    at=mesh.attributes
    target=at.new('landing_point_m','FLOAT_VECTOR','POINT')
    pos=np.empty(n*3,'f');mesh.shape_keys.key_blocks[-1].data.foreach_get('co',pos)
    p=pos.reshape((-1,3));drift=np.empty(n*3,'f');at['landing_delta'].data.foreach_get('vector',drift)
    target.data.foreach_set('vector',(pos+drift).astype('f'))
    for key in ('abscission','float_days','retention','bud_break','amplitude','sway'):
        values=[]
        for i,(x,y,z) in enumerate(p):
            x,y,z=float(x),float(y),float(z)
            air=sin(2.1*x+.9*z)*cos(1.6*y-.62*z)
            if key=='abscission':
                q=R.random()
                if q<.10:a=119+q*170
                elif q<.89:a=136+(q-.10)*25.4
                else:a=156+(q-.89)*48.
                val=min(162.6,max(117.,a-2.4*air-.83*(z-2.2)))
            elif key=='float_days':val=3.8+1.28*z+R.uniform(.15,1.2)
            elif key=='retention':val=R.uniform(11.1,15.8) if R.random()<.93 else 51.
            elif key=='bud_break':val=1.7+R.uniform(.9,14.1)+2.2*air
            elif key=='amplitude':val=R.uniform(.013,.061)*(.77+.065*z)
            else:val=1.2*x-.79*y-.61*z+R.uniform(-1.2,1.2)
            values.append(val)
        at[key].data.foreach_set('value',np.array(values,dtype='f'))
    mesh.update()
log('stations done')
G=next(g for g in bpy.data.node_groups if g.name.startswith('Acer | yearly flush'))
N=G.nodes
def link(a,b):G.links.new(a,b)
def node(kind,name,x,y):
    n=N.new(kind);n.name=n.label=name;n.location=(x,y);return n
p=node('GeometryNodeInputPosition','Bending socket',-1440,-1950)
target=node('GeometryNodeInputNamedAttribute','Resting point in soil',-1420,-1740);target.data_type='FLOAT_VECTOR';target.inputs['Name'].default_value='landing_point_m'
sub=node('ShaderNodeVectorMath','Release from the moving stem',-1160,-1780);sub.operation='SUBTRACT'
link(target.outputs['Attribute'],sub.inputs[0]);link(p.outputs['Position'],sub.inputs[1]);link(sub.outputs[0],N['Vector Math.003'].inputs[0])
# A second leaf-local axis, with phase lag and a small extra twist in free fall.
delayed=node('ShaderNodeMath','Delayed side flutter',-840,-1920);delayed.operation='MULTIPLY';delayed.inputs[1].default_value=.77
link(N['Math.005'].outputs[0],delayed.inputs[0])
amp=node('ShaderNodeMath','Cross breeze',-630,-1920);amp.operation='COSINE';link(delayed.outputs[0],amp.inputs[0])
roll=node('ShaderNodeMath','Stipe torsion',-420,-1920);roll.operation='MULTIPLY'
link(amp.outputs[0],roll.inputs[0]);link(N['amplitude'].outputs['Attribute'],roll.inputs[1]);link(roll.outputs[0],N['Combine XYZ'].inputs['Y'])
N['Math.004'].inputs[1].default_value=.25
N['Math.012'].inputs[0 if not N['Math.012'].inputs[0].is_linked else 1].default_value=.108
# Make launch and touchdown continuous, even at subframes. Retain the
# existing first cohort IDs, end positions and authored drop route.
for o in bpy.data.collections['Editable leaf organs'].objects:
    a=o.animation_data.action
    for fc in a.fcurves:
        if fc.data_path in {'location','rotation_quaternion','scale'}:smooth(fc)
# Gentle differentiated spring/late-autumn timing in the existing material.
for mat in bpy.data.materials:
    if not mat.name.startswith('Lamina') or not mat.node_tree.animation_data:continue
    act=mat.node_tree.animation_data.action
    for fc in act.fcurves:
        if 'Autumn' in fc.data_path:
            for pt in fc.keyframe_points:
                f=round(pt.co.x);phase=(f+51)%180
                if phase==117:pt.co.y=-.30
                if phase==126:pt.co.y=-.032
            smooth(fc)
# New independent portrait cameras. 3D geometry is not squeezed to fit.
# The viewer sees the centre of a broad tree and peripheral crown bleed.
s.frame_set(803)
garden=bpy.data.objects['Unbroken soil, distant woodland blur']
garden.scale.y*=1.18
basecam=s.camera
rotation=Vector((-.156,.96,-.295)).normalized().to_track_quat('-Z','Y')
axisY=rotation@Vector((0,1,0));axisX=rotation@Vector((1,0,0));axisZ=rotation@Vector((0,0,1))
def lens_samples():
    bases=[];dg=bpy.context.evaluated_depsgraph_get()
    for di in dg.object_instances:
        if di.is_instance and di.object.name.startswith('Leaf ·'):
            bases.append(tuple(di.matrix_world.translation))
    return np.array(bases)
sample=lens_samples();assert len(sample)>25000
point_heights=sample@np.asarray(axisY);point_x=sample@np.asarray(axisX)
def new_camera(w,h,up,bottom):
    c=basecam.copy();c.data=basecam.data.copy();c.name='Profile %d × %d'%(w,h);c.data.name=c.name
    rig.objects.link(c);c.rotation_mode='QUATERNION';c.rotation_quaternion=rotation
    c.data.type='ORTHO';c.data.sensor_fit='AUTO';c.data.dof.use_dof=False
    screen_top=(up+max(19,.032*h))/h;screen_base=(h-bottom-max(15,.026*h))/h
    span=4.78/(screen_base-screen_top)
    for _ in range(3):
        lateral=.041*span*(w/h);mask=abs(point_x-lateral)<(.5*span*w/h+.13)
        peak=np.max(point_heights[mask])+.113
        span=peak/(screen_base-screen_top)
    c.data.ortho_scale=span
    c.location=axisY*((screen_base-.5)*span)+axisX*lateral+axisZ*17.4
    c['output_width_px']=w;c['output_height_px']=h;c['reserved_top_px']=up;c['reserved_bottom_px']=bottom
    c['target_root_fraction']=screen_base;c['target_crown_fraction']=screen_top;c['comparison_mode']='Fixed pitch and square pixels; deliberate peripheral crown bleed'
    log(c.name,span,screen_top,screen_base)
    return c
cams=[new_camera(*args) for args in ((360,640,70,90),(390,844,86,110),(430,932,91,116))]
s.camera=cams[1];s.render.resolution_x=390;s.render.resolution_y=844;s.render.resolution_percentage=100
s.render.pixel_aspect_x=1;s.render.pixel_aspect_y=1
s.render.filepath='//frames/Maple-Living-';s.render.fps=18
s['camera_help']='Profile W × H: use its matching resolution. Garden | fixed growth portrait: original 1520 × 1180 whole-tree camera.'
s['base_camera_name']=basecam.name
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.region_3d.view_camera_zoom=5
textblock('Source · animate.py',Path(__file__).read_text())
textblock('Living Maple | viewing guide','''Open in Blender 4.3.2. No automatic Python, caches, links or internet.
The saved camera is Profile 390 × 844. The two other profile cameras need
their own matching output dimensions; use square pixels. The existing Garden
camera at 1520 × 1180 still reveals every branch in the whole crown.
Frames 1 / 203 / 390 / 577 / 752 compare the growth of the same tree.
794 gold, 803 scarlet, 815 shedding, 837 dormant, 869 flushing, 941 summer.
Field and cameras > breeze field: four native lattice shape tracks graded
from completely planted root to free twigs. Disable the lattice modifier
to compare any mesh against still air. Leaf points follow the deformation
before instancing, then rotate locally; drift is relative to a fixed landing.
Portrait compositions reserve the top and bottom for a proposed full-profile
display. This is an asset study only, not the existing app or a live UI test.''')
field.hide_set(True)
s.frame_set(803)
log('saving')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
log('saved',out.name)
