"""Cut from native Cycles views only. New frames are rendered in Blender.
Where the requested shot was already rendered larger, use that shot.
"""
import bpy,sys,time,math,json,hashlib,resource
from pathlib import Path
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
path.mkdir(parents=True,exist_ok=True)
d=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s['Edition'].startswith('Unfurl')
assert json.loads((d/'continuity.json').read_text())['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
s.render.resolution_x=s.render.resolution_y=448;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_auto_tile=False;s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST';s.render.use_persistent_data=True;s.cycles.samples=2
existing={}
for group in ('field','node','shoot','vein','down','air','journey','wood','floral'):
 for _,_,cam,f,_,_,name in json.loads((d/(group+'-shots.json')).read_text()):
    assert (d/'renders'/(name+'.png')).is_file()
    existing[(cam,f)]=name
shots=[]
def see(cam,f,label,hold=2,section='young'):
    shots.append(dict(cam=cam,f=f,label=label,hold=hold,chapter=section,original=existing.get((cam,f))))
for u in (78,105,116,124,132,141,154,170,182):
    see('First light • low',1144+u,'Year 2   /   day '+str(u),8 if u in (78,182)else 2)
for f in (1271,1273,1275,1276,1279,1281,1283):
    see('Spur',f,'First flush   /   day '+str(f-1144),8 if f in (1271,1276)else 3,'flush')
for f in (1284,1285,1286,1287,1288):
    see('Sprig',f,'New growth   /   day '+str(f-1144),8 if f==1285 else 3,'flush')
for f in (1289,1290,1292,1294,1296):
    see('Reach',f,'The blade lengthens',8 if f==1294 else 3,'flush')
for f in (1298,1303,1310,1319):
    see('Above',f,'The shoot opens',7 if f in (1298,1319) else 3,'flush')
see('Pinnate',1319,'A single leaf    /   day 175',10,'leaf')
see('Network',1319,'Along the upper face',12,'leaf')
see('Underside',1319,'The same leaf from below',11,'leaf')
see('Lightwell',1319,'The underside in light',12,'leaf')
see('Nap',1319,'Down on the margin',16,'leaf')
for f in (1334,1351,1374,1390,1406,1425,1434):
    see('Underside',f,'One leaf    /   day '+str(f-1144),8 if f in (1390,1434) else 4,'leaf')
see('Pinnate',1434,'The upper face   /   day 290',9,'leaf')
for f in (1442,1444,1446,1447,1449,1452):
    see('Passage',f,'A neighbouring leaf falls',8 if f in (1442,1447,1452) else 3,'air')
for f in [1450,1450.75,1451,1451.5,1452,1452.5,1453,1453.5,1454,1454.5,1455,1455.5,1456,1456.5,1457,1457.5,1458,1458.5,1459,1459.5,1460,1460.5,1461,1461.5,1462,1463]:
    see('Drift • station 06',f,'Back to our leaf' if f<=1450.75 else 'From branch to ground',
        9 if f in (1450,1463) else 2,'drift')
for f in (1326,1366,1397,1424,1440,1459,1465.32,1465.8,1466.0,1466.319702,1466.5,1468,1473,1481,1509):
    see('Silvery' if 1397<=f<1465 else 'Amber',f,'At another leaf base' if f<1465 else 'The stalk parts' if f<1468 else 'The closing scar',9 if f in (1326,1424,1466.319702,1473,1509)else 3,'seat')
for f in (1544,1579,1593,1602,1610):
    see('Silvery',f,'On the same twig' if f<1585 else 'Next spring',9 if f in (1544,1610)else 3,'seat')
see('First light • low',1509,'Winter   /   year 2',7,'years')
for y in [2,3,4]:see('Ledger',1144+(y-2)*365+182,'Summer   /   year '+str(y),9,'years')
for y in [7,9,10,12,14,18,22,25]:
    see('Heel',1144+(y-1)*365,'The low fork   /   year '+str(y),7 if y in (7,14,25)else 3,'fork')
    if y in (10,14,25):see('Hem',1144+(y-1)*365,'Closer   /   year '+str(y),7,'fork')
for y in (6,8,11,14,17,21,25):
    see('Years',1144+(y-2)*365+78,'Spring   /   year '+str(y),9 if y in (6,14,25)else 4,'crown')
see('Silk',458,'Winter flower bud',9,'flower')
for f in (465,470,474,478,482):
    see('April',f,'One cup opens',8 if f in (465,482)else 3,'flower')
see('Honey',485,'Inside the flower',8,'flower')
release=json.loads((d/'flowerproof.json').read_text())['tracked']['release_frames']
for f in [485,486,486.5,487,488,489,489.5,490,490.5,491]:
    n=sum(k>=f for k in release)
    see('April',f,'Tepals attached  /  '+str(n),6 if f in (485,489,491) else 2,'fall')
see('Hearth',9633,'At the base',9,'litter')
for u in [98,121,147,182,225,266,284,291,302,314,336,365]:
    see('Years',9539+u,'Year 25   /   day '+str(u),9 if u in (182,291,365) else 3,'crown')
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




