
"""Lossless segmented source-member writer/resolver for one independently admitted f832 capture.

Independent read-only audit of the exact published f832 component package, no Blender or network.
"""
from pathlib import Path
import argparse,array,collections,hashlib,json,math,re,stat,struct,sys,zipfile,zlib

PRE_SHA="523ad49c40d19ecb848be7f825a208d865e69e69d8284d1389e92d3361b4c1fb"
PRE_BYTES=11933091
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
PART=1228800
MIB=1048576
MAX_PACK=42*MIB
MAX_NOVEL=128*MIB
MAX_LOGICAL=224*MIB       # counts expanded logical references, not resident memory or bytes sent
MAX_RECORDS=120000
MAX_MEMBER=16*MIB
MAX_INDEX=16*MIB
POLICY="wisteria-f832-profile-component-seam.v1"
NAME=re.compile(r"mesh/(0|[1-9][0-9]{0,4})/(position\.f32|corner_vertex\.i32|corner_normal\.f32|triangle_corner\.i32|triangle_face\.i32|face_slot\.i32|uv(?:[0-9]|1[0-5])\.f32)")

def need(v,m):
    if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def jd(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def role(n):
    if n in ("actors.ndjson","stage.json"):return n
    k=NAME.fullmatch(n)
    need(k is not None,"unexpected logical member name: "+n)
    return k[2]
def regular(p,n=None):
    t=p.lstat()
    need(stat.S_ISREG(t.st_mode) and (n is None or t.st_size==n),"not a regular exact member: "+p.name)
    return t
def prefix_signal(h,n,c,digest):
    b=n.encode()
    h.update(struct.pack("<IQ",len(b),c));h.update(b);h.update(bytes.fromhex(digest))

class Predecessor:
    def __init__(self,path):
        self.path=Path(path)
        regular(self.path,PRE_BYTES)
        with self.path.open("rb") as f:need(hashlib.file_digest(f,"sha256").hexdigest()==PRE_SHA,"wrong f420 source archive")
        self.z=zipfile.ZipFile(self.path)
        need(len(self.z.infolist())==2872 and sum(a.file_size for a in self.z.infolist())==30603119 and
             self.z.testzip() is None,"wrong f420 source member closure")
        s=json.loads(self.z.read("stage.json"))
        need(s["frame"]==420 and s["source_sha256"]==MASTER and s["camera"]["inspection_camera"]=="Fujidana · matched front",
             "wrong earlier stage; no aliasing")
        self.key={};self.paths={}
        for p in s["pools"]:
            for r in list(p["arrays"].values())+[v[1] for v in p["uv"]]:
                n=r["path"];k=(role(n),r["bytes"],r["sha256"])
                need(n not in self.paths and self.z.getinfo(n).file_size==r["bytes"],"f420 exact typed predecessor index")
                self.paths[n]=k
                self.key.setdefault(k,n)
    def exact_read(self,n,k):
        need(self.paths.get(n)==k,"bad f420 typed predecessor reference")
        b=self.z.read(n)
        need(len(b)==k[1] and sha(b)==k[2],"f420 exact referenced bytes changed")
        return b
    def close(self):self.z.close()

def read_range(root,start,n,maximum):
    need(0<=start<=maximum and 0<n<=MAX_MEMBER+4096 and start+n<=maximum,"part logical span overrun")
    out=bytearray()
    while n:
        i,j=divmod(start,PART);f=root/f"component.part{i:03d}"
        span=min(n,PART-j)
        with f.open("rb") as r:r.seek(j);b=r.read(span)
        need(len(b)==span,"truncated part span")
        out.extend(b);start+=span;n-=span
    return bytes(out)

def inflate(p,n,h):
    z=zlib.decompressobj();b=z.decompress(p,n+1)
    need(z.eof and not z.unused_data and not z.unconsumed_tail and len(b)==n and sha(b)==h,"novel component inflate/digest")
    return b

def resolve(root,previous,observe):
    root=Path(root)
    t=root/"components.json"
    need(0<regular(t).st_size<=MAX_INDEX,"invalid component manifest size")
    raw=t.read_bytes()
    need(sha(raw)==MANIFEST_SHA,"exact mature component manifest pin")
    doc=json.loads(raw)
    need(doc["schema"]==POLICY and doc["source_master_sha256"]==MASTER and doc["frame"]==832 and
         doc["predecessor_f420_sha256"]==PRE_SHA,"component stage lineage")
    pos=newraw=logic=0;f420count=priorcount=newcount=0
    packed_max=doc["packed_bytes"];parts=doc["parts"]
    need(0<packed_max<=MAX_PACK and len(parts)==(packed_max+PART-1)//PART,"too many or wrong parts")
    H=hashlib.sha256();L=hashlib.sha256()
    want={"components.json"}
    for i,p in enumerate(parts):
        n=f"component.part{i:03d}";want.add(n)
        m=min(PART,packed_max-i*PART)
        need(p["file"]==n and p["bytes"]==m,"physical part path/order/length")
        q=root/n;regular(q,m);b=q.read_bytes();need(sha(b)==p["sha256"],"physical part digest")
        H.update(b)
    actual={x.name for x in root.glob("component.part*")}|{"components.json"}
    need(actual==want and H.hexdigest()==doc["packed_sha256"]==PACK_SHA,"part set or concatenated compressed SHA")
    rows=doc["members"];seen=set();id_info=[]
    need(0<len(rows)<=MAX_RECORDS,"component index bound")
    actual_stage=None
    for i,r in enumerate(rows):
        path=r["path"];k=role(path);n=r["bytes"];h=r["sha256"];v=r["component"]
        need(path not in seen and 0<n<=MAX_MEMBER and re.fullmatch("[a-f0-9]{64}",h),"logical untyped or repeated member")
        seen.add(path);logic+=n;need(logic<=MAX_LOGICAL,"component logical size cap")
        if v[0]=="new":
            need(len(v)==3 and v[1]==pos,"novel interval hole/overlap");newraw+=n;newcount+=1
            need(newraw<=MAX_NOVEL,"novel decoded cap")
            b=inflate(read_range(root,v[1],v[2],packed_max),n,h);pos+=v[2]
            lowest=i
        elif v[0]=="f420":
            need(len(v)==2 and k not in ("actors.ndjson","stage.json"),"stage metadata cannot be a cross-stage alias")
            b=previous.exact_read(v[1],(k,n,h));f420count+=1;lowest=i
        elif v[0]=="previous":
            need(len(v)==2 and type(v[1]) is int and 0<=v[1]<i and k not in ("actors.ndjson","stage.json"),"forward/nonmesh component reference")
            r0=rows[v[1]];s=r0["component"]
            need(s[0]=="new" and id_info[v[1]]==(k,n,h),"nonidentical or chained component alias")
            b=inflate(read_range(root,s[1],s[2],packed_max),n,h);priorcount+=1;lowest=v[1]
        else:raise RuntimeError("unknown component carrier")
        need(len(b)==n and sha(b)==h,"expanded component does not match its row")
        id_info.append((k,n,h));prefix_signal(L,path,n,h);observe(path,b)
        if path=="stage.json":actual_stage=json.loads(b)
    need(pos==packed_max and logic==doc["logical_bytes"] and newraw==doc["novel_decoded_bytes"] and
         L.hexdigest()==doc["ordered_logical_sha256"]==LOGICAL_SHA and f420count==doc["f420_refs"] and priorcount==doc["previous_f832_refs"] and
         newcount==doc["novel_components"],"logical and novel aggregates do not resolve")
    need(actual_stage is not None and actual_stage["source_sha256"]==MASTER and actual_stage["frame"]==832 and
         actual_stage["camera"]["inspection_camera"]=="20 · Wisteria | full specimen" and min(actual_stage["margin_px"])>=12 and
         actual_stage["mode"]=="VIEWPORT","independent resolved stage camera/frame closure")
    refs=[actual_stage["rows"]]+[q for p in actual_stage["pools"] for q in p["arrays"].values()]+[q[1] for p in actual_stage["pools"] for q in p["uv"]]
    pinned={r["path"]:(r["bytes"],r["sha256"]) for r in rows}
    need(len(refs)+1==len(rows) and len({r["path"] for r in refs})==len(refs) and
         all(pinned.get(q["path"])==(q["bytes"],q["sha256"]) for q in refs),"resolved exact stage data schema closure")
    return dict(packed_bytes=pos,novel_decoded_bytes=newraw,logical_bytes=logic,part_count=len(parts),f420_refs=f420count,
                same_stage_refs=priorcount,novel_components=newcount,ordered_logical_sha256=L.hexdigest(),packed_sha256=H.hexdigest())

MANIFEST_SHA="9d7f49cc4fa06e4b54836ef59ee00c948368d741a7600283be6fde27be2aecb7"
PACK_SHA="4835d4d07000218c35bd59bb424b2bb8bddd07602669d9628ad785a7059fdebe"
LOGICAL_SHA="f93dccfd49524b32db0e90e7526805738f7f526c9afdf1315bdc44ad866323e8"
CROWN=("A · Wisteria | Root collar","Mature twin · 0","Mature twin · 1")
SUPPORT=("Fujidana · cedar upright 1.1","Fujidana · cedar upright 2.1",
         "Fujidana · long mortised header 1","Fujidana · long mortised header 2")
PID=[0]+[2147483647]*7
PRIVATE=re.compile(rb"(?:/workspace/|/tmp/|/home/|/Users/|[A-Z]:\\Users\\|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)",re.I)

def public_text(b,n):
    need(not PRIVATE.search(b),"unexpected private metadata in "+n)
    return b

def typed(b,form,n):
    need(len(b)==4*n,"typed member does not cover expected source count")
    v=array.array(form);v.frombytes(b)
    need(v.itemsize==4,"unsupported host representation")
    if sys.byteorder!="little":v.byteswap()
    if form=="f":need(all(math.isfinite(x) for x in v),"nonfinite captured geometry")
    return v

def mul(A,B):return [sum(A[i*4+k]*B[k*4+j] for k in range(4)) for i in range(4) for j in range(4)]
def inverse(m):
    A=[[float(m[i*4+j]) for j in range(4)]+[float(i==j) for j in range(4)] for i in range(4)]
    for i in range(4):
        k=max(range(i,4),key=lambda j:abs(A[j][i]));A[i],A[k]=A[k],A[i]
        b=A[i][i];need(abs(b)>1.e-10,"singular original camera pose")
        A[i]=[x/b for x in A[i]]
        for j in range(4):
            if j!=i:
                u=A[j][i];A[j]=[v-u*w for v,w in zip(A[j],A[i])]
    return [v for r in A for v in r[4:]]

def top_metadata(root):
    raw=public_text((root/"components.json").read_bytes(),"components.json")
    need(len(raw)<=MAX_INDEX and sha(raw)==MANIFEST_SHA,"exact manifest pin")
    m=json.loads(raw); found={}
    for r in m["members"]:
        n=r["path"]
        if n in ("stage.json","actors.ndjson"):
            need(n not in found and r["component"][0]=="new","actual stage metadata must be novel and distinct")
            found[n]=public_text(inflate(read_range(root,*r["component"][1:],m["packed_bytes"]),r["bytes"],r["sha256"]),n)
    need(set(found)=={"stage.json","actors.ndjson"},"required actual stage role metadata")
    d=json.loads(found["stage.json"])
    actors=[json.loads(a) for a in found["actors.ndjson"].splitlines()]
    return d,actors

def full_audit(root,previous):
    d,actors=top_metadata(root)
    s=d["camera"];raster=s["raster"]
    need(d["frame"]==832 and d["source_sha256"]==MASTER and d["scene"]=="Ochiba • Japanese wisteria" and d["mode"]=="VIEWPORT" and
         s["inspection_camera"]==s["owning_scene_camera"]=="20 · Wisteria | full specimen" and raster==[768,1366] and
         s["pixel_aspect"]==[1.,1.],"actual original camera/stage changed")
    need(all(math.isfinite(v) for v in s["world"]+s["projection"]) and len(s["world"])==len(s["projection"])==16,
         "malformed exact native camera matrices")
    V=mul(s["projection"],inverse(s["world"]))
    roster=collections.Counter(a["category"] for a in actors)
    owners=collections.defaultdict(list); by_bank={}
    for a in actors:
        o=a["original_owner"]; k=(o,a["instance_carrier"],tuple(a["persistent_id"] or ()))
        need(k not in [q[0] for q in owners[o]] and a["prototype"] not in by_bank,"duplicated original placement or authored bank")
        owners[o].append((k,a));by_bank[a["prototype"]]=a
    pools=d["pools"]
    need(len(actors)==len(pools)==len(by_bank)==1733 and roster==d["visible_native_object_counts"] and roster["cedar"]==32 and roster["leaf"]==668
         and all(x["index"]==i for i,x in enumerate(pools)),"actual source role/bank counts differ")
    need("Sweep · hide this for transparent film" not in owners and "A · stem" not in owners and
         all(not n.startswith("Fujidana · loose young loop ") for n in owners),"studio mesh or obsolete nursery-only source leaked into captured placement")
    need({a["shoulder"] for a in actors if a["category"]=="leaf" and a["shoulder"] is not None}==set(range(6)),"six separate original leaf owner shoulders")
    h=d["wood_and_cedar_firsthits"];leaf=d["leaf_firsthits_per_shoulder"];f=d["native_fibre_component_rows"];g=d["canonical_fibre_rows"]
    need([h[n] for n in CROWN+SUPPORT]==[13,57,26,359,226,206,83] and
         [leaf[str(i)] for i in range(6)]==[68,137,139,163,50,51] and d["studio_firsthits"]==8130,"original source first-hit receipt differs")
    need(set(f)==set(g) and len(f)==8,"eight paired native fibre provenance rows")
    for n,a in f.items():
        b=g[n];q=owners[n]
        need(len(q)==1 and q[0][1]["prototype"]==a["prototype"]==b["prototype"] and a["carrier"]==a["owner"]==n and a["persistent_id"]==PID and
             a["shared_placement_verified"] and a["geometry_sha256"]==b["geometry_sha256"] and a["world_matrix_f32_sha256"]==b["world_matrix_f32_sha256"]
             and sha(struct.pack("<16f",*q[0][1]["matrix_world"]))==a["world_matrix_f32_sha256"],
             "pair lost source pose/identity/geometry")
    known={};counts=collections.Counter();vertices_min=[math.inf,math.inf];vertices_max=[-math.inf,-math.inf]; used=collections.Counter()
    for p in pools:
        q=p["count"];a=by_bank[p["index"]]
        need(len(a["matrix_world"])==16 and all(math.isfinite(x) for x in a["matrix_world"]),"malformed source placement matrix")
        counts.update(q)
        for k,r in list(p["arrays"].items())+[("uv",x[1]) for x in p["uv"]]:
            path=r["path"];need(path not in known,"repeated source archive member")
            known[path]=(k,q,a)
    def observe(path,b):
        if path in ("stage.json","actors.ndjson"):
            public_text(b,path);return
        k,c,a=known.pop(path)
        if k=="pos":
            v=typed(b,"f",3*c["v"]);Q=mul(V,a["matrix_world"])
            for x,y,z in zip(v[::3],v[1::3],v[2::3]):
                X=Q[0]*x+Q[1]*y+Q[2]*z+Q[3];Y=Q[4]*x+Q[5]*y+Q[6]*z+Q[7]
                Z=Q[8]*x+Q[9]*y+Q[10]*z+Q[11];W=Q[12]*x+Q[13]*y+Q[14]*z+Q[15]
                need(W>0 and -W<Z<W,"exact world-projected vertex outside optical depth")
                u=.5+.5*X/W;v0=.5+.5*Y/W
                vertices_min[0]=min(vertices_min[0],u);vertices_min[1]=min(vertices_min[1],v0)
                vertices_max[0]=max(vertices_max[0],u);vertices_max[1]=max(vertices_max[1],v0)
        elif k=="normal":typed(b,"f",3*c["c"])
        elif k=="uv":typed(b,"f",2*c["c"])
        elif k=="corner":
            v=typed(b,"i",c["c"]);need(0<=min(v)<=max(v)<c["v"],"corner points outside original bank")
        elif k=="tri":
            v=typed(b,"i",3*c["t"]);need(0<=min(v)<=max(v)<c["c"],"triangle corner outside source bank")
        elif k=="owner_face":
            v=typed(b,"i",c["t"]);need(0<=min(v)<=max(v)<c["f"],"triangle face outside source bank")
        elif k=="slots":
            v=typed(b,"i",c["f"]);slots=a["effective_slots"];S=set(v)
            need(0<=min(S)<=max(S)<len(slots) and all(slots[i]["original"] is not None for i in S),"unbound actual original material slot")
            used.update({slots[i]["original"] for i in S})
        else:raise RuntimeError("unverified source array kind")
    q=resolve(root,previous,observe)
    optical=[vertices_min[0]*raster[0],vertices_min[1]*raster[1],(1-vertices_max[0])*raster[0],(1-vertices_max[1])*raster[1]]
    need(not known and counts=={"v":1540484,"c":5234529,"f":1314543,"t":2605443} and
         min(optical)>=12 and max(abs(a-b) for a,b in zip(optical,d["margin_px"]))<.005,
         "world projection/whole native geometry independent verification differs")
    q.update(frame=832,master_sha256=MASTER,manifest_sha256=MANIFEST_SHA,exact_f420_zip_sha256=PRE_SHA,
             placements=len(actors),direct_placements=sum(a["instance_carrier"] is None for a in actors),
             independently_instanced_placements=sum(a["instance_carrier"] is not None for a in actors),
             banks=len(pools),mesh_counts=counts,cedar_actors=roster["cedar"],live_leaf_actors=roster["leaf"],native_fibre_pairs=len(f),
             original_camera=s["inspection_camera"],raster=raster,native_margins_px=d["margin_px"],
             independently_projected_margins_px=optical,root_braid_cedar_firsthits={n:h[n] for n in CROWN+SUPPORT},
             six_shoulder_leaf_firsthits=leaf,studio_sweep_geometric_firsthits=d["studio_firsthits"],
             distinct_bound_source_material_roles=len(used),
             scope="Only archived f832 evaluated viewport mesh and geometric screen evidence. Studio sweep stayed out of exported meshes. No field soil, physical support clearance or f420-gap carryover, shader parity, rendering or app/device use.")
    return q

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("published_f420_zip",type=Path)
    a.add_argument("--package",type=Path,default=Path(__file__).parent)
    args=a.parse_args()
    previous=Predecessor(args.published_f420_zip)
    try:print(json.dumps(full_audit(args.package,previous),sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2))
    finally:previous.close()
