"""Optional final Zstandard pass for the single-file repository limit.
The native scene and all bytes represented in it must remain identical.
Read a copy in scratch; never run in the frozen archive."""
from pathlib import Path
from tempfile import NamedTemporaryFile
import hashlib,struct,sys,zstandard as z
def index(path):
 with path.open('rb')as f:
  f.seek(-9,2);n,opt,mark=struct.unpack('<IBI',f.read(9))
  assert n and not opt and mark==0x8f92eab1
  f.seek(-17-n*8,2);total=f.tell()
  assert struct.unpack('<II',f.read(8))==(0x184d2a5e,8*n+9)
  pairs=[struct.unpack('<II',f.read(8))for i in range(n)]
  assert sum(q for q,_ in pairs)==total
 return pairs
def decoded_hash(path):
 hashobj=hashlib.sha256()
 with path.open('rb')as f:
  for a,b in index(path):
   buf=z.ZstdDecompressor().decompress(f.read(a))
   assert len(buf)==b
   hashobj.update(buf)
 return hashobj.hexdigest()
from tempfile import TemporaryDirectory
from resource import getrusage,RUSAGE_SELF
src=Path(sys.argv[1]);old=decoded_hash(src)
pairs=index(src);estimate=src.stat().st_size
# Try the structured regions before the much less compressible poses.
def collapse(src,i):
 a,b=pairs[i];c,d=pairs[i+1];offset=sum(n for n,q in pairs[:i])
 with src.open('rb')as source:
  payload=bytearray(b+d)
  for seek,x,y in [(offset,0,b),(offset+a,b,d)]:
   source.seek(seek)
   with z.ZstdDecompressor().stream_reader(source,closefd=False)as r:
    count=r.readinto(memoryview(payload)[x:x+y]);assert count==y
 kw={'chain_log':24}if a+c>13000000 else {}
 params=z.ZstdCompressionParameters.from_level(20,window_log=26,**kw)
 return z.ZstdCompressor(compression_params=params).compress(payload)
def transfer(reader,out,count):
 while count:
  buf=reader.read(min(262144,count));assert buf
  out.write(buf);count-=len(buf)
with TemporaryDirectory(dir=src.parent,prefix='blocks-')as folder:
 changes={}
 for i in (1,3,5,11,13,9,7):
  if estimate<=104853000:break
  if i+1>=len(pairs):continue
  a,b=pairs[i];c,d=pairs[i+1]
  enc=collapse(src,i);saving=a+c+8-len(enc)
  if saving>0:
   p=Path(folder)/str(i)
   p.write_bytes(enc);changes[i]=(p,len(enc),b+d);estimate-=saving
  del enc
  print('Blocks',i,i+1,'saving',saving,'estimated size',estimate,'peak KiB',getrusage(RUSAGE_SELF).ru_maxrss,flush=True)
 with NamedTemporaryFile(dir=src.parent,prefix='compact-',delete=False)as out,src.open('rb')as source:
  tmp=Path(out.name);new=[];i=0
  while i<len(pairs):
   if i in changes:
    p,n,unc=changes[i]
    with p.open('rb')as fh:transfer(fh,out,n)
    source.seek(pairs[i][0]+pairs[i+1][0],1)
    new.append((n,unc));i+=2
   else:
    a,b=pairs[i];transfer(source,out,a);new.append((a,b));i+=1
  n=len(new)
  out.write(struct.pack('<II',0x184d2a5e,n*8+9))
  for row in new:out.write(struct.pack('<II',*row))
  out.write(struct.pack('<IBI',n,0,0x8f92eab1))
assert decoded_hash(tmp)==old and tmp.stat().st_size==estimate
print('Verified',old,estimate,'compressed bytes',n,'blocks',flush=True)
tmp.chmod(0o644);tmp.replace(src)
