"""Strict critical-only exact PNG local derivative for actual native provisional Jacaranda V3.2 fixed profile.
No image generation, crop, color change or recompression. Keep original and every IDAT byte.
Run only if actual native local receipt and parent-aware geometry proof exist and match.
"""
from pathlib import Path
from PIL import Image,ImageOps
import json,hashlib,struct,zlib,re,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
assert len(sys.argv)==7
slot=Path(sys.argv[1]);shot=sys.argv[2];frame=int(sys.argv[3]);receipt_sha,geometry_sha,plan_sha=sys.argv[4:7]
slices={'first-decline':[451,462,474],'second-decline':[702,726,774],'first-crop':[510,594,774]}
assert shot in slices and frame in slices[shot]
stem='%s-f%04d'%(shot,frame);F=slot/'frames';O=slot/'strict-critical-only-fixed-profile'
receipt=F/(stem+'.json');geom=F/(stem+'-source-geometry.json');raw=F/(stem+'.png')
assert sha(receipt)==receipt_sha and sha(geom)==geometry_sha
r=json.loads(receipt.read_text());g=json.loads(geom.read_text())
assert r['shot']==shot and r['native_source_frame']==frame and r['actual_fixed_profile_plan_sha256']==plan_sha
assert r['native_source_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['raw_native_png_sha256']==sha(raw) and r['actual_geometry_receipt_sha256']==geometry_sha and r['dimensions']==[360,612]
assert g['actual_full_source_plan_gate_counts_reproduced']and g['actual_source_actors']==9914 and g['actual_tracked_source_actors']==9894 and g['actual_native_shared_leaf_donor_count']==7
assert r['source_actor_omissions']==0 and not r['source_scene_saved'] and not r['source_mesh_or_actor_assignments_changed']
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
assert sha(raw)==r['raw_native_png_sha256']
q=dict(scope='Actual exact local native first/current crop or stagger baseline fixed whole-profile PNG, not recompressed/image-edited. Critical image stream retained exactly, all ancillary metadata removed and orientation/RGB pixels independently equal. Original native files untouched. No finished film or visual quality certification.',shot_id=shot,native_source_frame=frame,source_master_sha256=r['native_source_sha256'],actual_camera_plan_sha256=plan_sha,actual_native_receipt_sha256=receipt_sha,actual_native_geometry_sha256=geometry_sha,original_raw_png_sha256=sha(raw),strict_png_sha256=sha(strict),strict_png_bytes=strict.stat().st_size,strict_chunk_whitelist=['IHDR','IDAT','IEND'],removed_counts={k.decode():sum(x[0]==k for x in removed)for k in sorted({x[0]for x in removed})},retained_encoded_chunks_crc_and_bytes_exact=True,IDAT_payload_sha256=h(b''.join(v for k,v,x in b if k==b'IDAT')),decoded_RGB_sha256=h(old),original_exif_orientation=ori,strict_default_orientation=new_ori,decoded_RGB_exact=True,oriented_RGB_exact=True,remaining_metadata_chunks=0)
write(O/(stem+'-strict-proof.json'),q)
print('EXACT LOCAL STRICT JAC V3.2 FIXED PROFILE',frame,sha(strict),sha(O/(stem+'-strict-proof.json')))
