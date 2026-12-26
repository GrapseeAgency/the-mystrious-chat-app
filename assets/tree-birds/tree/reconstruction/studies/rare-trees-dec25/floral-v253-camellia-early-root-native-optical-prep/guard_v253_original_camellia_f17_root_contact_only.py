#!/usr/bin/env python3
"""Root-only one actual existing accepted V248 early seedling root optic.
Actual old source and full independent stock unchanged; copy no geometry,
no app/transfer/new scene. Exact already reviewed current V248 guard
provenance and unchanged 420s/24samples/2CPU/6GiB/2800MiB RSS/no network
native render supervisor; unique source and output scope, no retry.
"""
import hashlib,json,sys,argparse,struct,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;P=ROOT/'floral-v248-camellia-exact-young-optic';PIN='396daf2945feae4ab37073690b8872e77fb32b76c2f509957b783b98f7e2137a';RENDER=D/'render_v253_camellia_exact_f17_seedling_root_contact.py';RENDER_SHA='4c132de615ef30d747d24aff0ac0c9196fd0b89d29d1131722e0268ebede241f'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(P/'guard_v248_camellia_exact_f180_stockfieldfix.py')==PIN and sha(RENDER)==RENDER_SHA,'exact original approved native render supervisor/current source changed');sys.path.insert(0,str(P));import guard_v248_camellia_exact_f180_stockfieldfix as R
SPECIES='camellia-japonica';PERMIT='ROOT_COORDINATED_FLORAL_V253_ORIGINAL_CAMELLIA_F0017_EARLY_ROOT_ONLY';RSH='0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981';GSH='33d597af897cfe49f77c5facc2f13f48fb17db5dd96e50df6b2c9cf08b49747f';F=17

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['scout'],required=True);p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--permit',choices=[PERMIT],required=True);p.add_argument('--frames',type=int,choices=[F],required=True);p.add_argument('--shot',choices=['actual-early-seedling-root-contact'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','reopen-guard-sha256','output','state'):p.add_argument('--'+n,required=True)
 a=p.parse_args();root=ROOT/SPECIES;src=Path(a.input).absolute();rp=Path(a.reopen_receipt).absolute();out=Path(a.output).absolute();state=Path(a.state).absolute();prefix='native-v253-v248-original-f0017-root-contact'
 need(out==root/prefix and state==root/(prefix+'-state') and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink()and out.parent.is_dir()and a.reopen_sha256==RSH and a.reopen_guard_sha256==GSH,'exact one current native f17 visual scope and fresh disjoint source/state paths')
 need(R.G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2 and sha(RENDER)==RENDER_SHA,'unchanged original native render host/output source requirements')
 before=R.pins(src,rp,RSH,GSH);state.mkdir(mode=0o700)
 cmd=[str(R.G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(src),'--sha256',R.CLEAN,'--stock-receipt',str(rp),'--stock-sha256',RSH,'--output',str(out),'--frames','17','--species',SPECIES,'--shot','actual-early-seedling-root-contact','--samples','24']
 try:proof,count=R.run(cmd,state)
 finally:after=R.pins(src,rp,RSH,GSH);need(sha(RENDER)==RENDER_SHA,'new exact early source changed')
 need(before==after and count==1,'actual original native source custody changed or wrong frame count')
 rec=out/'complete.json';j=json.loads(rec.read_text());v=j['composition'];pr=v['projection'];need(j['scene_sha256']==R.CLEAN and j['original_local_stock_receipt_sha256']==RSH and j['source_frame']==17 and j['species']==R.TAXON and j['shot']==a.shot and j['camera']=='V253 original actual f17 rooted seedling full close'and j['samples']==24 and j['denoiser']=='OPENIMAGEDENOISE'and j['width']==360 and j['height']==640 and j['original_visibility_unchanged']and j['no_scene_save'],'actual exact original early visible native source differs from scope')
 need(v['actual_original_soil_and_grass_visibility_unchanged']and len(v['actual_source_root_control_rows'])==6 and len({x['source_root_id']for x in v['actual_source_root_control_rows']})==6 and all(x['actual_control_root_vertex_count']>16 and x['actual_below_ground_control_vertex_count']>0 for x in v['actual_source_root_control_rows']) and v['actual_native_visible_near_grade_cambial_candidates']>=8 and v['actual_native_visible_root_collar_ray_hits']>=3 and v['actual_native_full_above_grade_body_points']>20 and all(.025<=x<=.975 for k in ('projected_x_range','projected_y_range')for x in pr[k])and pr['camera_lens_mm']==54.,'actual biologically original tiny seedling root collar/true rooted tissue full physical witness absent; no hidden root')
 need(len(j['outputs'])==1 and set(x.name for x in out.iterdir())=={'complete.json','frame-0017.png'},'one actual native root diagnostic output only');img=out/'frame-0017.png';o=j['outputs'][0];need(o['frame']==17 and o['file']==img.name and img.is_file()and not img.is_symlink()and sha(img)==o['sha256']and img.stat().st_size==o['size_bytes'],'actual native PNG receipt differs')
 with img.open('rb')as f:b=f.read(24)
 need(b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',b[16:24])==(360,640)and img.stat().st_size<=R.MAX_OUTPUT_BYTES,'actual native early source raster shape/limit differs')
 result=dict(species=SPECIES,mode='scout',shot=a.shot,source_sha256=R.CLEAN,reopen_receipt_sha256=RSH,reopen_guard_receipt_sha256=GSH,frame_receipt_sha256=sha(rec),frame_sha256=sha(img),frames=[17],guard_proof=proof,bytes=img.stat().st_size,native_binary_sha256=R.G.NATIVE_SHA,samples=24,actual_native_true_root_axis_count=6,actual_visible_near_grade_native_cambial_hits=v['actual_native_visible_root_collar_ray_hits'],local_art_only=True,remote_readback_verified=False,scope='One single actual original existing accepted V248 native f17 root/seedling optical diagnostic. Unapproved V25153 source candidate has not been rendered or accepted; no app, remote or production art claim.')
 (state/'render-guard-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(result),flush=True)
if __name__=='__main__':main()
