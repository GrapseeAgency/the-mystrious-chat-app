"""Compressed native path-pattern check; doesn't normalize or write a .blend."""
from pathlib import Path
import subprocess,sys,json,hashlib
B={b'/home/':'host home path',b'/Users/':'host home path',b'/workspace/':'workspace path',b'/tmp/':'temporary path',b'/Volumes/':'host volume',b'libfile_':'library token',b'github_pat_':'credential form',b'PRIVATE KEY-----':'private key format'}
J=[]
for p in map(Path,sys.argv[1:]):
 d=subprocess.check_output(['zstd','-dqc',str(p)])
 found=[q for k,q in B.items() if k in d];assert not found,(p.name,found)
 with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 J.append(dict(filename=p.name,bytes=p.stat().st_size,decompressed_bytes=len(d),sha256=h,host_or_private_patterns_found=found))
print(json.dumps(dict(scope='Exact decompressed native path patterns checked without changing the release bytes',files=J),indent=2))
