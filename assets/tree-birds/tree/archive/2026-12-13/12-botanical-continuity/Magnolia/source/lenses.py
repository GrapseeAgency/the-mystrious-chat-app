"""Close reading of one actual leaf. Adds study cameras only, never saves.
Run manually inside Blender, or use render.py. No card or second leaf.
"""
from pathlib import Path
import bpy, math,json
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
def inspect(sc,moving=False):
    trace=json.loads((root/'flight.json').read_text());eye=V(trace['view']).normalized()
    source=next(o for o in sc.objects if o.name.startswith('Tor •') and o.type=='CAMERA')
    z=V((0,0,1.))
    for q in trace['samples']:
        label='Close '+q['key']+' | leaf '+str(trace['index'])
        if label in sc.objects:continue
        p=q['progress'];ground=max(0.,min(1.,(p-.63)/.37))
        f=ground*ground*(3.-2.*ground)
        d=eye.lerp(z,.725*f).normalized()
        aim=V(q['centre'])
        w=.447+.263*math.sin(p*math.pi)+.02*f
        if moving:
            # A closer travelling lens; keep the falling blade legible at phone scale.
            w=.423-.047*math.sin(p*math.pi)+.016*f
        a=source.copy();a.data=source.data.copy()
        source.users_collection[0].objects.link(a)
        a.name=a.data.name=label;a.data.lens=68.
        a.data.dof.use_dof=True;a.data.dof.aperture_fstop=12.7+f*4.2
        if moving:a.data.dof.aperture_fstop=10.1+f*2.4-2.9*math.sin(p*math.pi)
        dist=w*a.data.lens/36.;a.data.dof.focus_distance=dist
        a.location=aim+d*dist;a.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        a['Fixed field width (m)']=w;a['Native frame including subframe']=q['frame']
        a['Carrier']=trace['source'];a['Station']=trace['index']
if __name__=='__main__':inspect(bpy.context.scene)

