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
import runpy
lenses=runpy.run_path(str(Path(__file__).resolve().with_name('lenses.py')))
lenses['inspect'](s,moving=True)
def frame(y,d):return 1144+365*(y-2)+d
shots=[]
def see(cam,f,label,hold=1,section='wood'):
    shots.append(dict(cam=cam,f=f,label=label,hold=hold,chapter=section))
for y in (2,3,4):see('Ledger',frame(y,182),'Summer  /  year '+str(y),9)
for d in (49,55,59,63,66,69,72,75,78,81,84,87,91,95,100,109,123):
    see('New cups',frame(6,d),'Early flowers  /  year 6',5 if d in (49,78,100) else 2)
for y in (6,10,14,18,22,25):see('Years',frame(y,78),'Spring  /  year '+str(y),7 if y<25 else 10)
for d in (45,52,56,59,62,65,68,71,74,77,80):
    see('Years',frame(25,d),'Year 25  /  day '+str(d),6 if d in (45,74) else 2,'orchard')
for f in (448,458,462):see('Silk',f,'One bud  /  tip 558',5,'cup')
for f in (462,464,466,468,470,472,474,476,478,480,482,484):
    see('April',f,'A flower opens  /  tip 558',5 if f in (462,478,484) else 2,'cup')
for f in (477,479,481,483,485):
    see('Honey',f,'Inside the cup',7 if f in (481,485) else 2,'cup')
mark=json.loads((Path(__file__).resolve().parents[1]/'flowerproof.json').read_text())['tracked']['release_frames']
# Keep the lens on the socket. Count parts still physically attached,
# including the brief intervals after one neighbour but before the next.
for sample in range(28):
    f=485.+.25*sample
    n=sum(v>=f for v in mark)
    see('April',f,'Tepals remaining  /  '+str(n),6 if f in (485.,487.,489.,491.) else 1,'release')
trail=json.loads((Path(__file__).resolve().parents[1]/'tepal-flight.json').read_text())['samples']
for item in trail:
    key=item['label']
    title={'485':'One tepal  /  before release','drop00':'Where it comes loose','drop12':'On the grass','491':'Four days later','493':'Six days later'}.get(key,'One tepal comes down')
    see('Trace '+key+' |',item['frame'],title,6 if key in ['485','drop00','drop12','491','493'] else 2,'descent')
for f in (493,500,512,524,533,541,552):
    see('Pearl',f,'After the flower',5 if f in (493,524,552) else 2,'seed')
for f in (553,563,578,601,625,649,663,680,687):
    see('Embers',f,'A fruit ripens',5 if f in (553,625) else 10 if f==687 else 2,'seed')
for d in (73,78,81,85,89,92,94,97,101,105,110,115,121):
    see('Hearth',frame(25,d),'Tepals on grass  /  day '+str(d),6 if d in (73,94,121) else 2,'floor')
for d in (83,86,90,94,98,102,108,114,119,126,132,144,159,182,250,275,290,299,306,314,324,341,365):
    see('Years',frame(25,d),'Year 25  /  day '+str(d),8 if d in (83,182,299,365) else 2,'orchard')
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
start=time.time()
for j,q in enumerate(shots):
 target=path/f'{j:03}.png'
 if target.is_file() and target.stat().st_size>1200:continue
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(q['cam']))
 fr=q['f'];s.frame_set(int(fr),subframe=fr-int(fr));s.render.filepath=str(target)
 if q['cam']=='Embers' or q['cam']=='Pearl' and fr>=524:lenses['fruit'](s,fr)
 bpy.ops.render.render(write_still=True)
 print('RENDER',j,round(time.time()-start,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)


