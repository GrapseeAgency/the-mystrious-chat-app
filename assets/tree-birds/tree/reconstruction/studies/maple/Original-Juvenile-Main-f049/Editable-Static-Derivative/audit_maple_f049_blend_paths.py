"""Static SDNA byte audit for the two neutral Maple derivative path fields."""
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

assert len(sys.argv)==3
p,r=map(Path,sys.argv[1:])
r0=json.loads(r.read_bytes())
enc=p.read_bytes()
assert len(enc)==r0["blend_bytes"] and hashlib.sha256(enc).hexdigest()==r0["blend_sha256"]
b=subprocess.check_output(["zstd","-dc","--",str(p)])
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
    if not (code==b"SC" and kind=="Scene" or code==b"DATA" and kind=="FileSelectParams"):continue
    assert count==1
    key="r.pic" if kind=="Scene" else "dir"
    off,n=field(kind,key)
    assert (kind,n) in [("Scene",1024),("FileSelectParams",1090)]
    q=bytes(data[off:off+n])
    assert len(q)==n and q[:3]==b"//\0" and set(q[3:])<={0,ord("m")}
    assert kind not in found
    found[kind]={"field":key,"whole_field_bytes":n,"sha256":hashlib.sha256(q).hexdigest(),
                 "benign_fill_bytes":q[3:].count(b"m"),"neutral_prefix":"//"}
assert set(found)=={"Scene","FileSelectParams"}
rx=re.compile(rb"(?:/workspace/|/tmp(?:[/\x00])|/home/|ghp_[A-Za-z0-9]+|github_pat_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
assert not rx.search(b) and not rx.search(r.read_bytes())
receipt={**r0,"decoded_blend_sha256":hashlib.sha256(b).hexdigest(),
         "decoded_blend_bytes":len(b),"decoded_blend_header":"BLENDER-v403",
         "static_whole_field_scan":found,"serialized_private_path_and_tmp_patterns_absent":True}
print(json.dumps(receipt,ensure_ascii=False,indent=2))
