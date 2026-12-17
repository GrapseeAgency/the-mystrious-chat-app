"""Independent seekable stream, destination hash and cross-chunk privacy check."""
from pathlib import Path
import json,struct,hashlib,sys
import zstandard as Z
A=Path(sys.argv[1]);R=json.loads(Path(sys.argv[2]).read_text())
with A.open('rb')as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
assert R['archive_sha256']==actual and R['bytes']==A.stat().st_size<104857600
prefix=tuple(b'/'+p+b'/'for p in [b'workspace',b'home/agent',b'mnt/data',b'dev/shm',b'tmp',b'Users',b'var/tmp'])+(bytes((92,))+b'Users'+bytes((92,)),b'ccar'+b'env_',b'lib'+b'file_')
with A.open('rb')as f:
 f.seek(-9,2);n,bits,magic=struct.unpack('<IBI',f.read(9))
 assert bits==0 and magic==0x8f92eab1
 f.seek(-17-8*n,2)
 assert struct.unpack('<II',f.read(8))==(0x184d2a5e,8*n+9)
 t=[struct.unpack('<II',f.read(8)) for _ in range(n)]
 assert sum(x for x,_ in t)==A.stat().st_size-17-8*n
 f.seek(0);out=hashlib.sha256();z=Z.ZstdDecompressor();last=b''
 for k,(a,b)in enumerate(t):
  data=z.decompress(f.read(a),max_output_size=b);assert len(data)==b
  if k==0:assert data.startswith(b'BLENDER')
  assert not any(p in last+data for p in prefix),(k,'Unexpected private path')
  last=data[-max(map(len,prefix)):]
  out.update(data)
assert out.hexdigest()==R['native_uncompressed_sha256']
print('Native portable and host-path validation:',actual,out.hexdigest())
