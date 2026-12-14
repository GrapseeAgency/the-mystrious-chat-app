"""Reopen Winter Wood. Render real animated geometry; no modifications are saved.
-- <output> <motion|terminal|scar|axil|seam|cup|side|heart|whorl|first|lower|larger|blade|fan|grass|floor|tip|fork|stem|wall|follow|profile|wide|petal|fruit|spray> <width> <height> <samples> <frame numbers or start:stop:step>
"""
from pathlib import Path
import bpy,sys,time
folder,kind,w,h,n,*times=sys.argv[sys.argv.index('--')+1:];dest=Path(folder).resolve();dest.mkdir(exist_ok=True,parents=True)
motion=kind=='motion'
if motion:
 import runpy,json
 kind='terminal'
 opt=runpy.run_path(str(Path(__file__).with_name('film_gate.py')))
 opt['install']()
 lens_log=[]
S=bpy.context.scene
assert S.get("pedicel_hubs"),"Only render the supported pedicel masters."
S.camera=bpy.data.objects[{'terminal':'Yoshino | winter terminal','scar':'Yoshino | where a leaf was','axil':'Yoshino | axillary growth','seam':'Yoshino | a year boundary','cup':'Yoshino | one cup','side':'Yoshino | from below','heart':'Yoshino | anthers','whorl':'Yoshino | crossing','first':'Yoshino | the first cut','lower':'Yoshino | a low branch','larger':'Yoshino | a larger shoulder','blade':'Yoshino | last leaf on the shoot','fan':'Yoshino | third leaf from the fork','grass':'Yoshino | settling on grass','floor':'Yoshino | under the autumn crown','tip':'Yoshino | two summers','fork':'Yoshino | spur at the fork','stem':'Yoshino | carrying the old rings','wall':'Yoshino | at the garden wall','petal':'Yoshino | ivory and rose','fruit':'Yoshino | under the fruit','spray':'Yoshino | outer spray','follow':'Yoshino | growing leader','profile':'Profile | 390 × 844','wide':'Yoshino | whole specimen'}[kind]]
S.render.resolution_x=int(w);S.render.resolution_y=int(h);S.render.resolution_percentage=100;S.render.use_persistent_data=True
S.cycles.samples=int(n);S.cycles.use_denoising=True
if kind!='profile':
 S.cycles.max_bounces=2 if int(n)>=6 else 1;S.cycles.diffuse_bounces=1 if int(n)>=6 else 0;S.cycles.glossy_bounces=0
if kind in ('first','lower','larger','stem'):
 S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1
if kind in ('terminal','scar','axil','seam','cup','side','heart','whorl'):
 S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=1
if kind in ('blade','fan','grass','floor','petal','fruit','spray','tip','fork'):
 S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=1
 for o in bpy.data.collections['C | Pedicel and flower templates'].objects:o.modifiers[0].render_levels=2
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for f in [i for arg in times for i in (range(*map(int,arg.split(':'))) if ':'in arg else [int(arg)])]:
 path=dest/f'{kind}-{f:04d}.png'
 if not motion and path.exists():continue
 t=time.time()
 S.frame_set(f)
 if motion:
  lens_log.append(opt['measure']())
  (dest.parent/'lens.json').write_text(json.dumps(lens_log,indent=2))
  if path.exists():continue
 S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 print('NATIVE',f,round(time.time()-t,2),flush=True)
