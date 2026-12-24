"""Remove only native PNG textual/EXIF/timestamp metadata; prove unchanged IDAT and native pixels."""
import hashlib,struct,zlib,io,json,sys
from pathlib import Path
from PIL import Image
MAGIC=b'\x89PNG\r\n\x1a\n';REMOVED={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME'}
SAFE={b'IHDR',b'PLTE',b'IDAT',b'IEND',b'pHYs',b'oFFs',b'sRGB',b'cHRM',b'gAMA',b'iCCP',b'tRNS',b'sBIT',b'bKGD'}
sha=lambda b:hashlib.sha256(b).hexdigest()
def chunks(d):
 assert d[:8]==MAGIC;i=8;rs=[]
 while i<len(d):
  length,k=struct.unpack_from('>I4s',d,i);end=i+12+length;assert end<=len(d);raw=d[i:end];v=raw[8:-4]
  assert zlib.crc32(k+v)&0xffffffff==struct.unpack_from('>I',raw,len(raw)-4)[0]
  rs.append((k,v,raw));i=end
  if k==b'IEND':assert i==len(d);break
 assert rs[0][0]==b'IHDR' and rs[-1][0]==b'IEND' and any(k==b'IDAT'for k,_,_ in rs)
 return rs

def neutralize(data):
 r=chunks(data);assert all(k in SAFE or k in REMOVED for k,_,_ in r),[k for k,_,_ in r if k not in SAFE and k not in REMOVED]
 out=MAGIC+b''.join(raw for k,v,raw in r if k not in REMOVED);q=chunks(out);assert q==[row for row in r if row[0]not in REMOVED]
 raw_idat=b''.join(v for k,v,_ in r if k==b'IDAT');clean_idat=b''.join(v for k,v,_ in q if k==b'IDAT');assert raw_idat==clean_idat
 # Removing EXIF cannot change an explicit orientation here; check actual complete decoded pixels independently.
 with Image.open(io.BytesIO(data))as im,Image.open(io.BytesIO(out))as cl:
  im.load();cl.load();assert im.getexif().get(274,1)==1 and im.size==cl.size and im.mode==cl.mode=='RGB' and im.tobytes()==cl.tobytes()
  dims=im.size;pix=sha(im.tobytes())
 # All retained nonpixel chunks are from the explicit whitelist; never allow a private path in a retained text profile.
 for k,v,_ in q:
  if k not in (b'IDAT',b'IHDR',b'IEND'):
   for marker in (b'/workspace/',b'/home/agent/',b'file:///',b'/Users/'):
    assert marker not in v
 proof=dict(raw_bytes=len(data),raw_sha256=sha(data),clean_bytes=len(out),clean_sha256=sha(out),native_pixel_sha256=pix,width=dims[0],height=dims[1],removed_metadata_chunk_types=sorted({k.decode()for k,_,_ in r if k in REMOVED}),compressed_idat_sha256=sha(raw_idat),all_retained_chunks_byte_identical=True,decoded_native_pixels_identical=True,raw_png_unchanged=True)
 return out,proof
if __name__=='__main__':
 src,dst,receipt=map(Path,sys.argv[1:]);a=src.read_bytes();clean,p=neutralize(a)
 with dst.open('xb')as f:f.write(clean)
 assert src.read_bytes()==a and dst.read_bytes()==clean
 with receipt.open('x')as f:json.dump(p,f,indent=2);f.write('\n')
 print(json.dumps(p,indent=2))
