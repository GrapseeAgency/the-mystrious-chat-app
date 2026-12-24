"""Fixed native-film clock and privacy-safe PNG receipt verification, no bpy dependency."""
import hashlib,json,struct,zlib
from pathlib import Path
N=448;FPS=16;W=360;H=640
PNG_CAP=1024**2
SCENES={
 'rising-sun-redbud':{'stem':'Rising-Sun-Redbud-Living-Tree-v1','sha256':'abe78ee5e3f1f5f98d3ea796870fc1d2432b53da09ba0e44dc63834b9a102112','bytes':25397508},
 'copper-beech':{'stem':'Copper-Beech-Living-Tree-v1','sha256':'28acab06e1ef3eed8d6f514253b6ceb9e04453fcceb1d168f41c999a3e20192d','bytes':32508947}}
def require(b,m):
 if not b:raise RuntimeError(m)
def frame(i):
 require(type(i) is int and 0<=i<N,'native sample out of range')
 return 1+(3*i+1)//2
def sha(data):return hashlib.sha256(data).hexdigest()
def hash_file(p):
 require(p.is_file() and not p.is_symlink(),'regular pinned file expected')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def json_new(path,data):
 with path.open('x') as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
def png_clean(raw):
 require(len(raw)<=PNG_CAP and raw.startswith(b'\x89PNG\r\n\x1a\n'),'bad PNG signature or bounded size')
 out=bytearray(raw[:8]);pos=8;idat=bytearray();state=0
 while pos<len(raw):
  require(pos+12<=len(raw),'short PNG chunk')
  n=struct.unpack_from('>I',raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+n
  require(end<=len(raw) and all((65<=c<=90) or (97<=c<=122) for c in kind),'invalid chunk')
  require(zlib.crc32(raw[pos+4:end-4])==struct.unpack_from('>I',raw,end-4)[0],'PNG CRC mismatch')
  if kind==b'IHDR':
   require(state==0 and pos==8 and n==13 and struct.unpack_from('>IIBBBBB',raw,pos+8)==(W,H,8,2,0,0,0),'exact 360x640 8-bit RGB noninterlaced input required')
   state=1
  elif kind==b'IDAT':
   require(state in (1,2) and n>0,'nonconsecutive native IDAT')
   state=2;idat.extend(raw[pos+8:end-4])
  elif kind==b'IEND':
   require(state in (2,3) and n==0 and end==len(raw),'PNG is incomplete or has trailing data')
   state=4
  else:
   require(state in (1,2,3) and kind[0]&32,'abnormal unknown critical chunk')
   if state==2:state=3
  if kind in (b'IHDR',b'IDAT',b'IEND'):out.extend(raw[pos:end])
  pos=end
  if kind==b'IEND':break
 require(state==4 and len(idat)>0,'missing IHDR/IDAT/IEND')
 de=zlib.decompressobj();raster=de.decompress(idat,H*(1+3*W)+1)
 require(de.eof and not de.unconsumed_tail and not de.unused_data and len(raster)==H*(1+3*W),'invalid bounded exact RGB raster')
 require(all(raster[j*(1+3*W)]<5 for j in range(H)),'invalid native PNG row filter')
 return bytes(out),sha(idat),sha(raster)
def verify_native_receipt(row,slug,i,img):
 spec=SCENES[slug]
 require(row['index']==i and row['sourceFrame']==frame(i) and row['sourceSHA256']==spec['sha256']
    and row['resolution']==[W,H] and row['samples']==16 and row['renderer']=='Cycles CPU OIDN'
    and row['actualNativeRender'] is True,'wrong native frame identity')
 require(img.is_file() and not img.is_symlink(),'missing regular sanitized frame')
 raw=img.read_bytes();clean,idat,raster=png_clean(raw)
 require(clean==raw and row['sanitizedPNG_SHA256']==sha(raw) and row['exactIDAT_SHA256']==idat and row['filteredRasterSHA256']==raster,
    'sanitized image/IDAT/raster receipt mismatch')
 return len(raw),sha(raw)
