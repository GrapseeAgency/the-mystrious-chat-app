"""Strict PNG candidate and matched original comparison receipt, only
after actual native render/geometry/stock receipts and prior strict image.
All critical PNG bytes and oriented decoded RGB preserved. Numeric pixel
change is not an aesthetic verdict or a whole-life acceptance.
"""
from pathlib import Path
from PIL import Image,ImageOps
import hashlib,json,struct,zlib,sys,re
assert len(sys.argv)==11
slot=Path(sys.argv[1]);slug,scope,src,author,stocksha,rs,gs,baseline_dir,baseline_proof_sha=sys.argv[2:]
assert slug in ('jac','silk')and scope in ('root','combined')
baseline_slot=Path(baseline_dir)
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(x).hexdigest()
p=slot/'frames';stem=slug+'-'+scope+'-candidate-root-crest-macro';r=p/(stem+'.json');g=p/(stem+'-geometry.json');raw=p/(stem+'.png')
assert sha(r)==rs and sha(g)==gs
R=json.loads(r.read_text());G=json.loads(g.read_text());origin={'jac':'8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','silk':'032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'}[slug];plan={'jac':'71123066439ed7feff760e8b02e59beacee8ec1bbab924215f737836b805a56b','silk':'41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9'}[slug]
assert R['native_source_sha256']==G['native_source_sha256']==src and R['actual_fixed_macro_plan_sha256']==G['actual_fixed_macro_plan_sha256']==plan
assert R['actual_native_geometry_sha256']==gs and R['raw_native_png_sha256']==sha(raw)
assert R['actual_author_scope']==G['actual_author_scope']==scope and R['native_author_sha256']==G['native_author_sha256']==author and R['actual_native_candidate_stock_sha256']==stocksha
bp=baseline_slot/'strict-critical-only-root-macro';bstem=slug+'-original-root-crest-macro';bproof=bp/(bstem+'-strict-proof.json');bpng=bp/(bstem+'-strict.png')
assert sha(bproof)==baseline_proof_sha;B=json.loads(bproof.read_text());assert B['strict_png_sha256']==sha(bpng)
br=baseline_slot/'frames'/(bstem+'.json');bg=baseline_slot/'frames'/(bstem+'-geometry.json')
assert sha(br)==B['actual_render_receipt_sha256']==R['actual_baseline_receipt_sha256']==G['actual_baseline_receipt_sha256']
assert sha(bg)==B['actual_geometry_receipt_sha256']==R['actual_baseline_geometry_receipt_sha256']==G['actual_baseline_geometry_receipt_sha256']
BR=json.loads(br.read_text());BG=json.loads(bg.read_text())
assert B['source_master_sha256']==BR['native_source_sha256']==BG['native_source_sha256']==origin and B['source_native_frame']==BR['actual_native_source_frame']==R['actual_native_source_frame']
assert B['actual_fixed_macro_plan_sha256']==plan and B['strict_chunk_whitelist']==['IHDR','IDAT','IEND'] and B['remaining_metadata_chunks']==0 and B['decoded_RGB_exact']and B['oriented_RGB_exact']
for k in ('actual_native_render_camera_matrix','actual_native_render_camera_ortho_scale_m','dimensions','native_denoising','samples','native_seed','adaptive_sampling','motion_blur','film_transparent','actual_old_source_objects_retained','source_actor_omissions'):
 assert R[k]==BR[k],k
assert G['actual_nine_native_soil_hits']==BG['actual_nine_native_soil_hits']
assert R['dimensions']==[512,512]and R['samples']==16 and R['native_seed']==579 and R['native_denoising']=='OPENIMAGEDENOISE'
assert R['source_actor_omissions']==0 and not R['source_scene_saved'] and R['only_temporary_native_camera_and_render_settings_changed']
assert len(G['actual_nine_native_soil_hits'])==9 and len(G['actual_root_and_basal_native_geometry'])==7
pat=re.compile(rb'(?:/(?:workspace|home|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
assert all(not pat.search(q.read_bytes())for q in(r,g,bproof,br,bg))
sig=bytes.fromhex('89504e470d0a1a0a');safe={b'IHDR',b'IDAT',b'IEND'};allowed={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME',b'pHYs',b'oFFs'}
def chunks(b):
 assert b.startswith(sig);i=8;out=[]
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];k=b[i+4:i+8];v=b[i+8:i+8+n];j=i+12+n
  assert j<=len(b)and zlib.crc32(k+v)&0xffffffff==struct.unpack_from('>I',b,i+8+n)[0]
  out.append((k,v,b[i:j]));i=j
 assert i==len(b)and out[0][0]==b'IHDR'and out[-1][0]==b'IEND'
 assert sum(k==b'IHDR'for k,v,x in out)==sum(k==b'IEND'for k,v,x in out)==1 and any(k==b'IDAT'for k,v,x in out)
 return out
def decoded(p):
 with Image.open(p)as im:
  im.load();ori=im.getexif().get(274,1);assert ori==1 and im.mode=='RGB'and im.size==(512,512)
  v=ImageOps.exif_transpose(im);assert v.mode=='RGB'and v.size==(512,512)
  return im.tobytes(),v.tobytes(),ori
a=chunks(raw.read_bytes());assert all(k in safe|allowed for k,v,x in a)
keep=[x for x in a if x[0]in safe];removed=[x for x in a if x[0]not in safe]
bc=chunks(bpng.read_bytes());assert all(k in safe for k,v,x in bc)
bx,bo,bor=decoded(bpng);assert bx==bo and bor==1 and hd(bx)==B['decoded_RGB_sha256']
out=slot/'strict-critical-only-root-macro';assert not out.exists()and not out.is_symlink();out.mkdir(mode=0o700)
png=out/(stem+'-strict.png')
with png.open('xb')as f:f.write(sig+b''.join(x[2]for x in keep))
b=chunks(png.read_bytes());assert b==keep
x,xo,ori=decoded(raw);y,yo,ori2=decoded(png);assert x==y and xo==yo and ori==ori2==1
assert sha(raw)==R['raw_native_png_sha256']
proof=dict(scope='Exact actual authored native candidate root macro strict image derivative and literal matched original. Critical encoded bytes and decoded/oriented RGB identical to actual rendered image; comparison is not visual acceptance.',source_master_sha256=src,actual_author_scope=scope,actual_author_sha256=author,actual_candidate_native_stock_sha256=stocksha,actual_original_baseline_strict_proof_sha256=baseline_proof_sha,actual_original_baseline_strict_png_sha256=sha(bpng),source_native_frame=R['actual_native_source_frame'],actual_fixed_macro_plan_sha256=plan,actual_render_receipt_sha256=rs,actual_geometry_receipt_sha256=gs,actual_native_raw_png_sha256=sha(raw),strict_png_sha256=sha(png),strict_png_bytes=png.stat().st_size,strict_chunk_whitelist=['IHDR','IDAT','IEND'],removed_counts={k.decode():sum(a0[0]==k for a0 in removed)for k in sorted({x[0]for x in removed})},retained_critical_chunk_bytes_crc_exact=True,IDAT_payload_sha256=hd(b''.join(v for k,v,x in b if k==b'IDAT')),decoded_RGB_sha256=hd(x),original_exif_orientation=ori,strict_default_orientation=ori2,decoded_RGB_exact=True,oriented_RGB_exact=True,remaining_metadata_chunks=0)
q=out/(stem+'-strict-proof.json')
with q.open('x',encoding='utf-8')as f:f.write(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
pixel_count=len(x)//3;difference=[abs(a-b)for a,b in zip(bx,x)]
changed=sum(any(difference[j:j+3])for j in range(0,len(difference),3))
pair=dict(scope='Actual same camera/date/render settings/soil RGB pair receipt; no production or artistic acceptance. Pixel differences measured, not inferred native geometry.',actual_author_scope=scope,actual_source_frame=R['actual_native_source_frame'],actual_fixed_camera_plan_sha256=plan,actual_original_native_master_sha256=origin,actual_candidate_native_master_sha256=src,actual_original_strict_image_sha256=sha(bpng),actual_candidate_strict_image_sha256=sha(png),actual_original_strict_image_receipt_sha256=baseline_proof_sha,actual_candidate_strict_image_receipt_sha256=sha(q),actual_original_render_receipt_sha256=sha(br),actual_candidate_render_receipt_sha256=rs,actual_native_camera_and_samples_and_seed_and_soil_rays_exact=True,actual_rgb_changed_pixels=changed,actual_rgb_unchanged_pixels=pixel_count-changed,actual_rgb_mean_absolute_channel_delta=sum(difference)/len(difference),actual_max_abs_channel_delta=max(difference),actual_native_visual_acceptance=False)
m=out/'actual-exact-matched-root-crest-pair.json'
with m.open('x',encoding='utf-8')as f:f.write(json.dumps(pair,ensure_ascii=False,indent=2)+'\n')
print('EXACT ACTUAL NATIVE CANDIDATE ROOT MACRO STRICT',sha(png),sha(q),sha(m))
