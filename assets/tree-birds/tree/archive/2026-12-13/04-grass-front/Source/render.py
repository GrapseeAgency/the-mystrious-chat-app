"""Render direct Cycles views from the saved version. No compositing or image-generation step."""
from pathlib import Path
import bpy,sys
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=bpy.context.scene
if not s.get('New blades'):raise ValueError('Open Anuxeve-Verge-Front.blend.')
settings={'Edge':(15,100,'Verge-Front'),'360 ×':(13,200,'Profiles/360x640'),
          '390 ×':(13,200,'Profiles/390x844'),'430 ×':(12,200,'Profiles/430x932'),
          '752 ×':(12,100,'Profiles/752x1482'),'Collar':(8,67,'Studies/Collar'),
          'Foreground':(9,68,'Studies/Grass'),'Meadow':(8,65,'Studies/Oblique')}
for token,(samples,percentage,stem) in settings.items():
    c=next(o for o in s.objects if o.type=='CAMERA' and token in o.name)
    s.camera=c;s.render.resolution_x=c['Frame W'];s.render.resolution_y=c['Frame H']
    s.render.resolution_percentage=percentage;s.cycles.samples=samples
    path=folder/(stem+'.png');path.parent.mkdir(exist_ok=True,parents=True)
    if path.exists():raise FileExistsError('Choose a new folder to protect '+str(path))
    s.render.filepath=str(path)
    # Bottom-only sampling on the two larger profile plates avoids evaluating empty space.
    s.render.use_border=token in ('430 ×','752 ×');s.render.use_crop_to_border=False
    s.render.border_min_y=0.;s.render.border_max_y=.195
    bpy.ops.render.render(write_still=True)
