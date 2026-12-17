"""Stream a native Blender envelope; validate its exact decoded file and no host paths."""
from pathlib import Path
import sys,hashlib,struct,json
import zstandard as z
master=Path(sys.argv[1]);receipt=Path(sys.argv[2])
author=json.loads(receipt.read_text());out=Path(sys.argv[3])
assert not out.exists()
with master.open('rb')as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()==author['master_sha256']
 f.seek(-9,2);fr,flag,magic=struct.unpack('<IBI',f.read(9));assert flag==0 and magic==0x8F92EAB1 and 0<fr<4096
 f.seek(-17-8*fr,2);body=f.tell()
 assert struct.unpack('<II',f.read(8))==(0x184d2a5e,8*fr+9)
 seq=[struct.unpack('<II',f.read(8))for _ in range(fr)];assert sum(a for a,b in seq)==body
 patterns={'workspace_root':b'/workspace/','executor_home':b'/home/agent/','local_home':b'/home/arafat/','windows_home':b'C:\\Users\\','file_scheme':b'file:///','sandbox_scheme':b'sandbox:/','ssh_id_path':b'/.ssh/id_'}
 counts={k:0 for k in patterns}
 native=hashlib.sha256();d=z.ZstdDecompressor();f.seek(0);tail=b''
 for k,(cmp,aw) in enumerate(seq):
  data=d.decompress(f.read(cmp));assert len(data)==aw
  if k==0:assert data.startswith(b'BLENDER')
  native.update(data)
  both=tail+data
  for key,s in patterns.items():
   counts[key]+=both.count(s)-tail.count(s)
  tail=data[-100:]
 assert all(v==0 for v in counts.values()),counts
o=dict(packed_sha256=author['master_sha256'],bytes=master.stat().st_size,decoded_sha256=native.hexdigest(),decoded_bytes=sum(v for _,v in seq),independent_frames=fr,host_path_matches=counts)
out.write_text(json.dumps(o,indent=2)+'\n')
print(json.dumps(o),flush=True)
