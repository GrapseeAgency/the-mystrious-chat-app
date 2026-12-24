"""Root-assigned single native slots and exact 336-sample timeline assembly, using neutral UI masters only."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,subprocess,time
B=Path(__file__).resolve().parent
P=B/'neutral-lifecycle-336-official-oidn-plan.json';R=B/'neutral_lifecycle_frames_official_oidn_336.py';G=B/'no_network_official_blender_432_exec.py'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,data):
 with Path(p).open('x')as f:f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def pnginfo(p):
 with Path(p).open('rb')as f:d=f.read(24)
 assert d[:8]==bytes.fromhex('89504e470d0a1a0a')and d[12:16]==b'IHDR';return list(struct.unpack('>II',d[16:24]))
def expected_map():return [1+(2*i*839+335)//(2*335)for i in range(336)]
cmd=argparse.ArgumentParser()
cmd.add_argument('mode',choices=('describe','scout','detail','film','assemble'))
cmd.add_argument('slug',choices=('persian-silk-tree','cerrado-jacaranda-study'))
cmd.add_argument('--plan-sha256',required=True);cmd.add_argument('--neutral-reopen-sha256')
cmd.add_argument('--scout-approval-path');cmd.add_argument('--scout-approval-sha256')
cmd.add_argument('--detail');cmd.add_argument('--detail-reason')
cmd.add_argument('--start',type=int);cmd.add_argument('--count',type=int);args=cmd.parse_args()
assert sha(P)==args.plan_sha256
q=read(P);z=q['species'][args.slug];m=q['sampled_native_source_frame_map']
assert m==expected_map() and m[0]==1 and m[-1]==840 and len(set(m))==336
assert all(y-x in (2,3)for x,y in zip(m,m[1:]))
assert sha(R)==q['native_renderer_sha256']and sha(G)==q['no_network_guard_sha256']
assert sha(Path(__file__).resolve())==q['queue_runner_sha256']
official=Path(q['official_runtime']['binary_path'])
assert not official.is_symlink() and sha(official)==q['official_runtime']['binary_sha256']
for rel,digest in q['official_runtime']['pinned_oidn_libraries'].items():
 p=official.parent/rel;assert not p.is_symlink() and sha(p)==digest
root=B/z['neutral_source_directory'];master=root/z['master_name']
author=master.with_suffix('.author.json');proof=root/'neutral-factory-ui-proof.json'
assert master.name.endswith('-native-v1-neutral-ui.blend')and not master.is_symlink()
assert sha(master)==z['neutral_master_sha256'] and sha(author)==z['author_receipt_sha256'] and sha(proof)==z['neutral_metadata_byte_proof_sha256']
a=read(author);n=read(proof)
assert n['derived_native_sha256']==a['sha256']==z['neutral_master_sha256']
assert n['source_native_sha256']==z['historical_original_master_sha256'] and n['identical_raw_bytes_outside_the_single_pinned_SDna_field'] is True
if args.mode=='describe':
 print(json.dumps(dict(source=z,scout=q['scout'],film=q['film'],guard_limits=q['guard_limits'],
  native_source_frame_samples=len(m),source_first=m[0],source_last=m[-1],
  source_intervals={str(k):sum(y-x==k for x,y in zip(m,m[1:]))for k in (2,3)},nominal_seconds=21),ensure_ascii=False,indent=2))
 raise SystemExit(0)
# No fallback to an older original-matching receipt. Root pins the exact future
# fresh stock neutral-source reopen digest, not a field-equivalence inference.
receipt=root/'neutral-reopen-guarded-v1'/'native-neutral-reopen.json'
assert args.neutral_reopen_sha256 and len(args.neutral_reopen_sha256)==64 and receipt.is_file()and not receipt.is_symlink()
assert sha(receipt)==args.neutral_reopen_sha256
if z['known_independent_neutral_reopen_receipt_sha256']:assert args.neutral_reopen_sha256==z['known_independent_neutral_reopen_receipt_sha256']
v=read(receipt);assert v['native_master_sha256']==z['neutral_master_sha256'] and v['scientific_basis']==a['species']and len(v['true_native_sample_frames'])==8 and v['stock_version'].startswith('4.3.2')
scoutdir=root/'scout-three-native-official-oidn-v3';filmroot=root/'lifecycle-336-native-official-oidn-v3';detailroot=root/'optional-native-detail-official-oidn-v3'
def setting(t):return q['film']if t in ('film','assemble')else q[t]
def check(p,mode):
 x=read(p.with_suffix('.json'));st=setting(mode)
 assert x['neutral_native_master_sha256']==z['neutral_master_sha256']
 assert x['author_receipt_sha256']==z['author_receipt_sha256'] and x['neutral_metadata_byte_proof_sha256']==z['neutral_metadata_byte_proof_sha256']
 assert x['neutral_independent_reopen_receipt_sha256']==args.neutral_reopen_sha256 and x['plan_sha256']==args.plan_sha256
 assert x['mode']==mode and x['renderer']=='Cycles'and x['samples']==st['samples'] and x['native_denoising_enabled'] is True and x['native_denoiser_name']=='OPENIMAGEDENOISE' and x['official_binary_sha256']==q['official_runtime']['binary_sha256']
 assert x['dimensions']==pnginfo(p)==[st['width'],st['height']]
 assert x['stock_blender'].startswith('4.3.2') and x['exact_actual_native_pose'] is True and x['synthetic_interpolation'] is False and x['static_filler_inserted'] is False and x['scene_edited_or_resaved'] is False
 assert x['png_bytes']==p.stat().st_size and x['png_sha256']==sha(p); return x
def verify_shot(s,mode,folder):
 p=folder/'frames'/(s['id']+'.png');x=check(p,mode)
 assert x['native_source_frame']==s['frame'] and x['native_camera']==s['camera'] and x['film_output_frame_index']==s.get('output_frame_index')
 return x
if args.mode in ('detail','film','assemble'):
 for s in z['three_profile_scout_shots']:verify_shot(s,'scout',scoutdir)
if args.mode in ('film','assemble'):
 assert args.scout_approval_path and args.scout_approval_sha256
 approval=Path(args.scout_approval_path).resolve();assert approval.parent==scoutdir
 assert sha(approval)==args.scout_approval_sha256
 w=read(approval)
 assert w['approved_for_336_native_source_samples'] is True and w['neutral_master_sha256']==z['neutral_master_sha256']and w['plan_sha256']==args.plan_sha256 and w['neutral_independent_reopen_receipt_sha256']==args.neutral_reopen_sha256
 assert set(w['reviewed_scout_receipt_sha256'])==set(s['id']for s in z['three_profile_scout_shots'])
 for s in z['three_profile_scout_shots']:
  p=scoutdir/'frames'/(s['id']+'.json');assert sha(p)==w['reviewed_scout_receipt_sha256'][s['id']]
if args.mode=='assemble':
 frames=filmroot/'frames';st=q['film'];rows=[]
 for i,f in enumerate(m,1):
  s=dict(id='frame-%04d'%i,frame=f,camera=a['full_profile_camera'],output_frame_index=i)
  rows.append(verify_shot(s,'film',filmroot))
 assert len(rows)==336 and len({d['native_source_frame']for d in rows})==336
 out=filmroot/(args.slug+'-neutral-336-native-samples.mp4');meta=out.with_suffix('.json')
 assert not out.exists()and not meta.exists()
 subprocess.run(['/usr/bin/ffmpeg','-hide_banner','-loglevel','error','-n','-framerate','16','-start_number','1','-i',str(frames/'frame-%04d.png'),'-frames:v','336','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(out)],check=True,timeout=240)
 r=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-show_format','-show_streams','-of','json',str(out)],text=True,timeout=20))
 assert len(r['streams'])==1
 u=r['streams'][0];assert u['codec_name']=='h264'and int(u['nb_frames'])==336 and u['width']==st['width']and u['height']==st['height']and u['avg_frame_rate']=='16/1'
 assert abs(float(r['format']['duration'])-21.)<.05
 subprocess.run(['/usr/bin/ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True,timeout=240)
 write(meta,dict(neutral_master_sha256=z['neutral_master_sha256'],neutral_metadata_byte_proof_sha256=z['neutral_metadata_byte_proof_sha256'],
  neutral_independent_reopen_receipt_sha256=args.neutral_reopen_sha256,scout_approval_sha256=args.scout_approval_sha256,
  plan_sha256=args.plan_sha256,original_source_frame_map=m,source_timeline_frames=840,nominal_original_source_seconds=35,
  rendered_distinct_native_source_frame_count=336,nominal_output_fps=16,duration_s=float(r['format']['duration']),film_sha256=sha(out),bytes=out.stat().st_size,official_binary_sha256=q['official_runtime']['binary_sha256'],native_denoiser_name='OPENIMAGEDENOISE',
  actual_rendered_frames=rows,scope='Native sample-only coverage from source frame 1 through 840. 21-second uniform editorial speed-up, not real-time source playback. No interpolation, added hold/filler samples or sound. Distinct source indices do not guarantee differing pixels during quiet natural periods. Native proof-grade art and authored physiology, not app runtime.'))
 print('EXACT NEUTRAL 336-SAMPLE FILM',out,sha(out),flush=True)
 raise SystemExit(0)
if args.mode=='scout':
 folder=scoutdir;shots=z['three_profile_scout_shots'];assert len(shots)==3
elif args.mode=='detail':
 folder=detailroot;assert args.detail_reason and 1<=len(args.detail_reason)<=1000
 shots=[x for x in z['optional_detail_shots']if x['id']==args.detail];assert len(shots)==1
else:
 folder=filmroot
 assert isinstance(args.start,int)and isinstance(args.count,int) and 1<=args.count<=4 and 1<=args.start<=args.start+args.count-1<=336
 shots=[dict(id='frame-%04d'%i,frame=m[i-1],camera=a['full_profile_camera'],output_frame_index=i)for i in range(args.start,args.start+args.count)]
assert args.mode in ('scout','detail','film')
assert shutil.disk_usage(B).free>4*1024**3
assert not folder.is_symlink();folder.mkdir(mode=0o700,exist_ok=True)
frames=folder/'frames';assert not frames.is_symlink();frames.mkdir(mode=0o700,exist_ok=True)
todo=[]
for shot in shots:
 p=frames/(shot['id']+'.png');j=p.with_suffix('.json')
 if p.exists()or j.exists():
  assert p.is_file()and j.is_file();verify_shot(shot,args.mode,folder)
 else:todo.append(shot)
if not todo:
 print('Every requested native sample already exactly verified. No lock acquisition.')
 raise SystemExit(0)
slot=folder/('render-slot-'+str(time.time_ns()));slot.mkdir(mode=0o700);assert not slot.is_symlink()
for key in ('home','tmp','config','cache'):(slot/key).mkdir(mode=0o700)
req=slot/'request.json';st=setting(args.mode)
data=dict(mode=args.mode,neutral_master_sha256=z['neutral_master_sha256'],neutral_metadata_byte_proof_sha256=z['neutral_metadata_byte_proof_sha256'],
 author_receipt_sha256=z['author_receipt_sha256'],neutral_independent_reopen_receipt=str(receipt),neutral_independent_reopen_receipt_sha256=args.neutral_reopen_sha256,
 plan_sha256=args.plan_sha256,width=st['width'],height=st['height'],samples=st['samples'],official_binary_path=str(official),official_binary_sha256=q['official_runtime']['binary_sha256'],shots=todo,detail_request_reason=args.detail_reason)
write(req,data)
en={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(slot/'home'),'TMPDIR':str(slot/'tmp'),'BLENDER_USER_CONFIG':str(slot/'config'),
    'XDG_CACHE_HOME':str(slot/'cache'),'OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
job=['/usr/bin/flock','-w','600','/tmp/anuxeve-native.lock','/usr/bin/timeout','--kill-after=9s','155s','/usr/bin/nice','-n','8',
 '/usr/bin/python3',str(G),str(official),'--disable-autoexec','--factory-startup','--background',str(master),'--threads','4','--python-exit-code','17','--python',str(R),'--',str(req)]
with (slot/'one-native-slot.log').open('xb')as log:subprocess.run(job,env=en,stdout=log,stderr=subprocess.STDOUT,check=True)
assert sha(master)==z['neutral_master_sha256']
for shot in todo:verify_shot(shot,args.mode,folder)
print('Exact neutral-file native samples complete',args.slug,args.mode,[s['id']for s in todo],flush=True)
