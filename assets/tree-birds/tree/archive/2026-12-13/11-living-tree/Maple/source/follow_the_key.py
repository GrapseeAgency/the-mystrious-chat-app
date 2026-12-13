"""A native optical rig over the retained trajectory of one of the 90 original wing halves."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector as V
D=bpy.data;s=bpy.context.scene;out=Path(sys.argv[-1])
assert not out.exists() and s['wing_flight_count']==90
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
w=max(ledger['sites'][7]['launches'],key=lambda q:q['duration']+.23*(q['t']-2578))
target=D.objects[w['name']];a=w['t'];b=a+w['duration']
assert target['release_frame']==a and target['touchdown_frame']==b
c=D.cameras.new('Q · One wing to the grass')
c.lens=85;c.clip_start=.001;c.clip_end=40.;c.dof.use_dof=True;c.dof.focus_distance=.178;c.dof.aperture_fstop=39.;c.dof.aperture_blades=9
cam=D.objects.new(c.name,c);D.collections['18 | Under the leaves · bloom and flight'].objects.link(cam)
cam.rotation_mode='QUATERNION'
look=cam.constraints.new('COPY_LOCATION');look.name='Follow the nutlet, not the rotation';look.target=target;look.use_offset=True
for t,az,el in [(-.15,-75.,-51.),(.0,-75.,-51.),(.19,-61.,-27.),(.56,-29.,11.),(.74,-16.,30.),(1.,-12.,56.),(1.2,-10.,59.)]:
    u=math.radians(az);v=math.radians(el);f=a+t*(b-a)
    eye=V((-math.cos(u)*math.cos(v),-math.sin(u)*math.cos(v),math.sin(v)))
    cam.location=eye*.178;cam.rotation_quaternion=(-eye).to_track_quat('-Z','Y')
    for p in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=p,frame=f)
for fc in cam.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    fc.update()
cam['site']=7;cam['wing_name']=target.name;cam['release']=a;cam['landing']=b
s.timeline_markers.new('Q | single key releases',frame=a)
s.timeline_markers.new('Q | last turn above grass',frame=b-1)
s['follow_launch']=a;s['follow_landing']=b;s['follow_key']=target.name
D.texts['Open first · Keys in the wind'].write(f"""\nQ follows {target.name} from frame {a} to {b}.
It looks at the centre of the nutlet without inheriting its rotation.
No other camera or tree element is switched off.\n""")
D.texts.new('Source · follow_the_key.py').from_string(Path(__file__).read_text())
print('TRACK',a,b,target.name,flush=True)
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

