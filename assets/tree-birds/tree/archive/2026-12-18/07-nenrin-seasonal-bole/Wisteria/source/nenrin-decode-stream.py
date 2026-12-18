import hashlib,json,sys,zstandard as z
from pathlib import Path
p=Path(sys.argv[1]); i=json.loads(Path(sys.argv[2]).read_text())
a=hashlib.sha256();size=0; tail=b''
names={b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/Users/',b'/mnt/',b'C:\\Users\\',b'github_pat_',b'ghp_',b'/etc/.env'}
with p.open('rb')as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()==i['master_sha256']
with p.open('rb')as f:
 with z.ZstdDecompressor().stream_reader(f,read_across_frames=True)as s:
  while k:=s.read(2097152):
   a.update(k);size+=len(k);c=tail+k
   marks=sorted(set(p for p in names if p in c))
   assert not marks,(size,marks)
   tail=c[-96:]
assert size==sum(x[1]for x in i['chunks'])and a.hexdigest()==i['decoded_sha256']==i['original_sha256']
print('DECODE AND PRIVATE PATH SCAN PASS',size,a.hexdigest())
