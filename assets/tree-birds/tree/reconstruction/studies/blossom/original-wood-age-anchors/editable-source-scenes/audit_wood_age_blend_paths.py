"""Read-only full serialized-path audit for the separate Yoshino editable age derivative."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

import zstandard

SCENES = {
    "Yoshino R11 | f0001 | stored wood only",
    "Yoshino R11 | f0049 | stored wood only",
    "Yoshino R11 | f0454 | stored wood only",
    "Yoshino R11 | f0859-subframe | stored wood only",
}
def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load_sdna(b):
    need(b[:12] == b"BLENDER-v403","wrong derivative header")
    blocks=[]
    cursor=12
    while cursor < len(b):
        code,n,_,idx,count=struct.unpack_from("<4sIQII",b,cursor)
        cursor+=24
        need(n <= len(b)-cursor,"oversize saved block")
        blocks.append((code.rstrip(b"\0"),idx,count,memoryview(b)[cursor:cursor+n]))
        cursor+=n
    need(cursor==len(b) and blocks[-1][0]==b"ENDB","missing exact saved end")
    sdna,=[bytes(x) for c,_,_,x in blocks if c==b"DNA1"]
    need(sdna[:8]==b"SDNANAME","wrong SDNA NAME magic")
    def u32(p):return struct.unpack_from("<I",sdna,p)[0]
    def a4(p):return (p+3)&~3
    def strings(p):
        values=[]
        n=u32(p)
        p+=4
        for _ in range(n):
            e=sdna.index(0,p)
            values.append(sdna[p:e].decode("ascii"))
            p=e+1
        return values,a4(p)
    names,p=strings(8)
    need(sdna[p:p+4]==b"TYPE","wrong SDNA TYPE magic")
    types,p=strings(p+4)
    need(sdna[p:p+4]==b"TLEN","wrong SDNA TLEN magic")
    p+=4
    sizes=struct.unpack_from("<"+"H"*len(types),sdna,p)
    p=a4(p+2*len(types))
    need(sdna[p:p+4]==b"STRC","wrong SDNA STRC magic")
    n=u32(p+4)
    p+=8
    structs={}
    order=[]
    for _ in range(n):
        ti,nfields=struct.unpack_from("<HH",sdna,p)
        p+=4
        at=0
        fields={}
        for _ in range(nfields):
            ft,ni=struct.unpack_from("<HH",sdna,p)
            p+=4
            raw=names[ni]
            ident=re.search(r"\w+",raw).group()
            pointer="*" in raw
            length=1
            for extent in re.findall(r"\[(\d+)\]",raw):
                length*=int(extent)
            width=(8 if pointer else sizes[ft])*length
            fields[ident]=at,types[ft],width,length,pointer
            at+=width
        order.append(types[ti])
        structs[types[ti]]=sizes[ti],at,fields
    return blocks,order,structs

def audit(enc,raw):
    r=json.loads(raw)
    art=r["artifact"]
    need(len(enc)==art["bytes"] and sha(enc)==art["sha256"],"derivative does not match its own author receipt")
    with zstandard.ZstdDecompressor().stream_reader(__import__("io").BytesIO(enc),read_across_frames=True) as f:
        b=f.read(10_000_001)
    need(len(b)<=10_000_000,"decoded derivative exceeds policy")
    blocks,order,structs=load_sdna(b)
    def field(kind,path):
        offset=0
        for name in path.split("."):
            size,computed,fields=structs[kind]
            need(computed==size,"unpinned SDNA padding for "+kind)
            off,kind,width,length,pointer=fields[name]
            need(not pointer,"path expected inline char array")
            offset+=off
        need(kind=="char" and width==length,"not an inline char array")
        return offset,width
    def char_bytes(x,kind,path):
        off,n=field(kind,path)
        q=bytes(x[off:off+n])
        need(len(q)==n,"short saved path field")
        return q
    def neutral(q,n,value):
        need(len(q)==n and q.startswith(value+b"\0") and set(q[len(value)+1:])<={0,ord("m")},
             "private or unexpected bytes in complete saved path field")
        return {"inline_field_bytes":n,"value":value.decode("ascii"),"whole_field_sha256":sha(q),
                "benign_fill_bytes_after_nul":q[len(value)+1:].count(b"m")}
    path_fields={"Scene.r.pic":{},"FileSelectParams.dir":[],"FileGlobal.filename":[]}
    serialized_scenes=Counter()
    for code,idx,count,x in blocks:
        k=order[idx]
        if code==b"SC" and k=="Scene":
            need(count==1,"not a single Scene block")
            name=char_bytes(x,k,"id.name").split(b"\0",1)[0].decode("utf-8")
            need(name.startswith("SC"),"wrong saved scene ID")
            name=name[2:]
            serialized_scenes[name]+=1
            path_fields["Scene.r.pic"][name]=neutral(char_bytes(x,k,"r.pic"),1024,b"//")
        elif code==b"DATA" and k=="FileSelectParams":
            need(count==1,"not a single FileSelectParams block")
            path_fields["FileSelectParams.dir"].append(neutral(char_bytes(x,k,"dir"),1090,b"//"))
        elif code==b"GLOB" and k=="FileGlobal":
            need(count==1,"not a single FileGlobal block")
            q=char_bytes(x,k,"filename")
            need(q and not any(q),"saved FileGlobal filename is not entirely empty")
            path_fields["FileGlobal.filename"].append({"inline_field_bytes":len(q),"whole_field_sha256":sha(q)})
    need(serialized_scenes==Counter(SCENES),"serialized editable scene inventory differs")
    need(len(path_fields["FileSelectParams.dir"])==len(path_fields["FileGlobal.filename"])==1,"wrong serialized path field counts")
    blocked=re.compile(rb"(?:/workspace(?:[/\x00])|/tmp(?:[/\x00])|/home(?:[/\x00])|/root(?:[/\x00])|/mnt(?:[/\x00])|/Users(?:[/\x00])|file://[^\x00]|ghp_[A-Za-z0-9]+|github_pat_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----|Bearer [A-Za-z0-9._~-]{16,})")
    need(not blocked.search(b) and not blocked.search(raw),"managed-path or credential pattern in serialized derivative; do not share")
    return {"artifact_sha256":art["sha256"],"decoded_bytes":len(b),"decoded_blend_sha256":sha(b),
            "decoded_header":"BLENDER-v403","path_fields_full_serialized_bytes":path_fields,
            "serialized_expected_scenes":sorted(serialized_scenes),
            "scanned_managed_path_and_credential_patterns_absent":True,"no_blender_open_or_asset_edit":True}

if __name__=="__main__":
    need(len(sys.argv)==3,"usage: python audit_wood_age_blend_paths.py DERIVATIVE.blend AUTHOR_RECEIPT.json")
    paths=list(map(Path,sys.argv[1:]))
    print(json.dumps(audit(*(p.read_bytes() for p in paths)),indent=2,sort_keys=True,ensure_ascii=False))
