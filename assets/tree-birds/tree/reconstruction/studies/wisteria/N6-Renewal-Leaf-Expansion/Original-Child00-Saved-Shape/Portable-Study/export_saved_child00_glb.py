"""Build one neutral GLB from saved native child00 cage + folded relative target.

No Blender, shape-weight evaluation, attachment claim, Obj/Material copying,
animation channels, textures, source modification or renderer.
"""
import argparse, collections, hashlib, importlib.util, json, math, struct
from pathlib import Path

READER="8e2896a1ad88497f0c69b0d83865cb6b2c4fcaed456a21aef58f05a6c510b807"
TIMING="7abe36b54e5624d27119f8bd843fd8f2f3ea8195e6865e18734e3525b7e573d7"
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
LAMINA="06 · Chlorophyll → straw · individual timing"; RIB="07 · Leaf midrib"
PALETTE=((.29,.40,.16,1.),(.39,.48,.21,1.))
FILE="Wisteria-Renewal00-Stored-Fold-Study.glb"
TIMEFILE="saved-child00-timing.receipt.json"
RECEIPT="portable-cage.receipt.json"

def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(data):return hashlib.sha256(data).hexdigest()
def data_json(o):return json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def load(p):
    req(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==READER,"wrong exact saved decoder")
    s=importlib.util.spec_from_file_location("original_shape_decoder",p);o=importlib.util.module_from_spec(s);s.loader.exec_module(o)
    return o
def rotate(v):return (v[0],v[2],-v[1])  # +Z up to +Y up, proper rotation, metres

def vec(a,b):return tuple(y-x for x,y in zip(a,b))
def norm(v):return math.hypot(*v)
def cross(u,v):return (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
def signed(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def diagonals(face,full,fold):
    # Original polygon order and winding retained. Shortest admissible ear chosen;
    # do not call this Blender's evaluated triangulation.
    p=[full[i] for i in face]
    n=tuple(sum(cross(a,b)[i] for a,b in zip(p,p[1:]+p[:1])) for i in range(3))
    axis=max(range(3),key=lambda i:abs(n[i]))
    req(abs(n[axis])>1e-14,"saved cage polygon has no stable projection plane")
    plane=[tuple(v[j] for j in range(3) if j!=axis) for v in p]
    area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(plane,plane[1:]+plane[:1]))
    orient=1 if area>0 else -1
    active=list(range(len(face))); out=[]
    def nondeg(t):
        a,b,c=(face[j] for j in t)
        return all(norm(cross(vec(bank[a],bank[b]),vec(bank[a],bank[c])))>1e-13 for bank in (full,fold))
    while len(active)>3:
        cand=[]
        for k,j in enumerate(active):
            a,c=active[k-1],active[(k+1)%len(active)]
            pp=(plane[a],plane[j],plane[c])
            t=(a,j,c)
            if orient*signed(*pp)<=1e-14 or not nondeg(t):continue
            if any(all(orient*signed(x,y,plane[r])>=-1e-14 for x,y in zip(pp,pp[1:]+pp[:1]))
                   for r in active if r not in t):continue
            cand.append((math.dist(p[a],p[c]),k,t))
        req(cand,"cannot deterministically triangulate source polygon at both endpoints")
        _,k,t=min(cand);out.append(tuple(face[j] for j in t));active.pop(k)
    req(nondeg(active),"collapsed remainder at saved fold endpoint")
    out.append(tuple(face[j] for j in active))
    return out

def build(shape,timing):
    req(shape["source"]==timing["source"]==MASTER and shape["object"]==timing["saved_identity"][0],
        "mismatched independent source cage and timing")
    a=shape["saved_static_not_evaluated"]
    q=tuple(map(rotate,a["full_form"])); f=tuple(map(rotate,a["folded_primordium"]))
    req(len(q)==len(f)==1102 and a["positions"]==a["full_form"] and
        len(a["polygons"])==len(a["face_roles"])==878,"saved source scope mismatch")
    delta=[tuple(f32(b-a) for a,b in zip(v,w)) for v,w in zip(q,f)]
    expect_err=max(math.dist(tuple(f32(p+d) for p,d in zip(qi,di)),fi) for qi,di,fi in zip(q,delta,f))
    req(expect_err<2e-7,"relative float32 morph loses original position")
    groups={k:[] for k in (LAMINA,RIB)}; source_map={k:[] for k in groups}
    for ix,(poly,role) in enumerate(zip(a["polygons"],a["face_roles"])):
        req(role in groups and 3<=len(poly)<=12,"wrong exact material/face scope")
        tris=diagonals(poly,q,f)
        groups[role]+=tris;source_map[role]+=[ix]*len(tris)
    req(sum(len(x) for x in groups.values())==sum(len(p)-2 for p in a["polygons"]),"polygon coverage lost")
    binary=bytearray();access=[];views=[]
    def alloc(blob,component,kind,count,target,span=None):
        while len(binary)%4:binary.append(0)
        view=len(views);views.append({"buffer":0,"byteOffset":len(binary),"byteLength":len(blob),"target":target})
        binary.extend(blob)
        r={"bufferView":view,"componentType":component,"count":count,"type":kind}
        if span:r.update(min=span[0],max=span[1])
        i=len(access);access.append(r);return i
    def packed(points):
        return struct.pack(f"<{3*len(points)}f",*(v for p in points for v in p))
    def span(points):return ([min(a) for a in zip(*points)],[max(a) for a in zip(*points)])
    base=alloc(packed(q),5126,"VEC3",len(q),34962,span(q))
    fold=alloc(packed(delta),5126,"VEC3",len(delta),34962,span(delta))
    prim=[];materials=[]
    for i,r in enumerate(groups):
        ids=[v for t in groups[r] for v in t]
        accessor=alloc(struct.pack(f"<{len(ids)}H",*ids),5123,"SCALAR",len(ids),34963)
        prim.append({"mode":4,"attributes":{"POSITION":base},"indices":accessor,"material":i,
                     "targets":[{"POSITION":fold}]})
        materials.append({"name":r+" (neutral display only)","doubleSided":True,
                          "pbrMetallicRoughness":{"baseColorFactor":PALETTE[i],"metallicFactor":0.,"roughnessFactor":.83},
                          "extensions":{"KHR_materials_unlit":{}}})
    while len(binary)%4:binary.append(0)
    tag={"sourceMasterSHA256":MASTER,"savedSourceObject":shape["object"],
         "scope":"saved source cage only; no evaluated scene, attachment or animation",
         "optionalSeparateMetadata":TIMEFILE}
    model={"asset":{"version":"2.0","generator":"Wisteria exact saved cage portable study"},
           "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"Renewal 00 | saved cage study"}],
           "meshes":[{"name":"Renewal 00 | authored fold target","primitives":prim,"weights":[0.],
                      "extras":{"targetNames":["Folded primordium (saved)"],"originalSource":tag}}],
           "materials":materials,"extensionsUsed":["KHR_materials_unlit"],
           "bufferViews":views,"accessors":access,"buffers":[{"byteLength":len(binary)}]}
    js=data_json(model)
    js+=b" "*((-len(js))%4)
    blob=struct.pack("<4sII",b"glTF",2,28+len(js)+len(binary))
    blob+=struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(binary),b"BIN\0")+binary
    # Decode the assembled artifact before it can be emitted.
    magic,version,declared=struct.unpack_from("<4sII",blob)
    ln,jtag=struct.unpack_from("<I4s",blob,12); blen,btag=struct.unpack_from("<I4s",blob,20+ln)
    got=json.loads(blob[20:20+ln]); pay=blob[28+ln:]
    req((magic,version,declared,ln,jtag,blen,btag,got["buffers"][0]["byteLength"])
        ==(b"glTF",2,len(blob),len(js),b"JSON",len(pay),b"BIN\0",len(pay)) and "animations" not in got,
        "assembled GLB readback failed")
    def decode(i,fmt,width):
        ac=got["accessors"][i];bv=got["bufferViews"][ac["bufferView"]]
        raw=pay[bv["byteOffset"]:bv["byteOffset"]+bv["byteLength"]]
        return struct.unpack(f"<{ac['count']*width}{fmt}",raw)
    req(decode(base,"f",3)==tuple(f32(x) for p in q for x in p)
        and decode(fold,"f",3)==tuple(x for d in delta for x in d),"encoded morph changed")
    for r,pp in zip(groups,got["meshes"][0]["primitives"]):
        req(decode(pp["indices"],"H",1)==tuple(x for tri in groups[r] for x in tri),
            "encoded original material partition/indices changed")
    audit={"asset":FILE,"asset_sha256":sha(blob),"asset_bytes":len(blob),"source":tag,
           "vertices":len(q),"source_polygons":len(a["polygons"]),
           "export_triangles_by_source_role":{k:len(t) for k,t in groups.items()},
           "source_polygons_to_ordered_triangles_sha256":sha(data_json(source_map)),
           "folded_endpoint_max_f32_roundoff_mm":1000*expect_err,
           "stored_timing_metadata_sha256":TIMING,
           "not_exported":["Air · distal flex","evaluated modifiers","authored material shaders",
                           "source animation channels","Awase and Mizue supplemental fields","native world/attachment"]}
    return blob,audit

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("master","pinned_shape_reader","pinned_sdna_helper","pinned_timing_receipt","fresh_output_folder"):
        ap.add_argument(n,type=Path)
    x=ap.parse_args()
    timing=x.pinned_timing_receipt.read_bytes()
    req(sha(timing)==TIMING,"wrong exact separately measured timing receipt")
    s=load(x.pinned_shape_reader).read(x.master,x.pinned_sdna_helper,True)
    glb,receipt=build(s,json.loads(timing))
    dest=x.fresh_output_folder
    req(not dest.exists() and dest.parent.is_dir(),"fresh destination only")
    dest.mkdir(mode=0o700)
    for n,b in ((FILE,glb),(TIMEFILE,timing),(RECEIPT,data_json(receipt)+b"\n")):
        with (dest/n).open("xb") as f:f.write(b)
    print(json.dumps(receipt,ensure_ascii=False,indent=2))
