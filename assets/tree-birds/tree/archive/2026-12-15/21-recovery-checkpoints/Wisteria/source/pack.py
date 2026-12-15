"""Lossless seekable zstd for Blender 4.3. No data blocks rewritten."""
from pathlib import Path
import hashlib,struct,sys,zstandard as z,json,resource
def blocks(path):
 with path.open('rb')as f:
  f.seek(-9,2);n,opt,magic=struct.unpack('<IBI',f.read(9))
  assert n>0 and not opt and magic==0x8f92eab1
  f.seek(-17-n*8,2);end=f.tell()
  assert struct.unpack('<II',f.read(8))==(0x184d2a5e,n*8+9)
  index=[struct.unpack('<II',f.read(8))for _ in range(n)]
  assert sum(x for x,_ in index)==end
  f.seek(0)
  for a,b in index:
   decoded=z.ZstdDecompressor().decompress(f.read(a));assert len(decoded)==b
   yield decoded
def groups(path):
 buf=bytearray()
 for i,block in enumerate(blocks(path)):
  buf.extend(block)
  if (i+1)%32==16:
   yield buf
   buf=bytearray()
 if buf:yield buf
def hashfile(p):
 with p.open('rb')as f:
  return hashlib.file_digest(f,'sha256').hexdigest()
source,output,cache=map(Path,sys.argv[1:4])
assert source!=output
cache.mkdir(exist_ok=True)
old=hashlib.sha256();new=hashlib.sha256()
index=[];opts=[]
with output.open('xb')as out:
 for i,group in enumerate(groups(source)):
  old.update(group);dig=hashlib.sha256(group).hexdigest()
  level=21 if i<=3 or i>=6 else 20
  chain=25 if level==21 else 24
  key=cache/f'{dig}.{level}.{chain}.zstd'
  if key.exists():data=key.read_bytes()
  else:
   params=z.ZstdCompressionParameters.from_level(level,window_log=26,chain_log=chain)
   data=z.ZstdCompressor(compression_params=params).compress(group)
   key.write_bytes(data)
  out.write(data);index.append((len(data),len(group)))
  opts.append([level,chain])
  print(i,len(group),len(data),out.tell(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
  del data,group
 n=len(index)
 out.write(struct.pack('<II',0x184d2a5e,n*8+9))
 for a,b in index:out.write(struct.pack('<II',a,b))
 out.write(struct.pack('<IBI',n,0,0x8f92eab1))
for part in blocks(output):new.update(part)
assert old.digest()==new.digest()
result=dict(master_sha256=hashfile(output),original_sha256=hashfile(source),decoded_sha256=old.hexdigest(),packed_bytes=output.stat().st_size,native_save_bytes=source.stat().st_size,frames=index,level_chain=opts,zstd=z.__version__,note='Decoded bytes from both Blender saves hash identically.')
print(result,flush=True)
output.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
