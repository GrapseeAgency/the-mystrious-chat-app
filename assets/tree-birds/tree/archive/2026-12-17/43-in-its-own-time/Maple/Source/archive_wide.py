"""Lossless reblocking into seekable zstd; native bytes are preserved."""
from pathlib import Path
import sys,struct,json,hashlib
import zstandard as z
a,b,report=map(lambda x:Path(x).resolve(),sys.argv[1:4])
level=int(sys.argv[4])if len(sys.argv)>4 else 15
target_mib=int(sys.argv[5])if len(sys.argv)>5 else 16
target=target_mib*1024*1024
H=hashlib.sha256;before=H();after=H()
dec=z.ZstdDecompressor();enc=z.ZstdCompressor(level=level)
frames=[]
def write(o,data):
    assert b'/'+b'workspace'+b'/' not in data
    before.update(data);block=enc.compress(data)
    assert dec.decompress(block,max_output_size=len(data))==data
    frames.append((len(block),len(data)));o.write(block)
def table(f):
    f.seek(-9,2);n,bits,magic=struct.unpack('<IBI',f.read(9))
    assert bits==0 and magic==0x8f92eab1
    f.seek(-17-8*n,2);bound=f.tell()
    assert struct.unpack('<II',f.read(8))==(0x184d2a5e,8*n+9)
    index=[struct.unpack('<II',f.read(8))for _ in range(n)]
    assert sum(a for a,b in index)==bound
    f.seek(0);return index
with a.open('rb')as i,b.open('xb')as o:
    data=bytearray()
    for size,plain in table(i):
        x=dec.decompress(i.read(size),max_output_size=plain)
        assert len(x)==plain
        data.extend(x)
        if len(data)>=target:
            write(o,data[:target]);del data[:target]
    if data:write(o,data)
    o.write(struct.pack('<II',0x184d2a5e,8*len(frames)+9))
    for entry in frames:o.write(struct.pack('<II',*entry))
    o.write(struct.pack('<IBI',len(frames),0,0x8f92eab1))
with b.open('rb')as i:
    confirmed=table(i)
    assert confirmed==frames
    for j,(size,plain) in enumerate(confirmed):
        x=dec.decompress(i.read(size),max_output_size=plain)
        assert len(x)==plain
        if j==0:assert x.startswith(b'BLENDER')
        after.update(x)
assert before.digest()==after.digest()
rec=dict(input_sha256=H(a.read_bytes()).hexdigest(),archive_sha256=H(b.read_bytes()).hexdigest(),native_uncompressed_sha256=after.hexdigest(),
         bytes=b.stat().st_size,compression_level=level,chunk_target_mib=target_mib,frames=len(frames))
report.write_text(json.dumps(rec,indent=2))
print(json.dumps(rec),flush=True)
assert rec['bytes']<104857600
