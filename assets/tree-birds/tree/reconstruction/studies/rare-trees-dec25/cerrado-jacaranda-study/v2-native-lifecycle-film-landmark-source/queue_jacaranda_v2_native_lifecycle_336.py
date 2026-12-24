"""Exact native 336 source-sample Jacaranda film. Root assigns each bounded native slot; no autonomous batch loop."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,subprocess,time,re,zlib,os
from PIL import Image,ImageOps
B=Path(__file__).resolve().parent;BASE=B.parent.parent
P=B/'jacaranda-v2-native-lifecycle-336-plan.json'
R=B/'render_jacaranda_v2_native_film_slice.py'
G=BASE/'no_network_official_blender_432_exec.py'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
 with Path(p).open('x')as f:f.write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def fsha(b):return hashlib.sha256(b).hexdigest()
def expected_map():
 m=[1+(2*i*839+335)//670 for i in range(336)]
 # Minimal actual landmark-constrained correction: five indices differ
 # by exactly one source frame; every interval remains two or three.
 for i,f in {11:27,12:30,13:32,204:510,310:774}.items():m[i-1]=f
 return m

private=re.compile(rb'(?:/(?:workspace|home|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
signature=bytes.fromhex('89504e470d0a1a0a')
def chunks(b):
 assert b.startswith(signature);i=8;result=[]
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];k=b[i+4:i+8];v=b[i+8:i+8+n];j=i+12+n
  assert j<=len(b) and zlib.crc32(k+v)&0xffffffff==struct.unpack_from('>I',b,i+8+n)[0]
  result.append((k,v,b[i:j]));i=j
 assert i==len(b) and result[0][0]==b'IHDR'and result[-1][0]==b'IEND'
 return result
critical={b'IHDR',b'IDAT',b'IEND'}
allowed_ancillary={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME',b'pHYs',b'oFFs'}
def exact_metadata_cleaning(a):
 assert all(k in critical|allowed_ancillary for k,v,raw in a)
 kept=[row for row in a if row[0]in critical];removed=[row[2]for row in a if row[0]not in critical]
 assert len(removed)>0 and kept[0][0]==b'IHDR'and kept[-1][0]==b'IEND'
 assert struct.unpack('>IIBBBBB',kept[0][1])==(360,612,8,2,0,0,0)
 return kept,b''.join(removed)
def pixels(p,strict=False):
 with Image.open(p)as im:
  ori=im.getexif().get(274,1);assert ori==1
  if strict:assert not im.getexif()and not im.text
  assert im.mode=='RGB' and im.size==(360,612);im.load()
  x=ImageOps.exif_transpose(im);assert x.mode=='RGB' and x.size==(360,612)
  y=im.tobytes();assert y==x.tobytes();return y
def idat(cs):return fsha(b''.join(v for k,v,raw in cs if k==b'IDAT'))
cmd=argparse.ArgumentParser();cmd.add_argument('mode',choices=('describe','seed-scout','render','assemble'))
cmd.add_argument('--plan-sha256',required=True);cmd.add_argument('--start',type=int);cmd.add_argument('--count',type=int);args=cmd.parse_args()
assert sha(P)==args.plan_sha256
p=read(P);z=p['source'];st=p['film'];m=p['sampled_native_source_frame_map']
assert m==expected_map()and m[0]==1 and m[-1]==840 and len(set(m))==336
assert all(y-x in(2,3)for x,y in zip(m,m[1:]))and (st['width'],st['height'],st['samples'],st['fps'])==(360,612,16,16)
assert sha(R)==p['native_renderer_sha256']and sha(G)==p['no_network_guard_sha256']
official=Path(p['official_runtime']['binary_path'])
assert not official.is_symlink()and sha(official)==p['official_runtime']['binary_sha256']
for rel,digest in p['official_runtime']['pinned_oidn_libraries'].items():
 f=official.parent/rel;assert not f.is_symlink()and sha(f)==digest
root=B.parent/'v2-clean-native-source';master=root/z['master_name'];author=master.with_suffix('.author.json')
proof=root/'neutral-factory-ui-identity-proof.json';reopen=root/'independent-stock-reopen-v1'/'native-reopen.json';taper=root/'independent-stock-reopen-v1'/'actual-live-taper-and-bed.json'
for f,k in [(master,'master_sha256'),(author,'author_receipt_sha256'),(proof,'identity_byte_proof_sha256'),(reopen,'native_reopen_sha256'),(taper,'taper_and_bed_reopen_sha256')]:
 assert f.is_file()and not f.is_symlink()and sha(f)==z[k]
a=read(author);n=read(proof);v=read(reopen);t=read(taper)
assert n['matching_source_and_clean_bytes']is True and n['actual_private_browser_path_count']==0
assert z['master_sha256']==a['sha256']==n['clean_master_sha256']==n['original_exact_authored_master_sha256']==v['native_master_sha256']==t['master_sha256']
assert a['species']==v['scientific_basis']==z['species'] and 'Provisional' in a['status']
assert v['geometry_witnesses']['510']['organs']['flowers']['visible_geometry_count']>100
assert t['actual_evaluated_native_dates']['30']['trunk_base_max_actual_ring_diameter_mm']<15 and t['original_rectangular_ground_elements_hidden']is True
assert a['full_profile_camera']==z['full_profile_camera']
scroot=B.parent/'v2-official-scout-source'/'one-native-scout-attempt1'
sc=scroot/'publish-strict-critical-only-scout';gate=p['accepted_scout']
assert sha(scroot/'scout-receipt.json')==gate['native_scout_receipt_sha256']
assert sha(sc/'strict-critical-only-native-scout-proof.json')==gate['strict_scout_pixel_proof_sha256']
sr=read(scroot/'scout-receipt.json');sp=read(sc/'strict-critical-only-native-scout-proof.json')
assert sr['master_sha256']==sp['source_master_sha256']==z['master_sha256']
assert sr['native_reopen_sha256']==z['native_reopen_sha256']and sr['taper_and_bed_reopen_sha256']==z['taper_and_bed_reopen_sha256']
assert sr['plan_sha256']==gate['scout_plan_sha256'] and sp['strict_chunk_whitelist']==['IHDR','IDAT','IEND'] and sp['all_ancillary_metadata_removed']is True
for row in sp['frames']:
 n=row['shot'];img=sc/(n+'.png');side=scroot/'frames'/(n+'.json')
 assert sha(img)==row['strict_png_sha256'] and sha(side)==row['raw_native_receipt_sha256']
 assert row['decoded_RGB_byte_equal']is True and row['oriented_RGB_byte_equal']is True and row['remaining_metadata_chunks']==0
 assert all(k in critical for k,v,raw in chunks(img.read_bytes()))and fsha(pixels(img,strict=True))==row['decoded_RGB_sha256']
 x=read(side)
 assert x['samples']==st['samples']and x['dimensions']==[st['width'],st['height']]and x['native_camera']==z['full_profile_camera']
 assert x['native_denoiser_name']=='OPENIMAGEDENOISE'and x['native_seed']==579 and x['master_sha256']==z['master_sha256']
 assert x['native_source_frame']=={'young':30,'bloom':510,'late-rest':774}[n] and m.index(x['native_source_frame'])+1=={'young':12,'bloom':204,'late-rest':310}[n]
 assert x['mode']=='scout' and x['exact_actual_native_pose']is True and x['synthetic_interpolation']is False and x['static_filler_inserted']is False and x['scene_edited_or_resaved']is False
 assert x['native_reopen_sha256']==z['native_reopen_sha256'] and x['taper_and_bed_reopen_sha256']==z['taper_and_bed_reopen_sha256']
 assert x['author_receipt_sha256']==z['author_receipt_sha256'] and x['identity_byte_proof_sha256']==z['identity_byte_proof_sha256']
 assert x['stock_blender'].startswith('4.3.2')and x['official_binary_sha256']==p['official_runtime']['binary_sha256']and x['plan_sha256']==gate['scout_plan_sha256']
 assert x['png_sha256']==row['raw_native_png_sha256']
scout_index={12:'young',204:'bloom',310:'late-rest'}
scout_proof_rows={row['shot']:row for row in sp['frames']}
assert set(scout_proof_rows)=={'young','bloom','late-rest'}

film=B/'native-336-source-samples';frames=film/'frames'
def assert_receipt(row,x,i,f):
 assert row['output_index']==x['film_output_frame_index']==i and row['native_source_frame']==x['native_source_frame']==f
 assert x['master_sha256']==z['master_sha256'] and x['native_reopen_sha256']==z['native_reopen_sha256']and x['taper_and_bed_reopen_sha256']==z['taper_and_bed_reopen_sha256']
 assert x['author_receipt_sha256']==z['author_receipt_sha256']and x['identity_byte_proof_sha256']==z['identity_byte_proof_sha256']
 assert x['native_camera']==z['full_profile_camera']and x['samples']==16 and x['dimensions']==[360,612] and x['renderer']=='Cycles'
 assert x['native_denoiser_name']=='OPENIMAGEDENOISE'and x['native_seed']==579 and x['mode']=='film'
 assert x['stock_blender'].startswith('4.3.2')and x['official_binary_sha256']==p['official_runtime']['binary_sha256']
 assert x['exact_actual_native_pose']is True and x['synthetic_interpolation']is False and x['static_filler_inserted']is False and x['scene_edited_or_resaved']is False
 assert x['plan_sha256']==args.plan_sha256
def verify_frame(i):
 f=m[i-1];name='frame-%04d'%i;png=frames/(name+'.png');j=frames/(name+'.json')
 row=read(j)
 if i in scout_index:
  n=scout_index[i];assert row['origin']=='accepted_native_scout' and row['scout_shot']==n and row['output_index']==i and row['native_source_frame']==f
  srow=scout_proof_rows[n];img=sc/(n+'.png');native_side=scroot/'frames'/(n+'.json');raw=scroot/'frames'/(n+'.png');x=read(native_side)
  assert private.search(j.read_bytes())is None and private.search(native_side.read_bytes())is None
  assert x['native_source_frame']==f and x['mode']=='scout' and x['plan_sha256']==gate['scout_plan_sha256']
  assert row['native_receipt_sha256']==sha(native_side)==srow['raw_native_receipt_sha256']
  assert row['raw_png_sha256']==sha(raw)==x['png_sha256']==srow['raw_native_png_sha256']
  assert sha(png)==sha(img)==row['clean_png_sha256']==srow['strict_png_sha256'] and png.stat().st_size==row['clean_png_bytes']
  a=chunks(raw.read_bytes());kept,removed=exact_metadata_cleaning(a);clean=chunks(png.read_bytes())
  assert clean==kept and idat(a)==idat(clean)==row['IDAT_payload_sha256']==srow['IDAT_payload_sha256']
  assert fsha(removed)==row['removed_ancillary_concat_sha256']==srow['removed_ancillary_concat_sha256']
  assert all(k in critical for k,v,raw in clean)and pixels(raw)==pixels(png,strict=True)and fsha(pixels(png,strict=True))==row['decoded_RGB_pixel_sha256']==srow['decoded_RGB_sha256']
  return row
 assert row['origin']=='new_native_film_render'
 rel=Path(row['raw_native_relative_path']);assert not rel.is_absolute()and '..'not in rel.parts
 raw=film/rel;assert raw.parent.name=='frames'and raw.name==name+'.png'
 native_side=raw.with_suffix('.json');x=read(native_side)
 assert_receipt(row,x,i,f)
 assert private.search(j.read_bytes())is None and private.search(native_side.read_bytes())is None
 assert sha(raw)==x['png_sha256']==row['raw_png_sha256']and raw.stat().st_size==x['png_bytes']
 assert sha(native_side)==row['native_receipt_sha256']and sha(png)==row['clean_png_sha256'] and png.stat().st_size==row['clean_png_bytes']
 a=chunks(raw.read_bytes());kept,removed=exact_metadata_cleaning(a);clean=chunks(png.read_bytes())
 assert clean==kept and idat(a)==idat(clean)==row['IDAT_payload_sha256'] and fsha(removed)==row['removed_ancillary_concat_sha256']
 assert all(k in critical for k,v,raw in clean)and pixels(raw)==pixels(png,strict=True)and fsha(pixels(png,strict=True))==row['decoded_RGB_pixel_sha256']
 return row
if args.mode=='describe':
 print(json.dumps(p,ensure_ascii=False,indent=2));raise SystemExit(0)
if args.mode=='seed-scout':
 assert args.start is None and args.count is None
 assert not film.is_symlink();film.mkdir(mode=0o700,exist_ok=True)
 assert not frames.is_symlink();frames.mkdir(mode=0o700,exist_ok=True)
 seedproof=film/'actual-native-scout-reuse-receipt.json';assert not seedproof.exists()
 for i,n in sorted(scout_index.items()):
  img=frames/('frame-%04d.png'%i);assert not img.exists()and not img.with_suffix('.json').exists()
 rows=[]
 for i,n in sorted(scout_index.items()):
  img=frames/('frame-%04d.png'%i);s=scout_proof_rows[n]
  os.link(sc/(n+'.png'),img);assert sha(img)==s['strict_png_sha256']
  row=dict(origin='accepted_native_scout',scout_shot=n,output_index=i,native_source_frame=m[i-1],
   raw_png_sha256=s['raw_native_png_sha256'],native_receipt_sha256=s['raw_native_receipt_sha256'],clean_png_sha256=s['strict_png_sha256'],clean_png_bytes=img.stat().st_size,
   removed_ancillary_concat_sha256=s['removed_ancillary_concat_sha256'],IDAT_payload_sha256=s['IDAT_payload_sha256'],decoded_RGB_pixel_sha256=s['decoded_RGB_sha256'],actual_pixel_and_orientation_exact_after_all_ancillary_removal=True)
  write(img.with_suffix('.json'),row);rows.append(verify_frame(i))
 write(seedproof,dict(plan_sha256=args.plan_sha256,source_master_sha256=z['master_sha256'],actual_native_scout_reuse_count=3,actual_native_scout_frames=rows,no_new_native_execution=True,scope='Three independently existing exact native scout frames already match these actual timeline slots and accepted material/camera/render settings. Original scout receipts stay unchanged, no relabeling, same source frame and exact strict PNG pixels.'))
 print('EXACT THREE NATIVE SCOUT FRAMES REUSED OFF-LANE',sha(seedproof),flush=True)
 raise SystemExit(0)
if args.mode=='assemble':
 assert args.start is None and args.count is None
 assert film.is_dir()and frames.is_dir()
 rows=[verify_frame(i)for i in range(1,337)]
 assert len(rows)==336 and len({r['native_source_frame']for r in rows})==336 and sum(r['origin']=='accepted_native_scout'for r in rows)==3
 vid=film/'Cerrado-Jacaranda-Provisional-Native-Lifecycle-V2.mp4';meta=film/'film-receipt.json'
 assert not vid.exists() and not meta.exists()
 subprocess.run(['/usr/bin/ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-framerate','16','-start_number','1','-i',str(frames/'frame-%04d.png'),'-frames:v','336','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','-map_metadata','-1','-map_chapters','-1','-an',str(vid)],check=True,timeout=240)
 info=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-count_frames','-show_format','-show_streams','-of','json',str(vid)],text=True,timeout=60))
 assert len(info['streams'])==1
 s=info['streams'][0];assert s['codec_name']=='h264'and s['width']==360 and s['height']==612 and int(s['nb_frames'])==int(s['nb_read_frames'])==336 and s['avg_frame_rate']=='16/1'
 assert abs(float(info['format']['duration'])-21.0)<.01
 assert not private.search(json.dumps(info.get('format',{}).get('tags',{})).encode())
 subprocess.run(['/usr/bin/ffmpeg','-v','error','-threads','2','-i',str(vid),'-f','null','-'],check=True,timeout=180)
 write(meta,dict(source_master_sha256=z['master_sha256'],native_reopen_sha256=z['native_reopen_sha256'],taper_and_bed_reopen_sha256=z['taper_and_bed_reopen_sha256'],source_scout_receipt_sha256=gate['native_scout_receipt_sha256'],source_scout_pixel_identity_sha256=gate['strict_scout_pixel_proof_sha256'],plan_sha256=args.plan_sha256,
  source_timeline_frame_count=840,native_timeline_fps=24,native_nominal_timeline_seconds=35,sampled_source_frame_map=m,independent_unique_rendered_source_samples=336,new_native_film_render_count=333,scout_reuse_count=3,maximum_source_sample_deviation_from_uniform_frames=1,output_frame_count=336,actual_fps=16,actual_duration_s=float(info['format']['duration']),film_sha256=sha(vid),film_bytes=vid.stat().st_size,dimensions=[360,612],codec='H.264',has_audio=False,all_ancillary_metadata_removed_from_each_png=True,strict_png_chunk_whitelist=['IHDR','IDAT','IEND'],decoder_verified_all_frames=True,frame_rows=rows,
  scope='Actual native Blender sample-only lifecycle from source frame 1 through 840 inclusive; 21-second near-uniform landmark-constrained editorial speed-up of nominal 35-second timeline; every interval is two or three original frames, only five source indices differ by one from the standard uniform map. No interpolation, repeated/filler frames or audio. All PNG encoded image streams and decoded RGB pixels independently retained after removal of all ancillary metadata. Visual art is an accepted provisional stylized botanical interpretation, not a photograph/specimen identification, photorealism or app integration claim.'))
 print('EXACT COMPLETE NATIVE JACARANDA FILM',sha(vid),sha(meta),vid.stat().st_size,flush=True)
 raise SystemExit(0)
assert args.mode=='render' and isinstance(args.start,int)and isinstance(args.count,int)
assert 1<=args.count<=12 and 1<=args.start<=args.start+args.count-1<=336
assert shutil.disk_usage(BASE).free>4*1024**3
assert not film.is_symlink();film.mkdir(mode=0o700,exist_ok=True)
assert not frames.is_symlink();frames.mkdir(mode=0o700,exist_ok=True)
batch=film/('batch-%04d-%02d-attempt1'%(args.start,args.count))
assert not batch.exists()and not batch.is_symlink()
assert (film/'actual-native-scout-reuse-receipt.json').is_file()
for i in scout_index:verify_frame(i)
shots=[dict(id='frame-%04d'%i,frame=m[i-1],camera=z['full_profile_camera'],output_index=i) for i in range(args.start,args.start+args.count)if i not in scout_index]
if not shots:
 print('Only already verified exact scout slots requested. No native launch.');raise SystemExit(0)

for s in shots:
 for tail in ('.png','.json'):assert not (frames/(s['id']+tail)).exists()
batch.mkdir(mode=0o700)
for k in ('home','tmp','config','cache','frames'):(batch/k).mkdir(mode=0o700)
req=batch/'request.json';write(req,dict(plan=str(P),plan_sha256=args.plan_sha256,native_reopen_sha256=z['native_reopen_sha256'],taper_and_bed_reopen_sha256=z['taper_and_bed_reopen_sha256'],shots=shots))
en={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(batch/'home'),'TMPDIR':str(batch/'tmp'),'BLENDER_USER_CONFIG':str(batch/'config'),'XDG_CACHE_HOME':str(batch/'cache'),'OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
job=['/usr/bin/flock','-w','600','/tmp/anuxeve-native.lock','/usr/bin/timeout','--kill-after=9s','155s','/usr/bin/nice','-n','8','/usr/bin/python3',str(G),str(official),'--disable-autoexec','--factory-startup','--background',str(master),'--threads','4','--python-exit-code','17','--python',str(R),'--',str(req)]
with (batch/'one-native-slot.log').open('xb')as log:subprocess.run(job,env=en,stdout=log,stderr=subprocess.STDOUT,check=True)
assert sha(master)==z['master_sha256']
rows=[]
for s in shots:
 name=s['id'];raw=batch/'frames'/(name+'.png');side=raw.with_suffix('.json');x=read(side)
 assert sha(raw)==x['png_sha256'] and raw.stat().st_size==x['png_bytes']and private.search(side.read_bytes())is None
 minimal=dict(output_index=s['output_index'],native_source_frame=s['frame']);assert_receipt(minimal,x,s['output_index'],s['frame'])
 a=chunks(raw.read_bytes());kept,removed=exact_metadata_cleaning(a)
 clean=frames/raw.name
 with clean.open('xb')as f:f.write(signature+b''.join(j for k,v,j in kept))
 c=chunks(clean.read_bytes());assert c==kept and idat(a)==idat(c)
 original_pixels=pixels(raw);new_pixels=pixels(clean,strict=True);assert original_pixels==new_pixels and all(k in critical for k,v,raw in c)
 row=dict(origin='new_native_film_render',output_index=s['output_index'],native_source_frame=s['frame'],raw_native_relative_path=str(raw.relative_to(film)),raw_png_sha256=sha(raw),native_receipt_sha256=sha(side),clean_png_sha256=sha(clean),clean_png_bytes=clean.stat().st_size,removed_ancillary_concat_sha256=fsha(removed),IDAT_payload_sha256=idat(a),decoded_RGB_pixel_sha256=fsha(original_pixels),actual_pixel_and_orientation_exact_after_all_ancillary_removal=True)
 write(clean.with_suffix('.json'),row);rows.append(verify_frame(s['output_index']))
write(batch/'batch-receipt.json',dict(plan_sha256=args.plan_sha256,source_master_sha256=z['master_sha256'],actual_native_count=len(rows),actual_native_frames=rows,scope='One bounded root-authorized actual native slice only; no film until all 336 distinct exact timeline samples.'))
print('EXACT NATIVE JACARANDA FILM SLICE',args.start,args.count,sha(batch/'batch-receipt.json'),flush=True)
