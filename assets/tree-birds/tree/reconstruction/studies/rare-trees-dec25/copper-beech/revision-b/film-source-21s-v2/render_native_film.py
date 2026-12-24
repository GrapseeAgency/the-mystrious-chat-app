#!/usr/bin/env python3
"""Render a separately authorized tiny native sample group from an exact public derivative."""
import argparse,json,os,resource,sys,time
from pathlib import Path
import bpy,_cycles
sys.path.insert(0,str(Path(__file__).resolve().parent))
from film_common import *
p=argparse.ArgumentParser()
p.add_argument('--species',choices=tuple(SCENES),required=True);p.add_argument('--acceptance-sha256',required=True);p.add_argument('--start',type=int,required=True);p.add_argument('--count',type=int,required=True)
p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
p.add_argument('--execution',choices=['RARE_TREE_CROWN_B_21S_NATIVE_CHUNK'],required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);t0=time.monotonic()
root=Path(__file__).resolve().parents[1];context,scene=checked_acceptance(root,a.acceptance_sha256)
b=Path(bpy.data.filepath);s=bpy.context.scene
require(bpy.app.version[:3]==(4,3,2) and _cycles.with_openimagedenoise,'exact stock 4.3.2 CPU denoising not present')
require(b==scene and b.stat().st_size==context['sceneBytes'] and hash_file(b)==context['sceneSHA256'],'exact immutable portable scene required')
require(root.name=='revision-b' and root.parent.name==a.species and not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'portable self-contained scene required')
require(s.camera.name=='Main lifecycle portrait' and s.frame_start==1 and s.frame_end==672 and s.render.fps==24 and s.render.fps_base==1.,'original lifecycle clock/camera mismatch')
require(a.output==root/'film-21s-v2'/'frames' and a.report.parent==a.output.parent and a.output.is_dir() and not a.output.is_symlink(),'dedicated frame location required')
require(not a.report.exists() and not a.report.is_symlink() and 1<=a.count<=4 and 0<=a.start<=a.start+a.count-1<N,'fresh bounded chunk only')
filebase=lambda i:a.output/f'native-{i:04}'
for i in range(a.start,a.start+a.count):
 for suffix in ('.png','.json'):
  q=filebase(i).with_suffix(suffix);require(not q.exists() and not q.is_symlink(),'no previously written frame or receipt may be changed')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.denoising_use_gpu=False
s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_quality='BALANCED'
s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
s.render.use_stamp=False;s.render.threads_mode='FIXED';s.render.threads=2
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.film_transparent=False
# Raw PNG is only written inside the per-operation isolated scratch directory
# created by the existing no-network bounded wrapper, never in the review export.
temp=Path(os.environ['TMPDIR'])
require(temp.parent.parent==a.output.parent and temp.is_dir(),'exact private slot for raw native chunks required')
rows=[]
for i in range(a.start,a.start+a.count):
 start=time.monotonic();f=frame(i);s.frame_set(f)
 raw=temp/f'native-{i:04}.png';require(not raw.exists(),'fresh private raw PNG required')
 s.render.filepath=str(raw);bpy.ops.render.render(write_still=True)
 data=raw.read_bytes();png,idat,raster=png_clean(data);dst=filebase(i).with_suffix('.png')
 rec={'index':i,'sourceFrame':f,'artAcceptanceSHA256':a.acceptance_sha256,'sourceSHA256':context['sceneSHA256'],'resolution':[W,H],'samples':16,'renderer':'Cycles CPU OIDN',
      'actualNativeRender':True,'rawNativePNG_SHA256':sha(data),'sanitizedPNG_SHA256':sha(png),'exactIDAT_SHA256':idat,
      'filteredRasterSHA256':raster,'renderSeconds':round(time.monotonic()-start,3)}
 with dst.open('xb') as h:h.write(png)
 verify_native_receipt(rec,context,i,dst)
 json_new(filebase(i).with_suffix('.json'),rec);rows.append(rec)
 print('NATIVE_RARE_TREE_SAMPLE '+json.dumps(rec,sort_keys=True),flush=True)
require(hash_file(b)==context['sceneSHA256'],'scene changed during actual render')
json_new(a.report,{'species':a.species,'sourceSHA256':context['sceneSHA256'],'artAcceptanceSHA256':a.acceptance_sha256,'samples':rows,'wallSeconds':round(time.monotonic()-t0,3),
                  'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
