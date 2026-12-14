"""Set four observation cameras without pruning foreground leaves.
This second pass operates on the paired-bud file, not on the prior release.
"""
from pathlib import Path
import bpy,sys,hashlib
from mathutils import Vector as V
D=bpy.data;s=bpy.context.scene
old=Path(D.filepath).resolve();out=Path(sys.argv[-1]).resolve()
assert old!=out and not out.exists()
assert s['parent_maple_sha256']=='227c525ad42aa8ae96c049576b40e746db4fb2c3ff112e9fd09fccc46602bd23'
assert s['pb_buds']==1728 and s.frame_current==1
assert not D.texts.get('Opposite | refocus.py')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
def camera(k):return next(o for o in s.objects if o.name.startswith(k+' ·'))
def view(key):return (camera(key).rotation_quaternion@V((0.,0.,1.))).normalized()
def frame(key,eye,width,lens,stop,center=None):
    o=camera(key)
    if center is None:center=V(o['pb_center'])
    o['pb_center']=list(center)
    d=width*lens/36.
    o['earlier_direction']=list(view(key))
    o['earlier_lens']=o.data.lens
    eye=eye.normalized()
    o.location=center+d*eye
    o.rotation_quaternion=(-eye).to_track_quat('-Z','Y')
    o.data.dof.focus_distance=d;o.data.dof.aperture_fstop=stop
    o.data.lens=lens
    print('FRAMING',key,'view',tuple(eye),'target',tuple(center),flush=True)
# AF already sees the last pair from high above the crown, between the
# leaves. Advance along that sightline rather than looking through a leaf.
frame('AP',view('AF'),.0119,79.,146.)
# Move around the second pair enough to clear its curving stalk.
axis=V(camera('AO')['pb_center'])
frame('AO',view('AN')+.218*view('AO')+.231*axis.normalized(),.0102,78.,141.)
# Long and short axes of the same pendulous flower, not a replacement
# specimen. Look between nearby flower seats on the outer side of the spray.
frame('AQ',V((.888,.006,.416)),.01084,80.,136.)
frame('AR',V((.769,-.354,-.317)),.01179,79.,121.,V((.00048,-.00085,-.00187)))
s['pb_focus_pass']=True
D.texts.new('Opposite | refocus.py').from_string(Path(__file__).read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('REFRAMED',out.stat().st_size)
