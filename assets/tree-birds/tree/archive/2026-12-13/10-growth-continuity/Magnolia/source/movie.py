"""Native sample movie, 12 fps with a modest pause at key points. Run under the same Blender as the master."""
import bpy, sys, resource, time,json
from pathlib import Path
# Review lenses are defined in the source folder, without saving over the master.
import runpy
runpy.run_path(str(Path(__file__).resolve().with_name('optics.py')))['inspect'](bpy.context.scene)
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
path.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.resolution_x=s.render.resolution_y=376;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_auto_tile=False;s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST';s.render.use_persistent_data=True;s.cycles.samples=3
def frame(y,d):return 1144+365*(y-2)+d
shots=[]
def scene(cam,f,label,hold=1):shots.append(dict(cam=cam,f=f,label=label,hold=hold))
# No digital zoom. Each lens remains fixed until a cut, apart from the existing
# Years rig expressly labelled in the final section.
for d in (78,96,106,112,115,119,123):
 scene('First summer',frame(2,d),'Year 2  /  bud break',6 if d in (78,123) else 2)
for d in (111,115,119,122,125,128,131,134,137,141,147,153):
 scene('A leaf 04',frame(2,d),'A leaf opens',5 if d in (111,122,153) else 2)
for d in (124,127,130,133,136,139,142,145,149,154,159,165,171,176):
 scene('First summer',frame(2,d),'Year 2  /  first flush',2)
for d in range(179,205):
 scene('First summer',frame(2,d),'Wind in the leader',1)
for d in (230,252,266,274,277,280,283,286,288,290,292,294,296,298,300,302,304,306,308,310,312,314,316,318,320,322,324,326,328,330,333,337,344,353,365):
 scene('Above the meadow' if 304<=d<=337 else 'First frost',frame(2,d),'Leaves settle' if d<338 else 'Winter returns',6 if d in (280,337,365) else 1)
for y in (3,4):
 for d in (76,102,116,121,126,131,136,141,146,151,156,161,167,174,182):
  scene('Whip',frame(y,d),f'Year {y}  /  shoot growth',5 if d in (76,182) else 1)
for y in (5,6,7,8,9,10):
 scene('Grove',frame(y,182),f'Year {y}  /  fixed lens',5)
for y in (6,8,10,12,14,16,18,20,22,24,25):
 scene('Years',frame(y,78),f'Spring  /  year {y}',6 if y!=25 else 12)
for d in (116,154,182,246,271,287,307,324,348,365):
 scene('Years',frame(25,d),'Year 25  /  in leaf' if d<265 else 'Year 25  /  autumn' if d<332 else 'Year 25  /  winter',5 if d in (182,287,365) else 2)
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
start=time.time()
for j,q in enumerate(shots):
 target=path/f'{j:03}.png'
 if target.is_file() and target.stat().st_size>1200:continue
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(q['cam']))
 s.frame_set(q['f']);s.render.filepath=str(target)
 bpy.ops.render.render(write_still=True)
 print('RENDER',j,round(time.time()-start,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

