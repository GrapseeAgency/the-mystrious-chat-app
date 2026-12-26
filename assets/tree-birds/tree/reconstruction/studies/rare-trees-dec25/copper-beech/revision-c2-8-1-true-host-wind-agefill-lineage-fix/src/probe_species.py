#!/usr/bin/env python3
"""One reopen with native evaluated contacts/optics, or one bounded native proof image."""
import argparse,hashlib,json,math,resource,struct,sys,time,zlib
from pathlib import Path
import bpy,_cycles
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plant_model import SPECS
p=argparse.ArgumentParser()
p.add_argument('kind',choices=['beauty'])
p.add_argument('--species',choices=tuple(SPECS),required=True)
p.add_argument('--sha256',required=True)
p.add_argument('--report',type=Path,required=True)
p.add_argument('--out',type=Path)
p.add_argument('--frame',type=int);p.add_argument('--shot',choices=['whole','anatomy','root','fork'])
p.add_argument('--execution',choices=['BOUNDED_RARE_TREE_CROWN_B_ONE_BEAUTY'],required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]); t0=time.monotonic()
assert bpy.app.version[:3]==(4,3,2) and _cycles.with_openimagedenoise
d=Path(__file__).resolve().parents[1]; s=bpy.context.scene
assert d.name=='revision-c2-8-1-true-host-wind-agefill-lineage-fix' and d.parent.name==a.species and s['taxon']==SPECS[a.species]['taxon']
assert a.report.parent==d/'deliver' and not a.report.exists() and not a.report.is_symlink()
def digest(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=Path(bpy.data.filepath)
assert b.parent==d/'deliver' and b.suffix=='.blend' and digest(b)==a.sha256
assert not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images)
assert s.camera.name=='Main lifecycle portrait' and s.frame_start==1 and s.frame_end==672
re={'kind':a.kind,'sourceSHA256':a.sha256,'sourceBytes':b.stat().st_size,'specimen':s['taxon'],'blender':bpy.app.version_string}
bee=a.species=='copper-beech'
assert a.out and a.out.parent==d/'deliver' and not a.out.exists() and not a.out.is_symlink() and a.out.suffix=='.png'
assert a.shot and a.frame in ((3,132,282,347,412,470,582,651) if not bee else (3,132,282,365,470,551,582,651))
if a.shot=='anatomy':
 assert a.frame==(365 if bee else 347);s.camera=bpy.data.objects['Ancillary close lens, not part of main film'];s.camera.data.dof.aperture_fstop=9.
if a.shot in ('root','fork'):
 assert a.frame==282;s.camera=bpy.data.objects['C2 root plate close' if a.shot=='root' else 'C2 shared fork close']
s.frame_set(a.frame)
s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100
s.render.use_stamp=False;s.render.threads_mode='FIXED';s.render.threads=2
s.cycles.samples=16;s.cycles.denoising_use_gpu=False;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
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
