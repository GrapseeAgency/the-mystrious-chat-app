"""Native continuation of Maple-Paired-Buds.blend. Run on an immutable source file."""
from pathlib import Path
import sys,hashlib,json,math,time
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from first_green_utils import *
from mathutils import Matrix,Quaternion
import year,collars,next_flush
s=bpy.context.scene
starting=Path(D.filepath).resolve();target=Path(sys.argv[-1]).resolve()
assert starting!=target and not target.exists()
h=hashlib.sha256(starting.read_bytes()).hexdigest()
assert h=='3ee144d5897d1fd6559889ad990ee1f6bfcffb47690cc66e2e05e1812cf19076'
assert s.frame_end==2772 and s['fg_shoot_count']==216 and s['pb_buds']==1728
s['ar_inherited_hash']=s['parent_maple_sha256']
s['parent_maple_sha256']=h;s['ar_base_commit']='bcf4f673cb6f2e997a272b809626d8796750693d'
s['ar_base_blob']='9f5a1a046e1ffdb907717064952c1fed03580053'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
s.frame_end=year.END
s.name='Maple | After the Rain'
start=time.monotonic()
def say(*a):print('FOLDED',round(time.monotonic()-start,2),*a,flush=True)
say('begin',len(s.objects),h)
year.calendar(s)
say('calendar',s['ar_landings'],s['ar_propagated_keys'])
native=D.collections.new('29 | After the Rain · wood from last year’s buds')
s.collection.children.link(native)
masters=D.collections.new('30 | After the Rain · source scales and scars')
masters.use_fake_user=True
optics=D.collections.new('31 | After the Rain · the same pair')
s.collection.children.link(optics)
sel,roots=collars.make(s,native,masters)
say('bud choices',s['ar_new_shoots'])
info=next_flush.make(s,sel,roots,native)
say('shoots and blades',s['ar_leaf_count'])
s.frame_set(2825);bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get()
st=D.objects['First green | extending wood']
ra=roots.evaluated_get(g)
assert len(ra.data.vertices)==s['pb_buds']
def lens(code,title,index,direction,span,fnum,step=0.,lift=.001):
    c=D.cameras.new(code+' · '+title);c.lens=82.;c.clip_start=.00012;c.clip_end=48.
    c.dof.use_dof=True;c.dof.aperture_blades=9;c.dof.aperture_fstop=fnum
    dist=span*c.lens/36.;c.dof.focus_distance=dist
    o=D.objects.new(c.name,c);optics.objects.link(o)
    eye=direction.normalized()
    w=st.evaluated_get(g);vertex=int(read(D.objects['Opposite | scales at the leaf bases'],'pb_site')[index][0])
    rest=w.data.vertices[vertex].co.copy()
    x=V(read(ra,'ar_x')[index]);z=V(read(ra,'ar_z')[index])
    delta=V(read(ra,'ar_seat')[index])-rest+x*step+z*lift
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(-eye).to_track_quat('-Z','Y')
    o.parent=st;o.parent_type='VERTEX';o.parent_vertices=(vertex,0,0);o.matrix_parent_inverse=Matrix.Identity(4)
    o.location=delta+eye*dist;o['seat']=index;o['ar_offset']=delta[:]
    return o
def direction(code):return first(D.objects,code+' ·').rotation_quaternion@V((0.,0.,1.))
orig=direction('AO')
X=V(read(ra,'ar_x')[130]);Z=V(read(ra,'ar_z')[130]);Y=Z.cross(X)
if Y.dot(orig)<0:Y.negate()
lens('AU','The exposed leaf cushion',130,(Y+X*.86+Z*.039),.00745,173.,.00004,-.00008)
lens('AV','One shoot out of two red points',130,(Y+X*.32-Z*.01),.0261,149.,.00136,.0047)
lens('AW','Beyond the leaf scars',130,(Y+X*.16-Z*.079),.142,74.,.012,.021)
lens('AX','In the open seam',130,(orig*.33+Y+X*.29),.00947,172.,.00033,.00141)
lens('AY','Where the upper pair divides',134,direction('AP'),.0434,126.,.00034,.009)
lens('AZ','Six springs later',134,direction('AF'),.431,35.,.009,.048)
say('lenses')
for t,name in [(2777,'Amber above the bud'),(2799,'A falling leaf uncovers the scar'),(2822,'Winter at the last fork'),(2833,'A first scale lifts'),(2839,'Another shoot emerges'),(2846,'Red flowers above the bank'),(2850,'A young pair opens'),(2868,'Three new pairs'),(2897,'The green crown'),(2940,'Next year in the axils')]:
    s.timeline_markers.new(name,frame=t)
s['ar_calendar']='One additional winter and the next spring and summer on the same wood. Intervals are compressed.'
s.render.filepath='//frames/After-the-Rain-'
D.texts.new('After the Rain | start here').from_string("""The existing maple continues beyond frame 2772, to frame 2940.
Camera F still follows the whole tree from its earliest growth.
Start at AO, 2772. The leaf at the second node falls and leaves a scar beneath the two points. AU studies the cushion underneath.
At AX, watch the scales part around 2834. AV and AW follow the new shoot. AY and AZ follow the pair farther along the same branch.
A dormant bud stays closed; the active ones grow in three overlapping waves.
Look from O and AG at the return of the small flowers near frame 2846.
Collection 29 has the point carrier, the actual new shoots, and attached leaves. Leaf templates, timing, wind, gardens and phone registration remain inherited.
Prior help texts document their own stages of the work; earlier end frames refer to those versions.
""")
for k in ['after_the_rain','collars','next_flush','year','first_green_utils']:
    D.texts.new('After the Rain | '+k+'.py').from_string((here/(k+'.py')).read_text())
s.frame_set(1)
bpy.context.view_layer.update()
say('saving')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
say('saved',target.stat().st_size)
