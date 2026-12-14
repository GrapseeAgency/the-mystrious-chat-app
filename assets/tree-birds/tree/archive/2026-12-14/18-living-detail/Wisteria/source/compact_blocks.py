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
src=Path(sys.argv[1])
old=decoded_hash(src)
pairs=index(src)
estimate=src.stat().st_size
combos={1,3,5,7,9,11,13}
pack=z.ZstdCompressor(compression_params=z.ZstdCompressionParameters.from_level(20,window_log=26))
with NamedTemporaryFile(dir=src.parent,prefix='compact-',delete=False)as out,src.open('rb')as source:
 tmp=Path(out.name);new=[];i=0
 while i<len(pairs):
  if i in combos and i+1<len(pairs) and estimate>104725000:
   a,b=pairs[i];c,d=pairs[i+1]
   original=source.read(a+c)
   payload=z.ZstdDecompressor().decompress(original[:a])+z.ZstdDecompressor().decompress(original[a:])
   assert len(payload)==b+d
   small=pack.compress(payload);del payload
   saving=len(original)+8-len(small)
   print('Blocks',i,i+1,'saving',saving,'estimated size',estimate-max(0,saving),flush=True)
   if saving>0:
    out.write(small);new.append((len(small),b+d))
    estimate-=saving
   else:
    out.write(original);new.extend(pairs[i:i+2])
   del original,small
   i+=2
  else:
   a,b=pairs[i];out.write(source.read(a));new.append((a,b));i+=1
 n=len(new)
 out.write(struct.pack('<II',0x184d2a5e,n*8+9))
 for row in new:out.write(struct.pack('<II',*row))
 out.write(struct.pack('<IBI',n,0,0x8f92eab1))
assert decoded_hash(tmp)==old and tmp.stat().st_size==estimate
print('Verified',old,estimate,'compressed bytes',n,'blocks',flush=True)
tmp.chmod(0o644);tmp.replace(src)
