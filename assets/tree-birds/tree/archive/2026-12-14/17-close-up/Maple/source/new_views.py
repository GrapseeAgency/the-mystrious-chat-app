"""The same observation lenses can be added temporarily to the earlier First Green."""
from first_green_utils import *
from mathutils import Matrix
import json
def make(s):
    folder=D.collections.new('25 | Side Veins · near views')
    s.collection.children.link(folder)
    for prefix,code,title,gain,shift,stop in [
      ('AH','AJ','Along a lobe',1.518,.186,83.),
      ('AE','AK','A pair carries the new wood',1.945,.096,34.),
      ('AG','AL','The opened anthers',1.379,0.,201.),
      ('AI','AM','Silver and cork',1.644,.044,49.)]:
        base=first(s.objects,prefix+' ·')
        ob=base.copy();ob.data=base.data.copy()
        ob.name=ob.data.name=code+' · '+title
        ob.data.lens=base.data.lens*gain;ob.data.shift_x=base.data.shift_x+shift
        ob.data.dof.aperture_fstop=stop
        ob['from_lens']=base.name;folder.objects.link(ob)
    ledger=json.loads(D.texts['First green | new wood ledger'].as_string())
    cfg=json.loads(D.texts['First green | branch optics'].as_string())
    j=s['fg_line'];ring=ledger['sockets'][1];width=ledger['width']
    vertex=(j*ledger['ring_count']+ring)*width
    stem=D.objects[ledger['stem']]
    data=D.cameras.new('AN · At the second leaf pair')
    data.lens=97.;data.clip_start=.00009;data.clip_end=50.
    data.dof.use_dof=True;data.dof.aperture_blades=9;data.dof.aperture_fstop=128.
    ob=D.objects.new(data.name,data);folder.objects.link(ob)
    ob.parent=stem;ob.parent_type='VERTEX';ob.parent_vertices=(vertex,0,0);ob.matrix_parent_inverse=Matrix.Identity(4)
    front=V(cfg['front']).normalized()
    ob.rotation_mode='QUATERNION';ob.rotation_quaternion=(-front).to_track_quat('-Z','Y')
    data.dof.focus_distance=.0284*data.lens/36.;ob.location=front*data.dof.focus_distance
    ob['shoot']=j;ob['ring']=ring;ob['surface_point']=vertex
    return folder

