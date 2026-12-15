"""Apply the camera-only reframing if checking a preliminary authoring save."""
from pathlib import Path
import bpy,sys
D=bpy.data;s=bpy.context.scene
assert s.get('bl_templates')==38 and s.frame_end==3120
o=next(q for q in s.objects if q.name.startswith('BD ·'))
o.data.shift_y=.44
o['usage']='Portrait companion for 390 × 844. Use B for the original fixed profile mask. This carries F’s lens and aim, with a taller vertical view. A vertical offset keeps the bottom edge of the forest floor out of frame.'
p=Path(__file__).resolve().parent/'between.py';q=D.texts['Between the Lobes | between.py'];q.clear();q.write(p.read_text())
p=Path(sys.argv[-1]).resolve();assert not p.exists()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
print('REFRAMED PORTRAIT',p.stat().st_size,flush=True)
