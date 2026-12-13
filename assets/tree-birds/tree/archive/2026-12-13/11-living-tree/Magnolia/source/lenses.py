"""Extra study cameras for the six stills at one verified branch station.
Use with terminals.json produced by stations.py. No scene is saved here.
"""
from pathlib import Path
from mathutils import Vector as V
import bpy,json
def inspect(scene):
 loc=Path(__file__).resolve().parent.parent/'terminals.json'
 stations=json.loads(loc.read_text())['primaries']
 base=next(q for q in scene.objects if q.name.startswith('First light • 558') and q.type=='CAMERA')
 for j,entry in enumerate(stations):
    direction=V(entry['view'])
    for number,q in enumerate(entry['samples']):
        name='Watch %d-%d | Site %d'%(j,number,entry['station'])
        if name in scene.objects:continue
        c=base.copy();c.data=base.data.copy()
        base.users_collection[0].objects.link(c)
        c.animation_data_clear();c.data.animation_data_clear()
        c.name=c.data.name=name
        for k in list(c.keys()):del c[k]
        up=V(q['up']);cup=q['organ'].startswith('Cup')
        reach=.09 if cup else .017 if number not in (2,3) else .0093
        span=.352 if cup else .103 if number not in (2,3) else .068
        sto=13.5 if cup else 29 if number not in (2,3) else 48.
        aim=V(q['position'])+up*reach
        c.data.lens=92.
        depth=span*c.data.lens/36.
        c.data.dof.use_dof=True;c.data.dof.focus_distance=depth-(.017 if cup else .002)
        c.data.dof.aperture_fstop=sto
        c.location=aim+direction*depth
        c.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
        c['Station']=entry['station'];c['Review frame']=q['frame']
        c['Study field width (m)']=span
if __name__=='__main__':inspect(bpy.context.scene)

