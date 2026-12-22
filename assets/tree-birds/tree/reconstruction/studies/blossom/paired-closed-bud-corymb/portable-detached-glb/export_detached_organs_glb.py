"""Two standard detached GLB scenes from exact published PLY twins of editable Yoshino donor."""
from pathlib import Path
import base64,hashlib,json,math,struct,sys

def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def packed(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
DONOR="2ec7dd06b154f0d3cb705c2e6d74857ec69c2670f9d2c3542895303a97014fd9"
PINS=(
("Yoshino-R11-original-closed-bud-0.ply","3d90c5a906addec4026738159d055fe157d1c318b405842e6a042841d03a4328","Closed bud 0","B | Rosy bud templates",0,135,108),
("Yoshino-R11-original-stored-two-flower-corymb.ply","cc78bb2516b1e76315ee97813c3263600e4303c72affeeff7a5c42a72f4769ef","Cluster 08 | 2 flowers","C | Pedicel and flower templates",8,5707,5024))
def read_ply(p,pin,nv,nf):
    b=p.read_bytes();need(sha(b)==pin,"wrong original portable donor source")
    off=b.index(b"end_header\n")+11
    h=b[:off].decode("ascii").splitlines()
    expected=["ply","format binary_little_endian 1.0",f"element vertex {nv}","property float x","property float y","property float z",f"element face {nf}","property list uchar ushort vertex_indices","end_header"]
    need([a for a in h if not a.startswith("comment ")]==expected,"invalid pinned PLY layout")
    xyz=b[off:off+12*nv];source_rings=b[off+12*nv:];p=0;faces=[]
    for _ in range(nf):
        n=source_rings[p];f=struct.unpack_from("<"+"H"*n,source_rings,p+1);p+=1+2*n
        need(n>=3 and len(set(f))==n and max(f)<nv,"invalid original face ring")
        faces.append(f)
    need(p==len(source_rings),"trailing original ring data")
    return xyz,source_rings,faces
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def ears(points,loop):
    # Deterministic draw triangulation, with no changed vertex or original polygon.
    xyz=[points[i] for i in loop];n=len(xyz)
    def project(axis):
        s,t=(axis+1)%3,(axis+2)%3
        b=[(p[s]-xyz[0][s],p[t]-xyz[0][t]) for p in xyz]
        area=math.fsum(cross((0.,0.),a,c) for a,c in zip(b,b[1:]+b[:1]))
        return area,b
    for area,b in sorted(map(project,range(3)),key=lambda x:-abs(x[0])):
        if not area:continue
        sign=1 if area>0 else -1
        ix=list(range(n));res=[]
        while len(ix)>3:
            for j,c in enumerate(ix):
                a,d=ix[j-1],ix[(j+1)%len(ix)]
                if sign*cross(b[a],b[c],b[d])<=0:continue
                if any(min(sign*cross(b[a],b[c],b[q]),sign*cross(b[c],b[d],b[q]),sign*cross(b[d],b[a],b[q]))>=0
                       for q in ix if q not in (a,c,d)):continue
                res.append((a,c,d));ix.pop(j);break
            else:break
        if len(ix)!=3 or sign*cross(*(b[q] for q in ix))<=0:continue
        res.append(tuple(ix))
        agree=math.fsum(cross(*(b[q] for q in tri)) for tri in res)
        if math.isclose(agree,area,rel_tol=2e-12,abs_tol=0):
            return [tuple(loop[q] for q in tri) for tri in res]
    raise ValueError("source face cannot be triangulated without guessing")
def map_xyz(xyz):
    # Proper Z-up to Y-up rotation, no translation/rescale, IEEE sign bit preserved.
    return b"".join(struct.pack("<III",x,z,y^0x80000000) for x,y,z in struct.iter_unpack("<III",xyz))
def original_xyz(mapped):
    return b"".join(struct.pack("<III",x,n^0x80000000,y) for x,y,n in struct.iter_unpack("<III",mapped))
def put(p,data):
    with p.open("xb") as f:f.write(data)
def main(source,out):
    need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),"requires new empty output")
    audit=(source/"editable-paired-organs.static-audit.json").read_bytes()
    link=(source/"paired-closed-bud.receipt.json").read_bytes()
    need(sha(audit)=="07ce30bcb576844742e8d91acd928cb779debf2cbaf8bf7970b120a27c9ab28d" and
         sha(link)=="14a013d0a9b838ca79837914872ae0a41c1d227cffb585bba51dd2294f069bfa","source custody receipts differ")
    a=json.loads(audit); link=json.loads(link)
    need(a["artifact_sha256"]==DONOR and a["serialized_geometry"]["exact_serialized_original_vertices_and_polygon_loops"]
         and link["source_master_sha256"]==MASTER,"PLY-to-exact-editable-donor custody differs")
    q=link["matched_station"]
    need((q["zero_based_raw_row"],q["young_spur_index"],q["internode"])==(2,43,5),"wrong source station identity")
    j={"asset":{"version":"2.0","generator":"Yoshino exact detached PLY twins to GLB v1",
                "extras":{"scope":"Detached original source only, no seat, placement, evaluated pose or appearance",
                          "original_basis_to_gltf":"x,z,-y (exact signed f32 permutation; no rescale)",
                          "original_editable_donor_sha256":DONOR}},
      "scene":0,"scenes":[],"nodes":[],"meshes":[],"accessors":[],"bufferViews":[]}
    binary=bytearray(); found=[]
    def view(b,target):
        binary.extend(b"\0"*(-len(binary)%4));offset=len(binary); binary.extend(b)
        j["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(b),"target":target})
        return len(j["bufferViews"])-1
    for scene,(name,pin,template,bank,index,nv,nf) in enumerate(PINS):
        origin=a["serialized_geometry"]["per_scene"][scene]
        need((origin["template"],origin["bank"],origin["bank_index"],origin["vertices"],origin["polygons"])==(template,bank,index,nv,nf),"published donor exact template source differs")
        xyz,rings,faces=read_ply(source/name,pin,nv,nf)
        points=tuple(struct.iter_unpack("<3f",xyz)); need(all(math.isfinite(v) for co in points for v in co),"nonfinite source XYZ")
        tris=[]
        for i,f in enumerate(faces):
            try:tris.extend(ears(points,f))
            except ValueError as e:raise ValueError(f"{template} face {i}: {e}") from e
        need(len(tris)==sum(len(f)-2 for f in faces),"invalid drawing triangle count")
        mapped=map_xyz(xyz)
        q=tuple(struct.iter_unpack("<3f",mapped))
        vb=view(mapped,34962)
        indexes=b"".join(struct.pack("<3H",*t) for t in tris)
        ib=view(indexes,34963)
        j["accessors"] += [
          {"bufferView":vb,"componentType":5126,"count":nv,"type":"VEC3","min":[min(c[k] for c in q) for k in range(3)],"max":[max(c[k] for c in q) for k in range(3)]},
          {"bufferView":ib,"componentType":5123,"count":len(tris)*3,"type":"SCALAR"}]
        j["meshes"].append({"name":template,"primitives":[{"attributes":{"POSITION":2*scene},"indices":2*scene+1,"mode":4}],
           "extras":{"original_polygon_ring_format":"Original PLY face payload: uchar count then little-endian uint16 indices",
                     "original_polygon_ring_base64":base64.b64encode(rings).decode("ascii"),"original_polygon_ring_sha256":sha(rings),
                     "original_local_xyz_sha256":sha(xyz),"original_polygon_count":nf,"original_PLY_sha256":pin}})
        j["nodes"].append({"name":template,"mesh":scene,"extras":{"original_template_bank":bank,"original_template_index":index,
              "original_shared_station_raw_row":2,"young_spur_index":43,"internode":5,"station_placement_applied":False}})
        j["scenes"].append({"name":template,"nodes":[scene]})
        found.append((xyz,rings,indexes,{"template":template,"bank":bank,"index":index,"original_vertices":nv,"original_polygons":nf,"draw_triangles":len(tris)}))
    j["buffers"]=[{"byteLength":len(binary)}]
    text=json.dumps(j,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    text+=b" "*(-len(text)%4);binary.extend(b"\0"*(-len(binary)%4))
    glb=struct.pack("<4sII",b"glTF",2,12+8+len(text)+8+len(binary))+struct.pack("<I4s",len(text),b"JSON")+text+struct.pack("<I4s",len(binary),b"BIN\0")+binary
    # Decode the packed deliverable and verify accessors and original donor payload.
    magic,version,n=struct.unpack_from("<4sII",glb)
    need((magic,version,n)==(b"glTF",2,len(glb)),"invalid GLB header")
    nt,jt=struct.unpack_from("<I4s",glb,12); ng,bt=struct.unpack_from("<I4s",glb,20+nt)
    ngdata=glb[28+nt:];rt=json.loads(glb[20:20+nt])
    need((jt,bt,ng)==(b"JSON",b"BIN\0",len(ngdata)) and len(rt["scenes"])==len(rt["nodes"])==len(rt["meshes"])==2,"invalid two-scene GLB")
    for n,(xyz,rings,idx,_) in enumerate(found):
        def view_bytes(ac):
            v=rt["bufferViews"][rt["accessors"][ac]["bufferView"]]
            a=v["byteOffset"];return ngdata[a:a+v["byteLength"]]
        need(rt["scenes"][n]["nodes"]==[n] and rt["nodes"][n]["mesh"]==n and
             original_xyz(view_bytes(2*n))==xyz and view_bytes(2*n+1)==idx and
             base64.b64decode(rt["meshes"][n]["extras"]["original_polygon_ring_base64"],validate=True)==rings,
             "GLB did not retain exact original donor bytes")
    name="Yoshino-R11-Detached-Closed-Bud-and-Corymb.glb"
    put(out/name,glb)
    put(out/"detached-organ-glb.receipt.json",packed({"artifact":name,"bytes":len(glb),"sha256":sha(glb),
        "original_editable_donor_sha256":DONOR,"original_local_xyz_and_polygon_rings_exact_after_binary_decode":True,
        "scenes":[r[-1] for r in found],"no_cameras_materials_or_animations":True,
        "scope":"Detached geometry transport. No host seat, evaluated pose, physical unit calibration, visual or native shader parity.",
        "validation_scope":"Direct GLB container/accessor/scene/ring roundtrip; not an external viewer or Khronos validation run."}))
if __name__=="__main__":
    need(len(sys.argv)==3,"usage: python export_detached_organs_glb.py PINNED_INPUT_FOLDER EMPTY_OUTPUT")
    main(*(Path(x) for x in sys.argv[1:]))
