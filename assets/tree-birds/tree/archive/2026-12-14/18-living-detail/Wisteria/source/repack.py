"""Recompress a Blender seekable Zstd file, preserving the native byte stream and grouping adjacent blocks."""
from pathlib import Path
import hashlib,struct,sys,zstandard as z
from tempfile import NamedTemporaryFile
def blockdata(fn):
 f=open(fn,'rb')
 f.seek(-9,2)
 n,opt,magic=struct.unpack('<IBI',f.read(9))
 assert n>0 and not opt and magic==0x8f92eab1
 f.seek(-17-8*n,2);end=f.tell()
 assert struct.unpack('<II',f.read(8))==(0x184d2a5e,n*8+9)
 blocks=[struct.unpack('<II',f.read(8)) for i in range(n)]
 assert sum(sz for sz,size in blocks)==end
 f.seek(0);z1=z.ZstdDecompressor()
 for sz,size in blocks:
  data=z1.decompress(f.read(sz));assert len(data)==size
  yield data
 f.close()
def frames(fn):
 batch=[]
 for data in blockdata(fn):
  batch.append(data)
  if len(batch)>=16:
   yield b''.join(batch)
   batch=[]
 if batch:yield b''.join(batch)
p=Path(sys.argv[1]);level=int(sys.argv[2]) if len(sys.argv)>2 else 19
a=hashlib.sha256();b=hashlib.sha256()
with NamedTemporaryFile(dir=p.parent,prefix='repack-',delete=False) as out:
 q=Path(out.name)
 params=z.ZstdCompressionParameters.from_level(level,window_log=25)
 z2=z.ZstdCompressor(compression_params=params)
 blocks=[]
 for data in frames(p):
  a.update(data);bit=z2.compress(data)
  out.write(bit);blocks.append(struct.pack('<II',len(bit),len(data)))
 n=len(blocks)
 out.write(struct.pack('<II',0x184d2a5e,n*8+9)+b''.join(blocks)+struct.pack('<IBI',n,0,0x8f92eab1))
for data in blockdata(q):b.update(data)
assert a.digest()==b.digest()
print('Losslessly repacked',p.name,'level',level,'bytes',p.stat().st_size,'->',q.stat().st_size,'content',a.hexdigest())
q.chmod(0o644);q.replace(p)
