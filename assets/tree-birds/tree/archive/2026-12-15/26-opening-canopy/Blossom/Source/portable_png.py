"""Remove Blender's local File stamp from finished PNGs; preserve every IDAT byte."""
import struct,zlib,sys,json,hashlib
from pathlib import Path
root=Path(sys.argv[1]).resolve()
h=lambda b:hashlib.sha256(b).hexdigest()
N=0
for folder,mode in [('Before','pair'),('Studio','still'),('Portrait','portrait'),('Portrait-Before','profile-pair')]:
 d=root/folder;k=d/(mode+'.json');meta=json.loads(k.read_text())
 for entry in meta['frames']:
  p=d/entry['file'];b=p.read_bytes()
  assert b[:8]==b'\x89PNG\r\n\x1a\n' and h(b)==entry['sha256']
  ofs=8;keep=[];old_idat=[];new_idat=[]
  while ofs<len(b):
   n,tag=struct.unpack('>I4s',b[ofs:ofs+8]);end=ofs+n+12
   q=b[ofs+8:end-4]
   assert zlib.crc32(tag+q)==struct.unpack('>I',b[end-4:end])[0]
   if tag==b'IDAT':old_idat.append(q)
   if not(tag in (b'tEXt',b'zTXt',b'iTXt') and q.split(b'\x00',1)[0]==b'File'):
    keep.append(b[ofs:end])
    if tag==b'IDAT':new_idat.append(q)
   ofs=end
  assert ofs==len(b) and old_idat==new_idat and old_idat
  restored=b[:8]+b''.join(keep)
  if restored!=b:
   p.write_bytes(restored); N+=1
   entry['sha256']=h(restored)
 k.write_text(json.dumps(meta,indent=2,ensure_ascii=False))
 print('Portable',len(meta['frames']),mode,'PNGs')
print('Local stamps removed:',N,'All scanline data byte-identical.')
