"""Remove local Blender File metadata without changing native image bytes."""
import hashlib,json,struct,sys,zlib
from pathlib import Path
root=Path(sys.argv[1]);h=lambda b:hashlib.sha256(b).hexdigest()
N=0
for group in ('whole','phone','floor','detail','old-wall','old-phone','old-floor','old-detail'):
 D=root/group;k=D/(group+'.json');x=json.loads(k.read_text())
 for q in x['frames']:
  p=D/q['file'];b=p.read_bytes();assert h(b)==q['sha256'] and b.startswith(b'\x89PNG\r\n\x1a\n')
  parts=[];trace=[];new=[];off=8
  while off<len(b):
   n,t=struct.unpack('>I4s',b[off:off+8]);j=off+12+n;data=b[off+8:j-4]
   assert zlib.crc32(t+data)==struct.unpack('>I',b[j-4:j])[0]
   if t==b'IDAT':trace.append(data)
   if not(t in (b'tEXt',b'iTXt',b'zTXt') and data.split(b'\0',1)[0]==b'File'):
    parts.append(b[off:j]);
    if t==b'IDAT':new.append(data)
   off=j
  assert trace==new and trace and off==len(b)
  a=b[:8]+b''.join(parts)
  if a!=b:p.write_bytes(a);q['sha256']=h(a);N+=1
 k.write_text(json.dumps(x,indent=2,ensure_ascii=False))
 print('Portable native exposures',group,len(x['frames']))
print('Local file stamps removed; original IDAT retained:',N)
