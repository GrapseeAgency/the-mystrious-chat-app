"""One guarded native beauty, or a small separately authorized final-film chunk."""
import argparse,hashlib,json,resource,sys,time
from pathlib import Path
import bpy,_cycles
PARENT='a4e63323d0e58881860d38b6d11a89f646c1f945c1e9a5aeeb465f356b1c2e86'
MASTER='9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7'
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def configure(sc,spp,beauty):
 if not _cycles.with_openimagedenoise:raise SystemExit('HELD: this exact stock binary did not advertise CPU OIDN')
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.denoising_use_gpu=False
 sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.use_denoising=True
 sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
 sc.cycles.denoising_prefilter='ACCURATE';sc.cycles.denoising_quality='BALANCED'
 sc.cycles.samples=spp;sc.cycles.use_adaptive_sampling=True
 sc.cycles.adaptive_min_samples=12;sc.cycles.adaptive_threshold=.019
 sc.cycles.use_animated_seed=False;sc.render.use_persistent_data=False
 sc.render.threads_mode='FIXED';sc.render.threads=2
 sc.render.resolution_x=432 if beauty else 360;sc.render.resolution_y=768 if beauty else 640
 sc.render.resolution_percentage=100;sc.render.film_transparent=False
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.color_depth='8';sc.render.use_file_extension=True
 if sc.render.fps!=24:raise SystemExit('Held: canonical motion clock is not 24 fps')
def exact_shots(sc):
 main=[o for o in sc.objects if o.type=='CAMERA' and o.name.startswith('CAM • Grove portrait')]
 cup=[o for o in sc.objects if o.type=='CAMERA' and o.name.startswith('CAM • Actual terminal cup')]
 if len(main)!=1 or len(cup)!=1:raise RuntimeError('authored actual Grove and cup cameras required')
 return {'whole-tree':main[0],'spring-cup':cup[0]}
def local_render(sc,cameras,job,dest):
 if dest.suffix!='.png' or dest.exists() or dest.is_symlink() or not dest.is_absolute():raise SystemExit('fresh output path required')
 sc.frame_set(job['sourceFrame']);sc.camera=cameras[job['shot']]
 name=sc.camera.name
 sc.render.filepath=str(dest);start=time.monotonic()
 if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise RuntimeError('native render did not finish')
 wall=time.monotonic()-start
 with dest.open('rb') as f:
  if f.read(8)!=b'\x89PNG\r\n\x1a\n':raise RuntimeError('native output was not PNG')
 if not 4096<dest.stat().st_size<8*1024**2:raise RuntimeError('PNG exceeds approved size or is obviously empty')
 r={**job,'camera':name,'name':dest.name,'sha256':digest(dest),'bytes':dest.stat().st_size,'raster':[sc.render.resolution_x,sc.render.resolution_y],
    'renderer':'Cycles CPU','OIDN':'CPU; RGB_ALBEDO_NORMAL','sppMax':sc.cycles.samples,'renderSeconds':round(wall,3),
    'processPeakRSSKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 print('MAGNOLIA_NATIVE_RENDER '+json.dumps(r,separators=(',',':')),flush=True)
 return r
def main():
 p=argparse.ArgumentParser();p.add_argument('op',choices=['beauty','film-chunk'])
 p.add_argument('--sha256',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
 p.add_argument('--samples',choices=[16,20],type=int,required=True)
 p.add_argument('--shot',choices=['whole-tree','spring-cup']);p.add_argument('--frame',type=int,choices=[357,473])
 p.add_argument('--manifest',type=Path);p.add_argument('--manifest-sha256');p.add_argument('--first-index',type=int);p.add_argument('--count',type=int)
 p.add_argument('--execution',choices=['MAGNOLIA_V4_ONE_BEAUTY','MAGNOLIA_V4_SEPARATELY_AUTHORIZED_FILM_CHUNK'],required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 s=bpy.context.scene;previous=Path(bpy.data.filepath).resolve()
 if digest(previous)!=a.sha256 or a.sha256 in (PARENT,MASTER) or s.get('v4_saucer_portrait')!='WIDE_AND_CUP_V4' or s.get('exactV3ParentSHA256')!=PARENT:
  raise SystemExit('Held: exact fresh V4 direct edit required, not v3 or R10')
 if a.report.exists() or not a.report.is_absolute():raise SystemExit('fresh report required')
 cameras=exact_shots(s)
 # Default inputs do not implicitly fall back to other frames/cameras.
 if a.op=='beauty':
  if a.execution!='MAGNOLIA_V4_ONE_BEAUTY' or a.shot is None or a.frame is None or a.manifest is not None or a.first_index is not None or a.count is not None:
   raise SystemExit('Held: one fully specified beauty only')
  if a.shot=='spring-cup' and a.frame!=357:raise SystemExit('Held: macro only in the exact f357 bloom')
  configure(s,a.samples,True)
  result=[local_render(s,cameras,{'sourceFrame':a.frame,'shot':a.shot},a.out)]
 else:
  if (a.execution!='MAGNOLIA_V4_SEPARATELY_AUTHORIZED_FILM_CHUNK' or not a.out.is_dir() or a.out.is_symlink() or
      a.manifest is None or a.manifest_sha256 is None or a.shot is not None or a.frame is not None or a.first_index is None or a.count is None or
      a.first_index<0 or not 1<=a.count<=6 or a.first_index+a.count>336):
   raise SystemExit('Held: exact separately approved contiguous group of no more than six samples')
  if digest(a.manifest)!=a.manifest_sha256:raise SystemExit('film map changed')
  m=json.loads(a.manifest.read_bytes())
  if m['framesPerSecond']!=16 or m['durationSeconds']!=21 or len(m['samples'])!=336:raise SystemExit('wrong film cadence')
  for j,x in enumerate(m['samples']):
   expect=1+2*j;cam='spring-cup' if 337<=expect<=385 else 'whole-tree'
   if x!={'index':j,'sourceFrame':expect,'shot':cam,'file':f'mag-{j:04}.png'}:raise SystemExit('exact canonical-to-film map changed')
  jobs=m['samples'][a.first_index:a.first_index+a.count]
  if any((a.out/j['file']).exists() or (a.out/j['file']).is_symlink() for j in jobs):raise SystemExit('no frame overwrites')
  configure(s,a.samples,False)
  result=[local_render(s,cameras,j,a.out/j['file']) for j in jobs]
 if digest(previous)!=a.sha256:raise RuntimeError('sealed native project was altered')
 with a.report.open('x') as f:json.dump({'exactEditedNativeSHA256':a.sha256,'outputs':result},f,indent=2);f.write('\n')
if __name__=='__main__':main()
