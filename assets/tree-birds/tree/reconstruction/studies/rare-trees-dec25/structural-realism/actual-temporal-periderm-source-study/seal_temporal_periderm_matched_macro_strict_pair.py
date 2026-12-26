"""Pure future exact actual native before/after macro strict metadata seal.
No current image creation, native execution, or production acceptance.
Existing actual native render and geometry JSON pins are required. No
raw metadata PNG copied to the publication output.
"""
from pathlib import Path
from PIL import Image,ImageOps
import hashlib,json,struct,zlib,sys,re
assert len(sys.argv)==9
slug,shot,b0,a0,brh,bgh,arh,agh=sys.argv[1:];assert slug in ('jac','silk')
before,after=Path(b0),Path(a0)
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(x).hexdigest()
def read(p):return json.loads(p.read_text())
def load(p,rh,gh,variant):
 r=p.with_suffix('.json');g=p.with_name(p.stem+'-geometry.json')
 assert sha(r)==rh and sha(g)==gh and p.is_file()
 R=read(r);G=read(g)
 assert R['species_slug']==G['species_slug']==slug and R['variant']==G['variant']==variant and R['shot']==G['shot']==shot and R['frame']==G['frame']
 assert R['native_source_sha256']==G['native_source_sha256'] and R['native_source_author_sha256']==G['native_source_author_sha256'] and R['actual_native_geometry_receipt_sha256']==gh and R['raw_native_png_sha256']==sha(p) and R['native_source_save'] is False and R['source_actor_omissions']==0
 assert R['actual_render_settings']['dimensions']==[640,640]and G['actual_same_source_geometry_actors_no_omission']
 pat=re.compile(rb'(?:/(?:workspace|home|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
 assert not pat.search(r.read_bytes())and not pat.search(g.read_bytes())
 return R,G
B,G=load(before,brh,bgh,'before');A,H=load(after,arh,agh,'after')
assert B['native_source_sha256']=={'jac':'8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','silk':'032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'}[slug]
assert B['actual_render_settings']==A['actual_render_settings'] and B['frame']==A['frame'] and B['exact_camera_plan_sha256']==A['exact_camera_plan_sha256']
assert G['actual_source_geometry_full_actor_snapshot']==H['actual_source_geometry_full_actor_snapshot'] and G['actual_source_evaluated_target_geometry']==H['actual_source_evaluated_target_geometry'] and G['actual_all_nine_native_scene_rays']==H['actual_all_nine_native_scene_rays']
sig=bytes.fromhex('89504e470d0a1a0a');SAFE={b'IHDR',b'IDAT',b'IEND'};DROP={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME',b'pHYs',b'oFFs'}
def chunks(b):
 assert b.startswith(sig);i=8;out=[]
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];k=b[i+4:i+8];v=b[i+8:i+8+n];j=i+12+n
  assert j<=len(b)and zlib.crc32(k+v)&0xffffffff==struct.unpack_from('>I',b,i+8+n)[0]
  out.append((k,v,b[i:j]));i=j
 assert i==len(b)and out[0][0]==b'IHDR'and out[-1][0]==b'IEND' and sum(k==b'IHDR'for k,v,x in out)==sum(k==b'IEND'for k,v,x in out)==1 and any(k==b'IDAT'for k,v,x in out)
 return out
def dec(p):
 with Image.open(p)as im:
  im.load();ori=im.getexif().get(274,1);assert ori==1 and im.mode=='RGB'and im.size==(640,640)
  v=ImageOps.exif_transpose(im);assert v.size==im.size and v.mode==im.mode
  return im.tobytes(),v.tobytes()
out=after.parent/('strict-actual-periderm-matched-'+shot);assert not out.exists();out.mkdir(mode=0o700)
data=[];proofs=[]
for raw,v,R,rh,gh in [(before,'before',B,brh,bgh),(after,'after',A,arh,agh)]:
 c=chunks(raw.read_bytes());assert all(k in SAFE|DROP for k,x,y in c)
 keep=[x for x in c if x[0]in SAFE];removed=[x[0].decode()for x in c if x[0]not in SAFE]
 f=out/(v+'-strict.png')
 with f.open('xb')as w:w.write(sig+b''.join(x[2]for x in keep))
 assert chunks(f.read_bytes())==keep;d=dec(raw);dd=dec(f);assert d==dd and d[0]==d[1]
 data.append(d[0]);proof=dict(scope='Actual native matched macro metadata-free derivative, no image alteration. Exact IDAT and oriented decoded RGB retained; no visual acceptance.',source_native_master_sha256=R['native_source_sha256'],source_native_author_sha256=R['native_source_author_sha256'],render_receipt_sha256=rh,geometry_receipt_sha256=gh,raw_native_png_sha256=sha(raw),strict_png_sha256=sha(f),strict_png_bytes=f.stat().st_size,actual_frame=R['frame'],actual_macro_plan_sha256=R['exact_camera_plan_sha256'],strict_chunk_whitelist=['IHDR','IDAT','IEND'],removed_metadata=sorted(removed),strict_remaining_metadata_chunks=0,original_orientation=1,strict_default_orientation=1,actual_retained_critical_chunks_exact_CRC=True,exact_IDAT_sha256=hd(b''.join(x[1]for x in keep if x[0]==b'IDAT')),decoded_RGB_and_oriented_RGB_exact=True,decoded_RGB_sha256=hd(d[0]))
 p=out/(v+'-strict-proof.json');p.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n');proofs.append((sha(f),sha(p)))
x,y=data;z=[abs(a-b)for a,b in zip(x,y)];n=len(z)//3;changed=sum(any(z[j:j+3])for j in range(0,len(z),3))
receipt=dict(scope='Actual same pose/entire old source geometry and cameras, identical render settings, center scene ray and all nine actual scene ray outputs. Strict original vs new material-only PNGs. RGB differences are numerical only and not production realism, new root shape or season acceptance.',species_slug=slug,shot=shot,frame=B['frame'],exact_camera_plan_sha256=B['exact_camera_plan_sha256'],actual_original_native_before_sha256=B['native_source_sha256'],actual_candidate_native_after_sha256=A['native_source_sha256'],actual_before_strict_png_and_proof_sha256=list(proofs[0]),actual_after_strict_png_and_proof_sha256=list(proofs[1]),actual_source_geometry_and_old_actor_snapshot_and_native_scene_rays_exact=True,actual_matched_render_settings_exact=True,actual_rgb_changed_pixels=changed,actual_rgb_identical_pixels=n-changed,actual_mean_abs_channel_delta=sum(z)/len(z),actual_max_channel_delta=max(z),actual_native_visual_acceptance=False)
p=out/'actual-matched-periderm-macro-pair.json';p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL MATCHED NATIVE PERIDERM STRICT PAIR',slug,shot,sha(p))
