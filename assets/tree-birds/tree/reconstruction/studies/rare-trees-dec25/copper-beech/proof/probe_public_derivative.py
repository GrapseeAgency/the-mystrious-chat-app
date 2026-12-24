#!/usr/bin/env python3
"""One reopen with native evaluated contacts/optics, or one bounded native proof image."""
import argparse,hashlib,json,math,resource,struct,sys,time,zlib
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from plant_model import SPECS
p=argparse.ArgumentParser()
p.add_argument('kind',choices=['inspect','beauty'])
p.add_argument('--species',choices=tuple(SPECS),required=True)
p.add_argument('--sha256',required=True)
p.add_argument('--report',type=Path,required=True)
p.add_argument('--out',type=Path)
p.add_argument('--frame',type=int);p.add_argument('--shot',choices=['whole','anatomy'])
p.add_argument('--execution',choices=['BOUNDED_RARE_TREE_PUBLIC_DERIVATIVE_READBACK'],required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]); t0=time.monotonic()
assert bpy.app.version[:3]==(4,3,2)
d=Path(__file__).resolve().parents[1]; s=bpy.context.scene
assert d.name==a.species and s['taxon']==SPECS[a.species]['taxon']
assert a.report.parent==d/'sanitized-v1' and not a.report.exists() and not a.report.is_symlink()
def digest(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=Path(bpy.data.filepath)
assert b.parent==d/'sanitized-v1' and b.suffix=='.blend' and digest(b)==a.sha256
assert not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images)
assert s.camera.name=='Main lifecycle portrait' and s.frame_start==1 and s.frame_end==672
re={'kind':a.kind,'sourceSHA256':a.sha256,'sourceBytes':b.stat().st_size,'specimen':s['taxon'],'blender':bpy.app.version_string}
bee=a.species=='copper-beech'
if a.kind=='inspect':
 assert not any(x is not None for x in (a.out,a.frame,a.shot))
 days=(3,38,81,132,194,282,291,347 if not bee else 365,412,470,551,582,651,672)
 probes=[]
 for f in days:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  root=bpy.data.objects['Rooted perennial skeleton; connected collar overlaps'].evaluated_get(dg)
  assert root.data.vertices and root.data.polygons
  zb=[v.co.z for v in root.data.vertices];bb=[world_to_camera_view(s,s.camera,root.matrix_world@Vector(v)) for v in root.bound_box]
  # Count actually evaluated native instance locations, not merely rows or planned clocks.
  groups={}
  for obj in dg.object_instances:
   if not obj.is_instance or obj.parent is None:continue
   n=obj.parent.original.name
   if not n.startswith('Attachment cloud • '):continue
   if min(abs(v) for v in obj.matrix_world.to_scale())<1e-5:continue
   k=n.split(' • ',1)[1]
   t=groups.setdefault(k,{'count':0,'maxHeightM':-999.,'minHeightM':999.})
   z=obj.matrix_world.translation.z;t['count']+=1;t['maxHeightM']=max(t['maxHeightM'],z);t['minHeightM']=min(t['minHeightM'],z)
  row={'frame':f,'nativeWoodVertices':len(root.data.vertices),'nativeWoodPolygons':len(root.data.polygons),'minimumZ':min(zb),'maximumZ':max(zb),
       'evaluatedOrganInstances':groups,'cameraM':list(s.camera.location),'dollyFocalDistanceM':s.camera.data.dof.focus_distance,
       'boundBoxConservativeNDC':[min(p.x for p in bb),max(p.x for p in bb),min(p.y for p in bb),max(p.y for p in bb)]}
  probes.append(row);print('RARE_TREE_NATIVE_ROSTER '+json.dumps({**row,'evaluatedOrganInstances':{k:v['count'] for k,v in groups.items()}},sort_keys=True),flush=True)
 at={t['frame']:t for t in probes}
 v=[at[f]['maximumZ'] for f in (3,38,81,132,194,282)]
 assert all(w>x for x,w in zip(v,v[1:])) and v[-1]>(20 if bee else 4.) and .045<v[0]<.3
 assert at[3]['evaluatedOrganInstances'].get('nursery leaf',{}).get('count',0)>0
 assert at[470]['evaluatedOrganInstances'].get(('adult spray 1' if bee else 'adult leaf 1'),{}).get('count',0)>0
 if not bee:
  assert sum(v['count'] for k,v in at[347]['evaluatedOrganInstances'].items() if k.startswith('flower cluster'))>500
  assert not any(k.startswith('adult leaf') for k in at[347]['evaluatedOrganInstances'])
  assert not any(k.startswith(('adult leaf','flower cluster')) for k in at[651]['evaluatedOrganInstances'])
 else:
  assert at[365]['evaluatedOrganInstances']['male catkins']['count']>15
  assert at[551]['evaluatedOrganInstances']['four-valved nut cupule']['count']>15
  assert sum(v['count'] for k,v in at[651]['evaluatedOrganInstances'].items() if k.startswith('adult spray'))<500
 re['nativePoseRoster']=probes
else:
 assert a.out and a.out.parent==d/'sanitized-v1' and not a.out.exists() and not a.out.is_symlink() and a.out.suffix=='.png'
 assert a.shot and a.frame in ((3,132,282,347,412,470,582,651) if not bee else (3,132,282,365,470,551,582,651))
 if a.shot=='anatomy':
  assert a.frame==(365 if bee else 347);s.camera=bpy.data.objects['Ancillary close lens, not part of main film'];s.camera.data.dof.aperture_fstop=9.
 s.frame_set(a.frame)
 s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100
 s.render.use_stamp=False;s.render.threads_mode='FIXED';s.render.threads=2
 s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 s.render.filepath=str(a.out)+'.internal'
 bpy.ops.render.render(write_still=True)
 internal=Path(str(a.out)+'.internal.png');raw=internal.read_bytes();assert len(raw)<8*1024**2
 # Critical PNG chunks only. Exact original filtered distinct render IDAT is kept.
 sig=b'\x89PNG\r\n\x1a\n';assert raw.startswith(sig)
 pos=8;safe=bytearray(sig);idat=bytearray()
 while pos<len(raw):
  n=struct.unpack_from('>I',raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+n
  assert end<=len(raw) and zlib.crc32(raw[pos+4:end-4])==struct.unpack_from('>I',raw,end-4)[0]
  if pos==8:assert kind==b'IHDR' and struct.unpack_from('>IIBBBBB',raw,pos+8)==(360,640,8,2,0,0,0)
  if kind in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[pos:end])
  if kind==b'IDAT':idat.extend(raw[pos+8:end-4])
  pos=end
  if kind==b'IEND':break
 assert pos==len(raw) and len(zlib.decompress(idat))==640*(1+3*360)
 with a.out.open('xb') as h:h.write(safe)
 internal.unlink()
 re.update({'renderedFrame':a.frame,'resolution':[360,640],'shot':a.shot,'pngSHA256':digest(a.out),
            'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':hashlib.sha256(idat).hexdigest(),'samples':16,
            'renderEngine':'Cycles CPU OIDN'})
assert digest(b)==a.sha256
re['wallSeconds']=round(time.monotonic()-t0,3);re['processRssPeakKiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
with a.report.open('x') as h:json.dump(re,h,sort_keys=True,indent=2)
