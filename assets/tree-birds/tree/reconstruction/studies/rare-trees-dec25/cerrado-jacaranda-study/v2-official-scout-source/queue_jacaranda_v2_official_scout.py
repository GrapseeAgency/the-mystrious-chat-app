"""One fresh root-assigned exact provisional Jacaranda V2 native scout; no film or automatic retry."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,subprocess,time
B=Path(__file__).resolve().parent
BASE=B.parent.parent
P=B/'jacaranda-v2-official-oidn-scout-plan.json'
R=B/'render_jacaranda_v2_official_scout.py'
G=BASE/'no_network_official_blender_432_exec.py'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,data):
 with Path(p).open('x')as f:f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def pnginfo(p):
 with Path(p).open('rb')as f:d=f.read(24)
 assert d[:8]==bytes.fromhex('89504e470d0a1a0a')and d[12:16]==b'IHDR';return list(struct.unpack('>II',d[16:24]))
cmd=argparse.ArgumentParser()
cmd.add_argument('--plan-sha256',required=True)
cmd.add_argument('--native-reopen-sha256');cmd.add_argument('--taper-reopen-sha256')
cmd.add_argument('mode',choices=('describe','scout'));args=cmd.parse_args()
assert sha(P)==args.plan_sha256
p=read(P);z=p['source'];st=p['scout']
assert sha(R)==p['native_renderer_sha256'] and sha(G)==p['no_network_guard_sha256']
assert (st['width'],st['height'],st['samples'])==(360,612,16)
assert [(s['id'],s['frame'])for s in p['shots']]==[('young',30),('bloom',510),('late-rest',774)]
official=Path(p['official_runtime']['binary_path'])
assert not official.is_symlink() and sha(official)==p['official_runtime']['binary_sha256']
for rel,digest in p['official_runtime']['pinned_oidn_libraries'].items():
 l=official.parent/rel;assert not l.is_symlink() and sha(l)==digest
root=B.parent/'v2-clean-native-source'
master=root/z['master_name'];author=master.with_suffix('.author.json');proof=root/'neutral-factory-ui-identity-proof.json'
reopen=root/'independent-stock-reopen-v1'/'native-reopen.json';taper=root/'independent-stock-reopen-v1'/'actual-live-taper-and-bed.json'
for f,k in [(master,'master_sha256'),(author,'author_receipt_sha256'),(proof,'identity_byte_proof_sha256')]:
 assert f.is_file() and not f.is_symlink() and sha(f)==z[k]
a=read(author);n=read(proof)
assert n['matching_source_and_clean_bytes'] is True and n['actual_private_browser_path_count']==0
assert z['master_sha256']==a['sha256']==n['clean_master_sha256']==n['original_exact_authored_master_sha256']
assert a['species']==z['species'] and 'Provisional' in a['status']
assert all(s['camera']==a['full_profile_camera']==z['full_profile_camera']for s in p['shots'])
if args.mode=='describe':
 print(json.dumps(p,ensure_ascii=False,indent=2));raise SystemExit(0)
assert args.native_reopen_sha256 and args.taper_reopen_sha256
for f,d in [(reopen,args.native_reopen_sha256),(taper,args.taper_reopen_sha256)]:
 assert len(d)==64 and all(c in '0123456789abcdef' for c in d)
 assert f.is_file()and not f.is_symlink()and sha(f)==d
v=read(reopen);t=read(taper)
assert v['native_master_sha256']==t['master_sha256']==z['master_sha256']
assert v['scientific_basis']==z['species'] and 'Provisional' in v['native_identity_status'] and len(v['true_native_sample_frames'])==8
assert v['stock_version'].startswith('4.3.2') and t['native_stock'].startswith('4.3.2')
assert v['geometry_witnesses']['510']['organs']['flowers']['visible_geometry_count']>100
assert t['actual_evaluated_native_dates']['30']['trunk_base_max_actual_ring_diameter_mm']<15
assert t['original_rectangular_ground_elements_hidden'] is True and t['real_native_material_transparent_receding_ground'] is True
assert shutil.disk_usage(BASE).free>4*1024**3
out=B/'one-native-scout-attempt1'
assert not out.exists() and not out.is_symlink()
out.mkdir(mode=0o700)
for n in ('home','tmp','config','cache','frames'):(out/n).mkdir(mode=0o700)
req=out/'request.json';write(req,dict(plan=str(P),plan_sha256=args.plan_sha256,native_reopen_sha256=args.native_reopen_sha256,taper_and_bed_reopen_sha256=args.taper_reopen_sha256))
en={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(out/'home'),'TMPDIR':str(out/'tmp'),'BLENDER_USER_CONFIG':str(out/'config'),'XDG_CACHE_HOME':str(out/'cache'),'OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
job=['/usr/bin/flock','-w','600','/tmp/anuxeve-native.lock','/usr/bin/timeout','--kill-after=9s','155s','/usr/bin/nice','-n','8','/usr/bin/python3',str(G),str(official),'--disable-autoexec','--factory-startup','--background',str(master),'--threads','4','--python-exit-code','17','--python',str(R),'--',str(req)]
with (out/'one-native-slot.log').open('xb')as log:subprocess.run(job,env=en,stdout=log,stderr=subprocess.STDOUT,check=True)
assert sha(master)==z['master_sha256']
rows=[]
for s in p['shots']:
 png=out/'frames'/(s['id']+'.png');side=png.with_suffix('.json');x=read(side)
 for k in ('master_sha256','author_receipt_sha256','identity_byte_proof_sha256'):assert x[k]==z[k]
 assert x['native_reopen_sha256']==args.native_reopen_sha256 and x['taper_and_bed_reopen_sha256']==args.taper_reopen_sha256
 assert x['native_source_frame']==s['frame'] and x['native_camera']==s['camera'] and x['plan_sha256']==args.plan_sha256
 assert x['exact_actual_native_pose']is True and x['synthetic_interpolation']is False and x['static_filler_inserted']is False and x['scene_edited_or_resaved']is False
 assert x['stock_blender'].startswith('4.3.2') and x['renderer']=='Cycles' and x['samples']==16
 assert x['native_denoising_enabled']is True and x['native_denoiser_name']=='OPENIMAGEDENOISE'
 assert x['official_binary_sha256']==p['official_runtime']['binary_sha256']
 assert x['dimensions']==pnginfo(png)==[360,612] and x['png_bytes']==png.stat().st_size and x['png_sha256']==sha(png)
 rows.append(dict(shot=s,receipt_sha256=sha(side),image_sha256=sha(png),image_bytes=png.stat().st_size))
write(out/'scout-receipt.json',dict(master_sha256=z['master_sha256'],native_reopen_sha256=args.native_reopen_sha256,taper_and_bed_reopen_sha256=args.taper_reopen_sha256,plan_sha256=args.plan_sha256,images=rows,visual_acceptance=False,scope='Three actual native independent stock render frames only. Direct artist review and explicit further slot required before film. Observe living juvenile taper and leaf seating, violet tubular bloom and canopy proportion in the season, and seamless warm ground; provisional taxon.'))
print('PROVISIONAL JACARANDA V2 EXACT 3-NATIVE-SCOUT COMPLETE',sha(out/'scout-receipt.json'),flush=True)
