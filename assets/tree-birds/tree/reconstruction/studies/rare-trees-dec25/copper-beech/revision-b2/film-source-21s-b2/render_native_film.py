#!/usr/bin/env python3
"""Actual Copper B2 compact frames under the same native scout render overrides."""
import argparse,json,os,resource,sys,time
from pathlib import Path
import bpy,_cycles
sys.path.insert(0,str(Path(__file__).resolve().parent));from film_common import *
p=argparse.ArgumentParser();p.add_argument('--acceptance-sha256',required=True)
p.add_argument('--start',type=int,required=True);p.add_argument('--count',type=int,required=True)
p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
p.add_argument('--execution',choices=['COPPER_B2_COMPACT_21S_NATIVE_CHUNK'],required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);t0=time.monotonic();source=Path(__file__).resolve();root=source.parents[1]
scene,scout,receipt,raster=check_inputs(root,source)
check_acceptance(root,a.acceptance_sha256,hash_file(source))
b=Path(bpy.data.filepath);s=bpy.context.scene
require(bpy.app.version[:3]==(4,3,2) and _cycles.with_openimagedenoise and b==scene and hash_file(b)==COMPACT,'exact stock compact scene required')
require(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'self-contained native scene')
require(s.camera.name=='Main lifecycle portrait' and s.frame_start==1 and s.frame_end==672 and s.render.fps==24 and s.render.fps_base==1.,'exact original camera/clock')
# Assert saved native author settings rather than change them independently.
require(s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.render.image_settings.file_format=='PNG'
    and s.render.image_settings.color_mode=='RGB' and s.render.image_settings.color_depth=='8' and not s.render.film_transparent,'saved scout native CPU RGB scene mismatches')
require(a.output==root/'film-21s-b2'/'frames' and a.report.parent==a.output.parent and a.output.is_dir() and not a.output.is_symlink(),'exact fresh output location')
require(not a.report.exists() and not a.report.is_symlink() and 1<=a.count<=6 and 0<=a.start<=a.start+a.count-1<N and EVIDENCE_INDEX not in range(a.start,a.start+a.count),'fresh bounded chunk, never repeat accepted f470')
def filebase(i):return a.output/f'native-{i:04}'
for i in range(a.start,a.start+a.count):
 for suffix in ('.png','.json'):
  q=filebase(i).with_suffix(suffix);require(not q.exists() and not q.is_symlink(),'previous sample preserved')
tmp=Path(os.environ['TMPDIR']);require(tmp.parent.parent==a.output.parent and tmp.is_dir(),'private exact native scratch')
rows=[]
for i in range(a.start,a.start+a.count):
 start=time.monotonic();f=frame(i)
 s.frame_set(f)
 # Exact same overrides, and only these overrides, as actual f470 scout.
 s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100
 s.render.use_stamp=False;s.render.threads_mode='FIXED';s.render.threads=2
 s.cycles.samples=16;s.cycles.denoising_use_gpu=False;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 raw=tmp/f'native-{i:04}.png';require(not raw.exists(),'fresh private raw path')
 s.render.filepath=str(raw);bpy.ops.render.render(write_still=True)
 data=raw.read_bytes();img,idat,raster=png_clean(data);dst=filebase(i).with_suffix('.png')
 rec={'index':i,'sourceFrame':f,'role':'accepted-film-sample','sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'approvedFoliageScoutSHA256':SCOUT_PNG,
      'artAcceptanceSHA256':a.acceptance_sha256,'resolution':[W,H],'samples':16,'renderer':'Cycles CPU OIDN','actualNativeRender':True,
      'renderedInThisStagingOperation':True,'rawNativePNG_SHA256':sha(data),'sanitizedPNG_SHA256':sha(img),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,
      'renderSeconds':round(time.monotonic()-start,3)}
 with dst.open('xb') as h:h.write(img)
 verify_native_receipt(rec,i,dst);json_new(filebase(i).with_suffix('.json'),rec);rows.append(rec)
 print('COPPER_B2_NATIVE_SAMPLE '+json.dumps(rec,sort_keys=True),flush=True)
require(hash_file(b)==COMPACT,'accepted compact source changed')
json_new(a.report,{'sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'artAcceptanceSHA256':a.acceptance_sha256,'samples':rows,
 'wallSeconds':round(time.monotonic()-t0,3),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
