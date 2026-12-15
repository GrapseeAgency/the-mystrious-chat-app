"""Repack the original zstd frames, retaining the seek table and same decompressed data."""
import hashlib,struct,sys,zstandard as z
from pathlib import Path

def repack(src,dest,level=9):
    assert not dest.exists()
    parent=hashlib.sha256();child=hashlib.sha256()
    with src.open('rb') as inp,dest.open('xb') as out:
        inp.seek(-9,2)
        count,bits,magic=struct.unpack('<IBI',inp.read(9))
        assert magic==0x8f92eab1 and bits==0
        inp.seek(-17-8*count,2)
        expected=inp.tell()
        assert struct.unpack('<II',inp.read(8))==(0x184d2a5e,8*count+9)
        frames=[struct.unpack('<II',inp.read(8)) for _ in range(count)]
        assert sum(x for x,y in frames)==expected
        sizes=[]
        inp.seek(0)
        for i,(size,length) in enumerate(frames):
            old=inp.read(size)
            data=z.ZstdDecompressor().decompress(old,max_output_size=length)
            assert len(data)==length
            parent.update(data)
            edited=z.ZstdCompressor(level=level).compress(data)
            new=edited if len(edited)<len(old) else old
            sizes.append(struct.pack('<II',len(new),length))
            out.write(new)
        out.write(struct.pack('<II',0x184d2a5e,count*8+9)+b''.join(sizes)+struct.pack('<IBI',count,0,magic))
    with dest.open('rb') as f,z.ZstdDecompressor().stream_reader(f) as r:
        while part:=r.read(1048576):child.update(part)
    assert parent.digest()==child.digest()
    print('Blender seekable zstd |',count,'frames |',src.stat().st_size,'->',dest.stat().st_size,'bytes | native SHA-256',child.hexdigest())
    assert dest.stat().st_size<104857600

if __name__=='__main__':repack(*map(Path,sys.argv[1:]))
