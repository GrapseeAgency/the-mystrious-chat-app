"""Native sample movie, 12 fps with a modest pause at key points. Run under the same Blender as the master."""
import bpy, sys, resource, time,json
from pathlib import Path
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
path.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.resolution_x=s.render.resolution_y=376;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST';s.render.use_persistent_data=True;s.cycles.samples=3
def frame(y,d):return 1144+365*(y-2)+d
shots=[]
def scene(cam,f,label,hold=1):shots.append(dict(cam=cam,f=f,label=label,hold=hold))
# Separate time scales so a growth jump is never sold as a smoothly
# interpolated portion of one flowering season.
for y in range(2,26):
 scene('Years',frame(y,182),f'Summer  /  year {y}',6 if y in (2,25) else 2)
for y in (6,9,12,15,18,21,23,25):
 scene('Years',frame(y,78),f'Spring  /  year {y}',6)
for f in [453,459,462,464,466,468,470,472,475,479,482,485,488,491,494,497]:
 scene('First light',f,'A single spring flower',5 if f in (453,482,497) else 2)
for f in [485,491,498,501,505,509,513,517,521,525,529,533,537,541,547,557,566,579,596]:
 scene('Years',f,'Tepal fall' if f<523 else 'New leaves' if f<577 else 'Summer',5 if f in (485,521,596) else 1)
for f in [624,652,669,680,689,694,700,704,708,713,719,725,732,744,759,779]:
 scene('Years',f,'Late summer' if f<680 else 'Turning leaves' if f<711 else 'Leaf fall' if f<745 else 'Winter buds',7 if f in (704,779) else 1)
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
start=time.time()
for j,q in enumerate(shots):
 target=path/f'{j:03}.png'
 if target.is_file() and target.stat().st_size>1200:continue
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(q['cam']))
 s.frame_set(q['f']);s.render.filepath=str(target)
 bpy.ops.render.render(write_still=True)
 print('RENDER',j,round(time.time()-start,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

