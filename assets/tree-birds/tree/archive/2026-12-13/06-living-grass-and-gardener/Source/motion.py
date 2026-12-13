"""Blender Workbench proof, two-frame increments at 12 fps. Original frame rate and duration are preserved."""
from pathlib import Path
import bpy,sys,time
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]).resolve();folder.mkdir(exist_ok=True,parents=True)
s.render.engine='BLENDER_WORKBENCH';s.display.shading.type='SOLID'
s.display.shading.color_type='VERTEX';s.display.shading.light='STUDIO';s.display.shading.studio_light='paint.sl'
s.display.shading.show_cavity=False;s.display.shading.show_shadows=False;s.display.shading.show_specular_highlight=False
s.display.render_aa='FXAA';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=-.08
s.render.film_transparent=False;s.world.color=(.99,.972,.908);s.render.image_settings.color_mode='RGB'
s.render.resolution_x=1352;s.render.resolution_y=704;s.render.resolution_percentage=100
s.render.image_settings.compression=14
hero=next(o for o in s.objects if o.name.startswith('00   /   Fieldwork'))
close=next(o for o in s.objects if o.name.startswith('00   /   Litter'))
water=next(o for o in s.objects if o.name.startswith('00   /   Care'))
close.data.ortho_scale=4.65;close.location.z-=.025
water.data.ortho_scale=4.717;water.location.x=-1.565;water.location.z-=.045
frames=list(range(1,429,2))
if len(args)>1:frames=list(map(int,args[1:]))
for f in frames:
    c=close if 93<=f<=174 else water if 198<=f<=226 else hero
    s.camera=c;s.frame_set(f);path=folder/('%04d.png'%((f-1)//2))
    if path.is_file() and path.stat().st_size>0:continue
    s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    print('MOTION',f,flush=True)
