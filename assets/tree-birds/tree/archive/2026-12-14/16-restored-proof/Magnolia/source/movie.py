"""Cut from native Cycles views only. New frames are rendered in Blender.
Where the requested shot was already rendered larger, use that shot.
"""
import bpy,sys,time,math,json,hashlib,resource
from pathlib import Path
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
path.mkdir(parents=True,exist_ok=True)
d=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s['Edition'].startswith('Circlet')
assert json.loads((d/'continuity.json').read_text())['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
s.render.resolution_x=s.render.resolution_y=376;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_auto_tile=False;s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST';s.render.use_persistent_data=True;s.cycles.samples=2
existing={}
for group in ('field','macro','petal'):
 for _,_,cam,f,_,_,name in json.loads((d/(group+'-shots.json')).read_text()):
    assert (d/'renders'/(name+'.png')).is_file()
    existing[(cam,f)]=name
shots=[]
def see(cam,f,label,hold=2,section='young'):
    shots.append(dict(cam=cam,f=f,label=label,hold=hold,chapter=section,original=existing.get((cam,f))))
for u in [78,98,104,110,114,119,124,130,134,139,144,148,154,162,174,182]:
    see('First light • low',1144+u,'Year 2  /  day '+str(u),7 if u in [78,182] else 2)
see('Spur',1276,'A side shoot',9)
see('A leaf 04',1319,'The blade opens',9)
for f in [1326,1408,1438,1456,1461.319702,1464,1465.125,1465.32,1465.40,1465.48,1465.56,1465.65,1465.75,1465.85,1466,1466.319702,1468,1474.319702,1488,1509,1588,1610,1624,1634,1644]:
    label='The third leaf' if f<1461 else 'The stalk releases' if f<1466 else 'New scar' if f<1474 else 'The scar dries' if f<1509 else 'The winter ring' if f<1589 else 'Under new bark'
    see('Amber',f,label,8 if f in (1326,1461.319702,1466.319702,1509,1644) else 2,'seat')
see('First light • low',1509,'Winter  /  year 2',8)
for y in [2,3,4]:see('Ledger',1144+(y-2)*365+182,'Summer  /  year '+str(y),10)
for y in [6,7,8,9,10,12,14,16,19,22,25]:
    see('Heel',1144+(y-1)*365,'First fork  /  year '+str(y),8 if y in (6,14,25) else 4,'union')
for y in (6,8,10,12,14,16,19,22,25):
    see('Years',1144+(y-2)*365+78,'Flowers  /  year '+str(y),9 if y in (6,14,25) else 4,'crown')
see('Silk',458,'Mature survey  /  one bud',9,'flower')
for f in [464,467,470,473,476,479,482]:
    see('April',f,'The cup opens',8 if f in (464,482) else 3,'flower')
see('Honey',485,'Inside the flower',9,'flower')
release=json.loads((d/'flowerproof.json').read_text())['tracked']['release_frames']
for j in range(14):
    f=485+.5*j;n=sum(k>=f for k in release)
    see('April',f,'Tepals attached  /  '+str(n),5 if j in (0,4,8,12) else 2,'fall')
for u in [84,94,104]:
    see('Hearth',9539+u,'On the grass  /  day '+str(u),6,'litter')
for u in [92,106,121,137,160,182,235,256,269,283,291,298,305,311,322,342,365]:
    see('Years',9539+u,'Year 25  /  day '+str(u),8 if u in (182,291,365) else 3,'crown')
(path/'shots.json').write_text(json.dumps(shots,indent=2)+'\n')
begin=time.time()
for i,a in enumerate(shots):
    dest=path/f'{i:03}.png'
    if a['original'] or (dest.is_file() and dest.stat().st_size>1024):continue
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(a['cam']))
    f=a['f'];s.frame_set(int(f),subframe=f-int(f));s.render.filepath=str(dest)
    bpy.ops.render.render(scene=s.name,write_still=True)
    print('SHOT',i,a['cam'],a['f'],round(time.time()-begin,1),'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

