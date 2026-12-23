"""Derive original ID/role witness seeds from exact prior captures only; no pose is reused."""
import argparse,collections,hashlib,json,zlib
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
F420_ROLES="2fd1369325c38dc790660958021c6c0a0409c432"
OLD_ACTORS="b875bec0ea94d532a09ea9b920632dbc3c53694c5ed3fb4b43278dc8db691c03"
OLD_STAGE="cfdd099826861d9044ee4270dde198729b384beeaac3b323343000d33a8fcc96"
TAILS=(("component.part032",1228800,"f762dda1609316740e0ad81ee2e21f20fa9ff2697ce861e50564f06b344fd34a"),
       ("component.part033",356792,"06b0154332a5764c6ed9e64ad16be5c22ddb76854f0107550890e5368cbcdbb7"))
TAIL_OFFSET=32*1228800
def sh(b):return hashlib.sha256(b).hexdigest()
def gitblob(b):return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
def req(ok,why):
    if not ok:raise ValueError(why)
def main(folder,output):
    b=(folder/"f420-exact-scene-role-manifest.json").read_bytes()
    req(gitblob(b)==F420_ROLES,"same-master canonical f420 raw source-role witness")
    f420=json.loads(b)
    req(f420["frame"]==420 and f420["source_sha256"]==MASTER and len(f420["rows"])==1872,"f420 exact original roster")
    tail=bytearray()
    for filename,length,pin in TAILS:
        d=(folder/filename).read_bytes();req(len(d)==length and sh(d)==pin,"published f832 part changed");tail.extend(d)
    def member(start,packed,count,digest):
        p=start-TAIL_OFFSET
        req(0<=p<p+packed<=len(tail),"archived metadata span moved")
        d=zlib.decompressobj();b=d.decompress(tail[p:p+packed],count+1)
        req(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==count and sh(b)==digest,"f832 metadata byte witness")
        return b
    a=member(40467203,199426,1556419,OLD_ACTORS)
    st=json.loads(member(40666629,240563,1643173,OLD_STAGE))
    rows=[json.loads(line) for line in a.splitlines()]
    req(st["source_sha256"]==MASTER and st["frame"]==832 and len(rows)==len(st["pools"])==1733
        and [b["index"] for b in st["pools"]]==list(range(1733)),"f832 exact original roster")
    seeds={}
    for name,r in sorted(f420["rows"].items()):
        data,par,act,mod,const,scope,kind,shoulder,slots,old_enabled=r
        req(len(data)==2 and data[0] in {"Mesh","Curve"},"unexpected exact source kind")
        seeds[name]=dict(geometry=data[1],raw_type=data[0],parent_chain=par,action=act,modifier_present=bool(mod),
            constraint_present=bool(const),original_direct_path=f420["paths"][scope],
            role420=kind,source_frames=[420])
    role_disagreement=collections.Counter()
    for item in rows:
        n=item["original_owner"]
        req((item["instance_carrier"] is None and item["persistent_id"] is None),"unbound prior sampled identity carrier")
        bank=st["pools"][item["prototype"]]
        geometry=bank["original_geometry_data"]
        par=item["original_parent_chain"]
        if n in seeds:
            x=seeds[n]
            req(x["geometry"]==geometry and x["parent_chain"]==par,"same-master raw identity disagreement: "+n)
            x["source_frames"].append(832)
            if x["role420"]!=item["category"]:role_disagreement[(x["role420"],item["category"])]+=1
        else:
            seeds[n]=dict(geometry=geometry,parent_chain=par,source_frames=[832])
        seeds[n]["role832"]=item["category"]
    result=dict(schema="wisteria.r10.f726.nonfloral-identity-seeds.v1",master_sha256=MASTER,
        source_commit_f420="58d2bb89260c61795f6282c0e208ab64b556a639",source_commit_f832="ca5bc04aba84326f748a6f7c27c0770e8294919d",
        predecessor_source=dict(f420_reader_roles_git_blob=F420_ROLES,f832_stage_sha256=OLD_STAGE,f832_actors_sha256=OLD_ACTORS),
        source_identity_count=len(seeds),source_shared=sum(len(r["source_frames"])==2 for r in seeds.values()),
        role_disagreement=[[*r,n] for r,n in sorted(role_disagreement.items())],
        scope="Identity evidence only. No earlier/later evaluated pose, ownership carrier, geometry bytes, visibility, or animated flags substituted for f726.",
        rows=seeds)
    o=(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    with output.open("xb") as f:f.write(o)
    print(json.dumps({k:v for k,v in result.items() if k not in ("rows",)},ensure_ascii=False),flush=True)
    print("SHA",sh(o),"bytes",len(o),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("input",type=Path);a.add_argument("output",type=Path)
    x=a.parse_args();main(x.input,x.output)
