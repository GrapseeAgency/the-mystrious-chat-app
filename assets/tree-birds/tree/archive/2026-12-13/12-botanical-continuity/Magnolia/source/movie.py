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
runpy.run_path(str(Path(__file__).resolve().with_name('lenses.py')))['inspect'](s,moving=True)
watch=json.loads((Path(__file__).resolve().parents[1]/'flight.json').read_text())
def frame(y,d):return 1144+365*(y-2)+d
shots=[]
def scene(cam,f,label,hold=1):shots.append(dict(cam=cam,f=f,label=label,hold=hold))
for d in (78,104,112,118,124,130,136,142,148,158,170,182,274,294,305,314,321,335,365):
    scene('First light • low portrait',frame(2,d),'The first year  /  day '+str(d),6 if d in (78,182,305,365) else 2)
for y in (2,3,4):
    scene('Ledger',frame(y,182),'A fixed lens  /  summer '+str(y),6)
for y in (6,10,14,18,22,25):scene('Years',frame(y,78),'First bloom  /  year '+str(y),6 if y<25 else 12)
for d in (106,122,136,146,156,173,182,225,245,258,265,269,273,277,280,282,284,286,288,290,292,294,296,298,300):
    scene('Years',frame(25,d),'In leaf  /  day '+str(d) if d<270 else 'Turning  /  day '+str(d),7 if d in (182,277,300) else 2)
for q in watch['samples']:
    label={'green':'High summer','late':'Late summer','turn':'Along the edges','ochre':'Losing green','held':'Before release','down':'On the grass','dry':'Four days later'}.get(q['key'],'One leaf comes down')
    scene('Close '+q['key']+' |',q['frame'],label,2 if q['key'].startswith('f') and q['key'] not in ('f00','f24') else 7)
for d in (282,288,291,294,296,298,300,302,304,306,308,310,312,314,316,318,320,322,325,330,335,341,347):
    scene('Hearth',frame(25,d),'Beneath the crown  /  day '+str(d),6 if d in (282,310,347) else 2)
for d in (301,302,304,306,308,310,312,314,316,318,320,323,326,331,338,345,355,365):
    scene('Years',frame(25,d),'At rest  /  day '+str(d) if d>323 else 'Shedding  /  day '+str(d),9 if d==365 else 2)
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
start=time.time()
for j,q in enumerate(shots):
 target=path/f'{j:03}.png'
 if target.is_file() and target.stat().st_size>1200:continue
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(q['cam']))
 fr=q['f'];s.frame_set(int(fr),subframe=fr-int(fr));s.render.filepath=str(target)
 bpy.ops.render.render(write_still=True)
 print('RENDER',j,round(time.time()-start,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)


