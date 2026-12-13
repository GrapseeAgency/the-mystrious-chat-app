"""Native sample movie, 12 fps with a modest pause at key points. Run under the same Blender as the master."""
import bpy, sys, resource, time,json
from pathlib import Path
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
path.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.resolution_x=s.render.resolution_y=376;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_auto_tile=False;s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST';s.render.use_persistent_data=True;s.cycles.samples=2
# The study cameras follow one bud's index in the wood. Both flowering
# years and the intervening pause come from the same calendar.
import runpy
runpy.run_path(str(Path(__file__).resolve().with_name('lenses.py')))['inspect'](s)
station=0
watch=json.loads((Path(__file__).resolve().parents[1]/'terminals.json').read_text())['primaries'][station]
def frame(y,d):return 1144+365*(y-2)+d
shots=[]
def scene(cam,f,label,hold=1):shots.append(dict(cam=cam,f=f,label=label,hold=hold))
# The orchard viewpoint is locked through that first spring. The second
# cut holds a fixed field at the next insertion, then returns to the plant.
for d in (78,95,99,103,106,109,111,113,115,117,119,121,123,125,127,129,131,133,135,137,139,141,143,145,147,150,153,156,159,162,166,171,177,182):
 scene('First light • low portrait',frame(2,d),'The first flush  /  day '+str(d),7 if d in (78,182) else 2)
for d in (124,126,128,130,132,134,136,138,140,142,144,146,148,150):
 scene('Spur',frame(2,d),'A new lateral  /  day '+str(d),5 if d in (124,150) else 2)
for d in range(183,197):
 scene('First light • low portrait',frame(2,d),'Wind in the young crown')
for d in (240,265,277,285,292,298,303,306,309,311,313,315,317,319,321,323,325,327,329,333,338,344,365):
 scene('Autumn • first winter' if 306<=d<=333 else 'First light • low portrait',frame(2,d),'Leaves settle' if 306<=d<=333 else 'The first autumn' if d<=333 else 'Winter returns',7 if d in (292,333,365) else 1)
for y in (2,3,4):
 for d in ([182] if y==2 else [78,106,119,127,135,143,152,166,182]):
  scene('Ledger',frame(y,d),f'Fixed lens  /  year {y}',6 if d in (78,182) else 1)
for y in (5,6,8,11,14,18,21,25):
 scene('Years',frame(y,78),f'Spring  /  year {y}',7 if y!=25 else 12)
for j,row in enumerate(watch['samples']):
 season='Winter bud' if j in (0,4) else 'Bloom' if j in (1,5) else 'Narrow bud' if j==2 else 'No flower here'
 scene('Watch %d-%d |'%(station,j),row['frame'],f"{season}  /  year {row['year']}",8)
for d in (107,123,150,182,258,277,287,303,321,343,365):
 scene('Years',frame(25,d),'Year 25  /  in leaf' if d<265 else 'Year 25  /  autumn' if d<332 else 'Year 25  /  winter',7 if d in (182,287,365) else 2)
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
start=time.time()
for j,q in enumerate(shots):
 target=path/f'{j:03}.png'
 if target.is_file() and target.stat().st_size>1200:continue
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(q['cam']))
 s.frame_set(q['f']);s.render.filepath=str(target)
 bpy.ops.render.render(write_still=True)
 print('RENDER',j,round(time.time()-start,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

