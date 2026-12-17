"""Lossless seekable zstd. Optionally try overlap of long-distance matches
across Blender's default flush boundaries, without changing decoded bytes."""
from pathlib import Path
import hashlib,struct,sys,zstandard as z,json
def frames(path):
    with path.open('rb')as f:
        f.seek(-9,2);n,flag,end=struct.unpack('<IBI',f.read(9))
        assert n>0 and not flag and end==0x8f92eab1
        f.seek(-17-8*n,2);stop=f.tell()
        assert struct.unpack('<II',f.read(8))==(0x184d2a5e,8*n+9)
        seq=[struct.unpack('<II',f.read(8))for _ in range(n)]
        f.seek(0);assert sum(x for x,_ in seq)==stop
        for a,b in seq:
            y=z.ZstdDecompressor().decompress(f.read(a))
            assert len(y)==b;yield y
def groups(native,goal=67108864):
    buf=bytearray()
    for i,raw in enumerate(frames(native)):
        if len(buf)+len(raw)>goal:
            yield buf;buf=bytearray()
        buf.extend(raw)
    if buf:yield buf
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
if __name__=='__main__':
    i,o,cache=map(Path,sys.argv[1:4])
    assert i.resolve()!=o.resolve()and not o.exists()
    goal=int(sys.argv[4])if len(sys.argv)>4 else 67108864
    mode=sys.argv[5]if len(sys.argv)>5 else 'supported'
    opt={'supported':dict(level=21,window_log=26,chain_log=25),'far':dict(level=22,window_log=27,chain_log=25,enable_ldm=1,ldm_hash_log=24),
         'dense':dict(level=22,window_log=27,chain_log=26,hash_log=26,search_log=10,enable_ldm=1,ldm_hash_log=25,ldm_hash_rate_log=5),
         'span':dict(level=22,window_log=28,chain_log=25,enable_ldm=1,ldm_hash_log=24,ldm_hash_rate_log=5)}
    settings=opt[mode].copy();level=settings.pop('level')
    cache.mkdir(exist_ok=True,parents=True)
    idx=[]; old=hashlib.sha256()
    with o.open('xb')as f:
        for k,r in enumerate(groups(i,goal)):
            old.update(r);hx=hashlib.sha256(r).hexdigest()
            key=cache/(hx+'.'+mode+'.zstd')
            if key.exists():enc=key.read_bytes()
            else:
                enc=z.ZstdCompressor(compression_params=z.ZstdCompressionParameters.from_level(level,**settings)).compress(r)
                key.write_bytes(enc)
            f.write(enc);idx.append((len(enc),len(r)))
            print('GROUP',k,len(r),len(enc),f.tell(),flush=True)
            del r,enc
        n=len(idx)
        f.write(struct.pack('<II',0x184d2a5e,n*8+9))
        for c,d in idx:f.write(struct.pack('<II',c,d))
        f.write(struct.pack('<IBI',n,0,0x8f92eab1))
    after=hashlib.sha256()
    for b in frames(o):after.update(b)
    assert old.digest()==after.digest()
    rec={'master_sha256':digest(o),'original_sha256':digest(i),'decoded_sha256':after.hexdigest(),'pack_bytes':o.stat().st_size,
         'native_save_bytes':i.stat().st_size,'zstd':z.__version__,'chunks':idx,'mode':mode,'group_budget':goal,'level':level,'settings':settings}
    o.with_suffix('.json').write_text(json.dumps(rec,indent=2)+'\n')
    print('PACK COMPLETE',rec,flush=True)
