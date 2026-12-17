"""Confirm lossless packing and no inherited private workstation paths in our deliverable."""
from pathlib import Path
import hashlib,json,sys,re
from compress import frames
import zstandard as z
p=Path(sys.argv[1])
assert p.is_file()
o=json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else None
security=dict(workspace=(b"/"+b"workspace"+b"/"),home=b"/home/",root=b"/root/",temporary=b"/tmp/",mac=b"/Users/",mount=b"/mnt/",win=bytes([67,58,92])+b"Users"+bytes([92]),token=(b"github"+b"_pat_"),token_short=(b"gh"+b"p_"),dotenv=b"/etc/.env")
m={};seen=0
state=hashlib.sha256();last=b''
for chunk in frames(p):
    state.update(chunk)
    for name,example in security.items():
        i=chunk.find(example)
        if i>=0 or example in last+chunk[:96]:
            m.setdefault(name,[]).append(seen+i if i>=0 else seen)
    seen+=len(chunk);last=chunk[-96:]
if o is not None:
    assert seen==sum(x[1] for x in o['chunks']) and state.hexdigest()==o['decoded_sha256']
    with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==o['master_sha256']
assert not m,m
# Blender's streaming reader must accept the window as well as the
# independent one-shot decoder. This detects frames over its window limit.
if o is not None:
    streamed=hashlib.sha256()
    with p.open('rb')as f:
        with z.ZstdDecompressor().stream_reader(f,read_across_frames=True) as reader:
            while b:=reader.read(2**22):streamed.update(b)
    assert streamed.digest()==state.digest()
print('DECODE AND PRIVATE PATH SCAN PASS',seen,state.hexdigest(),flush=True)
