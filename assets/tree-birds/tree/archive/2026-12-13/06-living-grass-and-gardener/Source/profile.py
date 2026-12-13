"""Proof at the profile size: replace the static trunk in memory with the archived whole Magnolia.
No model is saved. Run with the Fieldwork scene open; pass Magnolia-Portrait.blend and an output folder.
"""
import bpy,sys,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
p=Path(args[0]).resolve();out=Path(args[1]).resolve();out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
def checksum(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert checksum(p)==s['Study collar source SHA256']
for o in s.objects:
    if o.name.startswith('Magnolia  /'):o.hide_render=True
with bpy.data.libraries.load(str(p),link=False) as (origin,copy):
    copy.scenes=[n for n in origin.scenes if n.startswith('01 ')]
study=copy.scenes[0]
for c in study.collection.children:
    if c.name.startswith(('01   /','02   /')):s.collection.children.link(c)
parent=next(o for o in s.objects if o.name.startswith('Magnolia • specimen'))
parent.location.z=-.044;parent.scale*=1.14
s.frame_set(211);s.camera=next(o for o in s.objects if o.type=='CAMERA' and '390' in o.name)
s.render.resolution_x=780;s.render.resolution_y=1688;s.render.resolution_percentage=100
s.cycles.samples=10;s.render.filepath=str(out/'10-Phone.png')
bpy.ops.render.render(write_still=True)
assert checksum(p)==s['Study collar source SHA256']
