"""Audit the exact decoded native bytes in bounded memory; never rewrite an editable."""
import hashlib,json,subprocess,sys
from pathlib import Path
scan={b'/home/':'host home path',b'/Users/':'host home path',b'/workspace/':'workspace path',b'/tmp/':'temporary path',b'/Volumes/':'host volume',b'libfile_':'Library identifier',b'github_pat_':'token pattern',b'PRIVATE KEY-----':'private key pattern'}
keep=max(map(len,scan))-1
checks=[]
for path in map(Path,sys.argv[1:]):
 found=set();tail=b'';l=0;d=hashlib.sha256()
 with subprocess.Popen(['zstd','-qdc',str(path)],stdout=subprocess.PIPE)as p:
  for chunk in iter(lambda:p.stdout.read(1048576),b''):
   l+=len(chunk);d.update(chunk);buf=tail+chunk
   found.update(k for b,k in scan.items()if b in buf);tail=buf[-keep:]
  assert p.wait()==0 and l>0
 assert not found,(path.name,sorted(found))
 with path.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 checks.append(dict(filename=path.name,bytes=path.stat().st_size,sha256=h,decoded_bytes=l,decoded_sha256=d.hexdigest(),host_or_private_patterns_found=[]))
print(json.dumps(dict(scope='Streamed decoded Blender contents with overlap for exact pattern scanning. No published byte changed.',files=checks),indent=2))
