"""Lossless native packed .blend, no duplicate raw or compression cache."""
import sys,json,hashlib,struct
from pathlib import Path
import zstandard as z
from compress import frames,digest
i,o,receipt=map(Path,sys.argv[1:4])
assert i.is_file()and not o.exists()and not receipt.exists()and i.resolve()!=o.resolve()
raw=i.read_bytes()
assert raw[:7]==b'BLENDER' and 420000000<len(raw)<520093696,(raw[:16],len(raw))
assert z.ZSTD_VERSION==(1,5,7) and z.__version__=='0.25.0'
raw_hash=hashlib.sha256(raw).hexdigest();n=len(raw)
param=dict(window_log=27,chain_log=25,enable_ldm=1,ldm_hash_log=24)
enc=z.ZstdCompressor(compression_params=z.ZstdCompressionParameters.from_level(22,**param)).compress(raw)
del raw
l=len(enc)
with o.open('xb')as f:
 f.write(enc);f.write(struct.pack('<II',0x184d2a5e,17));f.write(struct.pack('<II',l,n));f.write(struct.pack('<IBI',1,0,0x8f92eab1))
del enc
h=hashlib.sha256()
for b in frames(o):h.update(b)
assert h.hexdigest()==raw_hash
q=dict(master_sha256=digest(o),original_sha256=digest(i),decoded_sha256=h.hexdigest(),pack_bytes=o.stat().st_size,
       native_save_bytes=i.stat().st_size,zstd=z.__version__,chunks=[[l,n]],mode='far-no-cache',
       group_budget=520093696,settings=dict(level=22,**param))
receipt.write_text(json.dumps(q,indent=2)+'\n')
assert o.stat().st_size<104857600,q
print('PACKED UTSUROI WITH EXACT DECODED BYTES',q,flush=True)
