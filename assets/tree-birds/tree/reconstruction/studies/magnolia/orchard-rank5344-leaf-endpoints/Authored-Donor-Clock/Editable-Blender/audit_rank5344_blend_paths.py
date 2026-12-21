"""Static SDNA byte audit for one detached rank 5344 donor scene and neutral file browser field."""
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

assert len(sys.argv)==2
p=Path(sys.argv[1])
enc=p.read_bytes()
assert 0<len(enc)<=6*2**20
proc=subprocess.Popen(["zstd","-dc","--",str(p)],stdout=subprocess.PIPE)
b=proc.stdout.read(32*2**20+1)
if len(b)>32*2**20:
    proc.kill()
    proc.wait(timeout=2)
    raise ValueError("decoded scratch artifact exceeds 32 MiB")
assert proc.wait(timeout=10)==0
r0={"blend_bytes":len(enc),"blend_sha256":hashlib.sha256(enc).hexdigest()}
assert b[:12]==b"BLENDER-v403"
blocks=[]
pos=12
while pos<len(b):
    c,n,adr,i,count=struct.unpack_from("<4sIQII",b,pos)
    start=pos+24;end=start+n
    assert end<=len(b)
    blocks.append((c.rstrip(bytes(1)),i,count,memoryview(b)[start:end]))
    pos=end
assert pos==len(b) and blocks[-1][0]==b"ENDB"
d=bytes(next(v for c,i,q,v in blocks if c==b"DNA1"))
assert d[:8]==b"SDNANAME"
def u32(p):return struct.unpack_from("<I",d,p)[0]
def a4(p):return (p+3)&~3
def strings(p):
    n=u32(p);p+=4;out=[]
    for _ in range(n):
        e=d.index(0,p);out.append(d[p:e].decode("ascii"));p=e+1
    return out,a4(p)
nm,pos=strings(8);assert d[pos:pos+4]==b"TYPE"
ty,pos=strings(pos+4);assert d[pos:pos+4]==b"TLEN"
pos+=4;sizes=struct.unpack_from("<"+"H"*len(ty),d,pos);pos=a4(pos+2*len(ty))
assert d[pos:pos+4]==b"STRC"
n=u32(pos+4);pos+=8;ds={};order=[]
for _ in range(n):
    t,f=struct.unpack_from("<HH",d,pos);pos+=4;at=0;fields={}
    for _ in range(f):
        k,i=struct.unpack_from("<HH",d,pos);pos+=4
        raw=nm[i];name=re.search(r"\w+",raw).group();p="*" in raw
        mult=1
        for m in re.findall(r"\[(\d+)\]",raw):mult*=int(m)
        width=(8 if p else sizes[k])*mult
        fields[name]=(at,ty[k],width,mult,p)
        at+=width
    order.append(ty[t]);ds[ty[t]]=(sizes[t],at,fields)
def field(kind,paths):
    at=0
    for name in paths.split("."):
        size,computed,fields=ds[kind]
        assert computed==size,(kind,computed,size)
        q,kind,width,mult,ptr=fields[name]
        assert not ptr
        at+=q
    assert kind=="char" and width==mult
    return at,width
found={}
for code,index,count,data in blocks:
    kind=order[index]
    if not (code==b"SC" and kind=="Scene" or
            code==b"DATA" and kind in {"FileSelectParams","FileAssetSelectParams"}):continue
    assert count==1
    key={"Scene":"r.pic","FileSelectParams":"dir","FileAssetSelectParams":"base_params.dir"}[kind]
    off,n=field(kind,key)
    assert n==(1024 if kind=="Scene" else 1090)
    q=bytes(data[off:off+n])
    if kind=="FileAssetSelectParams":
        # Asset browsers do not use the default filesystem path; fail if a later build fills it.
        assert q==bytes(n) or (q[:3]==b"//\0" and set(q[3:])<={0,ord("m")})
    else:
        assert len(q)==n and q[:3]==b"//\0" and set(q[3:])<={0,ord("m")}
    found.setdefault(kind,[]).append({"field":key,"whole_field_bytes":n,"sha256":hashlib.sha256(q).hexdigest(),
                 "benign_fill_bytes":q[3:].count(b"m"),"neutral_prefix":"//" if q.startswith(b"//") else ""})
assert len(found.get("Scene",[]))==1 and len(found.get("FileSelectParams",[]))==1
rx=re.compile(rb"(?:/workspace/|/tmp(?:[/\x00])|/home/|ghp_[A-Za-z0-9]+|github_pat_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
hit=rx.search(b)
assert not hit, f"unapproved serialized pattern at decoded offset {hit.start() if hit else 'none'}"
receipt={**r0,"decoded_blend_sha256":hashlib.sha256(b).hexdigest(),
         "decoded_blend_bytes":len(b),"decoded_blend_header":"BLENDER-v403",
         "static_whole_field_scan":found,"serialized_private_path_and_tmp_patterns_absent":True}
print(json.dumps(receipt,ensure_ascii=False,indent=2))
