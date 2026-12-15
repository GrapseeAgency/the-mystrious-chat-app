"""Cut from native Cycles views only. New frames are rendered in Blender.
Where the requested shot was already rendered larger, use that shot.
"""
import bpy,sys,time,math,json,hashlib,resource
from pathlib import Path
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
path.mkdir(parents=True,exist_ok=True)
d=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s['Edition'].startswith('Silk')
assert json.loads((d/'continuity.json').read_text())['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
s.render.resolution_x=s.render.resolution_y=448;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_auto_tile=False;s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST';s.render.use_persistent_data=True;s.cycles.samples=3
existing={}
for group in ('spring','vein','join','loupe','air','bud','wood','tip','field','crown'):
 for _,_,cam,f,_,_,name in json.loads((d/(group+'-shots.json')).read_text()):
    assert (d/'renders'/(name+'.png')).is_file()
    existing[(cam,f)]=name
shots=[]
def see(cam,f,label,hold=2,section='young'):
    shots.append(dict(cam=cam,f=f,label=label,hold=hold,chapter=section,original=existing.get((cam,f))))
for f in (1271,1272,1273,1274,1275,1276,1277,1279,1281,1283):
    see('Spur',f,'Through the scales   /   year 2',6 if f==1271 else 1,'bud')
for f in (1284,1285,1286,1287,1288):
    see('Sprig',f,'A leaf begins',4 if f==1285 else 1,'shoot')
for f in (1289,1290,1291,1292,1293,1294,1295,1296,1297,1298,1300,1303,1306):
    see('Reach',f,'Growing out from the shoot',5 if f==1294 else 1,'shoot')
see('Above',1319,'New summer leaves',7,'shoot')
for cam,label in [('Pinnate','One leaf from above'),('Network','Along the veins'),('Underside','The same leaf from below'),('Lightwell','Where the ribs meet'),('Yoke','Across the midrib'),('Bridle','Back to the stalk')]:
    see(cam,1319,label,10,'veins')
for fr in [1360,1374,1386,1392,1398,1404,1408,1410,1412,1414,1416,1418,1420,1422,1424,1426,1428,1430,1432,1434]:
    see('Underside',fr,'Late summer to copper',7 if fr==1434 else 1,'turn')
see('Pinnate',1434,'Day 290   /   upper face',9,'turn')
for i in range(27):
    fr=1450+.5*i;f=int(fr)if fr.is_integer()else fr
    see('Drift • station 06',f,'From branch to ground',7 if i in [0,26] else 1,'air')
for f in (1326,1424,1465.8,1466.1,1466.319702,1466.5,1473,1509,1610):
    see('Silvery'if f in (1424,1610)else 'Amber',f,'One nearby bud' if f<=1424 else 'The leaf scar'if f<=1473 else 'Another season',6 if f in (1326,1424,1473,1509,1610)else 2,'scar')
for y in (2,3,4):see('Ledger',1144+(y-2)*365+182,'Summer   /   year '+str(y),6,'sapling')
for y in (7,10,14,17,21,25):see('Heel',1144+(y-1)*365,'One low fork   /   year '+str(y),7 if y in (7,14,25)else 2,'fork')
for y in (6,10,14,20,25):see('Years',1144+(y-2)*365+78,'Spring   /   year '+str(y),6 if y in (6,14,25)else 2,'adult')
see('Silk',458,'A winter flower bud',6,'cup')
for f in (466,469,472,475,478,480,482,484,485,486,487,488,489,490,491):
    see('April',f,'The flower opens'if f<=484 else 'The tepals fall',7 if f==482 else 1,'cup')
see('Years',9721,'Summer   /   year 25',8,'maturity')
see('Bower',9721,'A different leaf in the crown',8,'maturity')
see('Ripple',9721,'At the same kind of joint',8,'maturity')
for f in (9795,9808,9818,9826,9830,9833,9834,9836,9838,9839,9840,9842,9845,9847,9850):
    see('Bower',f,'Autumn in the crown' if f<9834 else 'The neighbours part',5 if f in (9795,9830,9850)else 1,'maturity')
for f in (9850,9904):see('Years',f,'Late in year 25'if f<9904 else 'Winter branches',8 if f in (9830,9904)else 3,'maturity')
assert len(set((q['cam'],q['f'])for q in shots))==len(shots)
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
begin=time.time()
for i,a in enumerate(shots):
    dest=path/f'{i:03}.png'
    if a['original'] or (dest.is_file() and dest.stat().st_size>1024):continue
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(a['cam']))
    f=a['f'];s.frame_set(int(f),subframe=f-int(f));s.render.filepath=str(dest)
    bpy.ops.render.render(scene=s.name,write_still=True)
    print('SHOT',i,a['cam'],a['f'],round(time.time()-begin,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)






