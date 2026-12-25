"""Japanese Maple V7: exact metadata-only neutral derivative, never launches Blender."""
from pathlib import Path
import hashlib,json,struct,math,re,sys,importlib.util,zstandard as z
SRC='82b6ba14f833f56345fb3bb968dce31ccfe1d9481ae746d5f74d1fd5a369c09f'
RAW='34a44a0dc68e1e34eb1f4f9f5090660f63947b011ffe677f3c7d3015196a2fd2'
FIELD='e89369c29c16c8388cc2297b75f2694a3a31c505ac586889104df35fd9ceb034'
NEWRAW='9a5f17c93d3abc4f6e9e357dcc080d12505b4a5c0a9c87302e3305c289f3a4e4'
NEW='89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96'
HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
def sha(x):return hashlib.sha256(x).hexdigest()
def verify(src,helper):
    assert src.is_file() and not src.is_symlink() and helper.is_file() and not helper.is_symlink()
    assert sha(helper.read_bytes())==HELPER
    spec=importlib.util.spec_from_file_location('reviewed_sdna_helper',helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    assert z.__version__=='0.25.0' and z.ZSTD_VERSION==(1,5,7)
    orig=src.read_bytes();assert len(orig)==7605817 and sha(orig)==SRC
    raw=m.decode(src);assert len(raw)==18883890 and sha(raw)==RAW
    B=list(m.blocks(raw));dna=[raw[a[-2]:a[-1]]for a in B if a[0]==b'DNA1'];assert len(dna)==1
    names,types,sizes,structures=m.sdna(dna[0]);fields=[a for a in B if types[structures[a[3]][0]]=='FileSelectParams'];assert len(fields)==1
    code,n,ptr,t,c,lo,hi=fields[0];assert code==b'DATA' and c==1 and n==sizes[structures[t][0]]==2088
    cur=0;found=None
    for ti,ni in structures[t][1]:
        name=names[ni];size=math.prod(int(x)for x in re.findall(r'\[(\d+)\]',name))*(8 if '*'in name else sizes[ti])
        if name=='dir[1090]':assert types[ti]=='char' and found is None;found=(cur,size)
        cur+=size
    assert cur==n and found==(96,1090)
    start=lo+96;end=start+1090;assert start==171816
    field=raw[start:end];assert sha(field)==FIELD and len(field.split(b'\0',1)[0])==69 and not any(field[69:])
    assert raw.count(b'/workspace/')==1 and field.startswith(b'/workspace/')
    for x in (b'/home/agent/',b'/root/',b'/usr/share/',b'/Users/',b'file:///',b'/tmp/'):assert x not in raw
    new=bytearray(raw);new[start:end]=b'//'.ljust(1090,b'\0')
    assert len(new)==len(raw) and raw[:start]==new[:start] and raw[end:]==new[end:] and sha(new)==NEWRAW
    assert list(m.blocks(new))==B
    for x in (b'/workspace/',b'/home/agent/',b'/root/',b'/usr/share/',b'/Users/',b'file:///',b'/tmp/'):assert x not in new
    out=z.ZstdCompressor(level=5,threads=0,write_checksum=True,write_content_size=True).compress(new)
    assert len(out)==7545074 and sha(out)==NEW
    return raw,new,out,dict(source_sha256=SRC,source_bytes=len(orig),source_decoded_bytes=len(raw),source_decoded_sha256=RAW,derived_sha256=NEW,derived_bytes=len(out),derived_decoded_sha256=NEWRAW,verified_SDna_field='FileSelectParams.dir[1090]',verified_decoded_byte_offset=start,field_bytes=1090,original_field_sha256=FIELD,field_value='//',changed_decoded_bytes=sum(a!=b for a,b in zip(raw[start:end],new[start:end])),all_other_decoded_bytes_identical=True,recognized_private_path_markers_remaining=0,original_tmp_render_path_count=0,compression=dict(python_zstandard='0.25.0',zstd_version=[1,5,7],level=5,threads=0,checksum=True,content_size=True),scope='Metadata-only portable derivative, not native reopen; original remains intact.')
def main():
    assert len(sys.argv)==5
    src,helper,dst,receipt=map(Path,sys.argv[1:])
    assert dst.parent.is_dir() and not dst.parent.is_symlink() and dst.parent.resolve()!=src.parent.resolve()
    assert not dst.exists() and not dst.is_symlink() and not receipt.exists() and not receipt.is_symlink()
    raw,new,out,proof=verify(src,helper)
    with dst.open('xb')as f:f.write(out)
    assert sha(dst.read_bytes())==NEW and z.ZstdDecompressor().decompress(dst.read_bytes())==new and sha(src.read_bytes())==SRC
    proof['decoded_compressed_roundtrip_exact']=True;proof['original_verified_unchanged']=True
    with receipt.open('x')as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps(proof,sort_keys=True))
if __name__=='__main__':main()
