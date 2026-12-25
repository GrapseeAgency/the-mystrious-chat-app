"""Seal actual one native opaque-bed f474 matched still with strict PNG
critical chunks only. Native current and previous receipt/hash binding,
exact previous camera, IDAT/encoded chunks, pixel RGB and orientation.
Never modify original, nor infer whole-tree visual quality from metrics.
"""
from pathlib import Path
from PIL import Image,ImageOps
import json,hashlib,struct,zlib,re,sys
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')

assert len(sys.argv)==6
slot=Path(sys.argv[1]);receipt_sha,geometry_sha,reopen_sha=sys.argv[2:5];baseline=Path(sys.argv[5])
F=slot/'frames';O=slot/'strict-critical-only-matched-profile';stem='v33-opaque-bed-f0474'
receipt=F/(stem+'.json');geom=F/(stem+'-source-geometry.json');raw=F/(stem+'.png')
assert sha(receipt)==receipt_sha and sha(geom)==geometry_sha
r=json.loads(receipt.read_text());g=json.loads(geom.read_text())
oldstem='v33-first-decline-f0474';oldpng=baseline/'strict-critical-only-matched-profile'/(oldstem+'-strict.png');oldproof=baseline/'strict-critical-only-matched-profile'/(oldstem+'-strict-proof.json')
oldreceipt=baseline/'frames'/(oldstem+'.json');oldgeom=baseline/'frames'/(oldstem+'-source-geometry.json')
assert sha(oldpng)=='e2f264b07d759879b7d35b8471214d429811fcb5efcc3c87b3fc3e0ef440190b'
assert sha(oldproof)=='113917586775456a9d4c19e31a46ea7b5735d62e557d7a6471e092eeece7bb7b'
assert sha(oldreceipt)=='b8e4fd7b904fa97fe2b8a9a44b9b149fd4c2c2b1024c37339b2151c14937e11c'
assert sha(oldgeom)=='13a41cf554db126f2afe303d4c9cd22bf99995946dfc112f5a9df5d21f9080c3'
a0=json.loads(oldreceipt.read_text());g0=json.loads(oldgeom.read_text());proof0=json.loads(oldproof.read_text())
assert r['native_source_sha256']=='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'and r['native_author_sha256']=='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf'
assert r['actual_current_native_stock_reopen_sha256']==reopen_sha and r['native_source_frame']==474 and r['raw_native_png_sha256']==sha(raw)and r['actual_geometry_receipt_sha256']==geometry_sha
assert r['actual_prior_render_receipt_sha256']==sha(oldreceipt)and r['actual_prior_geometry_sha256']==sha(oldgeom)and r['actual_prior_strict_png_sha256']==sha(oldpng)and r['actual_prior_strict_proof_sha256']==sha(oldproof)
assert g['native_source_sha256']==r['native_source_sha256'] and g['old_geometry_receipt_sha256']==sha(oldgeom)
for k,v in g['actual_all_original_f474_tree_values_exact'].items():assert v==g0[k]
for k in ('actual_render_camera_matrix','actual_render_camera_ortho_scale_m','dimensions','samples','native_denoising','native_seed','adaptive_sampling','motion_blur','film_transparent'):
 assert r[k]==a0[k],k
assert r['actual_previous_fixed_profile_plan_sha256']==a0['actual_fixed_profile_plan_sha256']and r['same_fixed_camera_and_render_config_for_both_source_versions']
assert r['source_objects_retained']==9915 and r['previous_source_objects']==9914 and r['one_new_opaque_annulus'] and not r['source_scene_saved']and r['source_actor_omissions']==0 and not r['source_mesh_or_actor_assignments_changed_during_render']
assert len(g['actual_ground_proof']['actual_f474_nine_forward_evaluated_triangle_bvh_hits'])==9
PAT=re.compile(rb'(?:/(?:workspace|home|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
assert not PAT.search(receipt.read_bytes()) and not PAT.search(geom.read_bytes())
sig=bytes.fromhex('89504e470d0a1a0a')
safe={b'IHDR',b'IDAT',b'IEND'};allowed={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME',b'pHYs',b'oFFs'}
def chunks(b):
 assert b.startswith(sig);i=8;cs=[]
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];k=b[i+4:i+8];v=b[i+8:i+8+n];j=i+12+n
  assert j<=len(b)and zlib.crc32(k+v)&0xffffffff==struct.unpack_from('>I',b,i+8+n)[0]
  cs.append((k,v,b[i:j]));i=j
 assert i==len(b)and cs[0][0]==b'IHDR'and cs[-1][0]==b'IEND'
 assert sum(k==b'IHDR'for k,v,x in cs)==sum(k==b'IEND'for k,v,x in cs)==1 and any(k==b'IDAT'for k,v,x in cs)
 return cs
def decoded(p):
 with Image.open(p)as im:
  im.load();ori=im.getexif().get(274,1);assert ori==1 and im.mode=='RGB'and im.size==(360,612)
  v=ImageOps.exif_transpose(im);assert v.mode=='RGB'and v.size==(360,612)
  return im.tobytes(),v.tobytes(),ori

a=chunks(raw.read_bytes());assert all(k in safe|allowed for k,v,b in a)
keep=[x for x in a if x[0]in safe];removed=[x for x in a if x[0]not in safe]
assert not O.exists()and not O.is_symlink();O.mkdir(mode=0o700)
strict=O/(stem+'-strict.png')
with strict.open('xb')as f:f.write(sig+b''.join(x[2]for x in keep))
b=chunks(strict.read_bytes());assert b==keep and all(k in safe for k,v,x in b)
old,old_oriented,ori=decoded(raw);new,new_oriented,new_ori=decoded(strict);assert old==new and old_oriented==new_oriented
previous,previous_oriented,previous_ori=decoded(oldpng);assert previous==previous_oriented and previous_ori==1 and h(previous)==proof0['decoded_RGB_sha256']
px=np.frombuffer(new,dtype='u1').astype('i2').reshape(612,360,3);prev=np.frombuffer(previous,dtype='u1').astype('i2').reshape(612,360,3);delta=abs(px-prev)
assert sha(raw)==r['raw_native_png_sha256']and sha(oldpng)==r['actual_prior_strict_png_sha256']
q=dict(scope='Exact actual current native f474 matched opaque-bed still derivative only, no image edit or recompression. Optical appearance and full lifecycle acceptance require human review.',native_source_sha256=r['native_source_sha256'],previous_source_sha256=r['previous_native_source_sha256'],native_source_frame=474,actual_camera_plan_sha256=r['actual_previous_fixed_profile_plan_sha256'],actual_native_receipt_sha256=receipt_sha,actual_native_geometry_sha256=geometry_sha,actual_native_stock_sha256=reopen_sha,exact_previous_strict_png_sha256=sha(oldpng),exact_previous_strict_proof_sha256=sha(oldproof),same_native_render_camera_and_settings_exact=True,original_raw_png_sha256=sha(raw),strict_png_sha256=sha(strict),strict_png_bytes=strict.stat().st_size,strict_chunk_whitelist=['IHDR','IDAT','IEND'],removed_counts={k.decode():sum(x[0]==k for x in removed)for k in sorted({x[0]for x in removed})},retained_encoded_chunks_crc_and_bytes_exact=True,IDAT_payload_sha256=h(b''.join(v for k,v,x in b if k==b'IDAT')),decoded_RGB_sha256=h(old),original_exif_orientation=ori,strict_default_orientation=new_ori,decoded_RGB_exact=True,oriented_RGB_exact=True,remaining_metadata_chunks=0,previous_current_true_RGB_pair_pixel_change_fraction=float(np.mean(np.max(delta,axis=2)>0)),previous_current_true_RGB_pair_mean_absolute_channel_delta=float(np.mean(delta)),not_visual_acceptance=True)
write(O/(stem+'-strict-proof.json'),q)
print('EXACT LOCAL STRICT JAC V33 OPAQUE BED MATCHED F474',sha(strict),sha(O/(stem+'-strict-proof.json')))
