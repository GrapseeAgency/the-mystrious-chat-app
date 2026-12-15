"""Repack seekable Blender zstd without changing native data other than one save path field."""
from pathlib import Path
import hashlib,struct,sys,json
import zstandard as z
source,target,receipt=map(lambda p:Path(p).resolve(),sys.argv[1:4])
level=int(sys.argv[4])if len(sys.argv)>4 else 12
assert source.exists() and not target.exists()
outer=hashlib.sha256(); original=hashlib.sha256(); corrected=hashlib.sha256(); recheck=hashlib.sha256()
save_path=str(source).encode()
archive_path=('./'+target.name).encode()
matches=0
# A Blender database can store the last absolute working-file path in
# a fixed-width field. Shorten/zero only that NUL-terminated field.
assert len(save_path)>len(archive_path)
with source.open('rb') as inp,target.open('xb') as out:
    inp.seek(-9,2);n,bits,magic=struct.unpack('<IBI',inp.read(9))
    assert bits==0 and magic==0x8f92eab1
    inp.seek(-17-8*n,2);bound=inp.tell()
    assert struct.unpack('<II',inp.read(8))==(0x184d2a5e,8*n+9)
    index=[struct.unpack('<II',inp.read(8))for _ in range(n)]
    assert sum(a for a,b in index)==bound
    idx=[];inp.seek(0)
    dec=z.ZstdDecompressor(); encoder=z.ZstdCompressor(level=level)
    for size,span in index:
        blob=inp.read(size);outer.update(blob);data=dec.decompress(blob,max_output_size=span);original.update(data)
        needle=save_path+b'\x00'
        changed=data.count(needle)
        after=data.replace(needle,archive_path+b'\x00'*(len(needle)-len(archive_path)))
        matches+=changed
        assert len(after)==len(data) and b'/workspace/' not in after
        corrected.update(after)
        pack=encoder.compress(after)
        if not changed and len(pack)>len(blob):pack=blob
        assert dec.decompress(pack,max_output_size=span)==after
        out.write(pack);idx.append(struct.pack('<II',len(pack),span))
    footer=struct.pack('<II',0x184d2a5e,n*8+9)+b''.join(idx)+struct.pack('<IBI',n,0,magic)
    outer.update(inp.read());out.write(footer)
assert matches<=1
with target.open('rb') as f,z.ZstdDecompressor().stream_reader(f)as reader:
    while block:=reader.read(1024*1024):recheck.update(block)
assert recheck.digest()==corrected.digest()
result=dict(original_sha256=outer.hexdigest(),archive_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
    original_decompressed_sha256=original.hexdigest(),archive_decompressed_sha256=corrected.hexdigest(),
    relative_path_fields_changed=matches,bytes=target.stat().st_size,zstd_frame_count=n,compression_level=level)
receipt.write_text(json.dumps(result,indent=2))
print(json.dumps(result),flush=True)
assert target.stat().st_size<104857600
