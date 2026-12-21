"""Compile the unchanged published early Orchard wood to separate neutral glTF scenes."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

POSE_PROVENANCE="7aa82323b60c0609a4b004c1202fb121aa1c561c0524c5457093be8c6938177c"
HABITAT_PROVENANCE="081209ca478fbc584a220e2b7955d0340bb76c18aeac79255de0e5f34f3c3d66"
ORIGINAL_GRADE="7008235fc5dcae2307b856a2ac7b165959b6afed6a8165add39ff447f037118f"
ORIGINAL_ARCHIVE="9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
ROOT="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
LOCI={"2":("Year 02 | Sapling source cage",1,1380,1218),"9":("Year 09 | Juvenile source cage",71,10596,9634)}
YUP=[1,0,0,0,0,0,-1,0,0,1,0,0,0,0,0,1]  # column-major for (x, y, z) -> (x, z, -y)

def need(ok,t):
    if not ok:raise ValueError(t)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(path,h):
    b=path.read_bytes();need(sha(b)==h,"pinned bytes only");return b

def wood(p,stage):
    b=pin(p,stage["gzip_sha256"]); raw=gzip.decompress(b)
    need(sha(raw)==stage["decoded_sha256"],"decoded source geometry hash")
    head,sep,tail=raw.partition(b"end_header\n")
    nv,nf=stage["vertex_count"],stage["face_count"]
    expected=[b"ply",b"format binary_little_endian 1.0",f"element vertex {nv}".encode(),
              b"property float x",b"property float y",b"property float z",f"element face {nf}".encode(),
              b"property list uchar int vertex_indices",b"property ushort wood_object"]
    need(sep and [r for r in head.splitlines() if not r.startswith(b"comment ")]==expected,"unaltered PLY vertex and owner face schema")
    v=tail[:12*nv];j=12*nv;indices=[];runs=[];fv=ff=0
    for r in stage["members"]:
        k,n,fc=r["wood_object"],r["vertex_count"],r["face_count"]
        need(r["first_vertex"]==fv and r["first_face"]==ff and
             sha(v[fv*12:(fv+n)*12])==r["xyz_sha256"],"original owner vertex range or sequence")
        t0=len(indices)//3
        for _ in range(fc):
            degree=tail[j];j+=1
            need(3<=degree<=255,"source polygon size")
            *poly,owner=struct.unpack_from("<"+"i"*degree+"H",tail,j);j+=4*degree+2
            need(owner==k and len(set(poly))==degree and all(fv<=i<fv+n for i in poly),"exact source face owner or range")
            indices.extend(x for i in range(1,len(poly)-1) for x in (poly[0],poly[i],poly[i+1]))
        runs.append([k,t0,len(indices)//3-t0,fv,n,ff,fc])
        fv+=n;ff+=fc
    need(j==len(tail) and (fv,ff)==(nv,nf) and len(runs)==stage["owners"],"complete original wood surfaces")
    return v,indices,runs

def grade(path):
    b=pin(path,ORIGINAL_GRADE)
    vertices=[];faces=[]
    for line in b.decode().splitlines():
        parts=line.split()
        if not parts or parts[0] in ("#","o"):continue
        if parts[0]=="v" and len(parts)==4:vertices.append(tuple(map(float,parts[1:])))
        elif parts[0]=="f":faces.append(tuple(int(x)-1 for x in parts[1:]))
        else:raise ValueError("unexpected original grade layout")
    need(len(vertices)==4 and len(faces)==1 and len(set(faces[0]))==4 and len({p[2] for p in vertices})==1,
         "original full grade quad")
    q=faces[0]
    return b"".join(struct.pack("<3f",*p) for p in vertices),[q[0],q[1],q[2],q[0],q[2],q[3]]

def glb(pose_dir,habitat_dir=None):
    p=json.loads(pin(pose_dir/"Orchard-Raw-Early-Pose-Pair.provenance.json",POSE_PROVENANCE))
    w=p["common_specimen_to_world_f32_row_major"]
    need(p["source_sha256"]==ORIGINAL_ARCHIVE and p["scene"]=="01 • Magnolia | Orchard"
         and sha(struct.pack("<16f",*w))==p["common_specimen_to_world_f32_sha256"]==ROOT,"exact common world basis")
    # The actual archived root matrix remains a node: original position buffer bytes never move.
    world=[w[r*4+c] for c in range(4) for r in range(4)]
    data=bytearray(); views=[];access=[];meshes=[];nodes=[];scenes=[]
    def buf(b,ctype,kind,count,target,limits=None):
        while len(data)%4:data.append(0)
        views.append({"buffer":0,"byteOffset":len(data),"byteLength":len(b),"target":target})
        data.extend(b)
        a={"bufferView":len(views)-1,"componentType":ctype,"count":count,"type":kind}
        if limits:a.update(min=limits[0],max=limits[1])
        access.append(a);return len(access)-1
    def add_mesh(name,xyz,indices,extras):
        v=list(struct.iter_unpack("<3f",xyz))
        need(0<len(v)<65536 and all(math.isfinite(z) for t in v for z in t)
             and all(0<=i<len(v) for i in indices),"faithful glTF display index transport")
        bounds=[[fn(t[i] for t in v) for i in range(3)] for fn in (min,max)]
        pos=buf(xyz,5126,"VEC3",len(v),34962,bounds)
        idx=buf(struct.pack("<"+"H"*len(indices),*indices),5123,"SCALAR",len(indices),34963)
        meshes.append({"name":name,"primitives":[{"attributes":{"POSITION":pos},"indices":idx,"mode":4}],"extras":extras})
        return len(meshes)-1
    out=[]
    for stage,(name,marker,nv,nf) in LOCI.items():
        d=p["endpoints"][stage]
        need((d["vertex_count"],d["face_count"],d["author_clock_knot_frame"])==(nv,nf,marker),"exact named comparison target")
        xyz,idx,runs=wood(pose_dir/d["asset"],d)
        m=add_mesh(name,xyz,idx,{"source_width_units":"metres","chronology":"Archived cage/key clock only.",
                               "original_face_owner_runs":runs,
                               "columns":["wood_object","first_display_triangle","triangle_count","first_source_vertex","vertex_count","first_source_face","face_count"],
                               "original_ply_sha256":d["decoded_sha256"],"editorial_winding":"Triangle fan display; original n-gons in published PLY."})
        start=len(nodes)
        nodes.extend([{"name":"Original Orchard world axes → glTF Y-up","matrix":YUP,"children":[start+1]},
                      {"name":name,"mesh":m,"matrix":world},
                      {"name":"Same-scale comparison camera | new review view","camera":0,"translation":[0,2.35,12]}])
        scenes.append({"name":name,"nodes":[start,start+2],"extras":{"raw_archived_key_clock_knot_frame":marker,"evaluated_frame":None,"habitat_mounted":False}})
        out.append({"scene":name,"display_triangles":len(idx)//3,"vertex_count":nv,"original_polygons":nf,
                    "original_vertex_bytes_sha256":sha(xyz),"original_ply_sha256":d["decoded_sha256"]})
    if habitat_dir is not None:
        h=json.loads(pin(habitat_dir/"Orchard-Root-Habitat.provenance.json",HABITAT_PROVENANCE))
        need(h["master_sha256"]==ORIGINAL_ARCHIVE and h["scene"]==p["scene"]
             and h["prior_wood_world_matrix_sha256"]==ROOT,"same archived realm, not a common date")
        xyz,idx=grade(habitat_dir/"Orchard-Original-Grade.obj")
        name="Original grade only | separate reference"
        m=add_mesh(name,xyz,idx,{"scope":"Original archived full independent grade, not a mounted stem/soil claim."})
        j=len(nodes)
        nodes.extend([{"name":"Original Orchard world axes → glTF Y-up","matrix":YUP,"children":[j+1]},
                      {"name":name,"mesh":m}])
        scenes.append({"name":name,"nodes":[j],"extras":{"evaluated_frame":None,"mount":None}})
    while len(data)%4:data.append(0)
    doc={"asset":{"version":"2.0","generator":"Original Orchard raw wood comparison recipe"},"scene":0,
         "scenes":scenes,"nodes":nodes,"meshes":meshes,"bufferViews":views,"accessors":access,
         "buffers":[{"byteLength":len(data)}],"cameras":[{"name":"New review camera, common fixed scale",
             "type":"orthographic","orthographic":{"xmag":3.0,"ymag":3.0,"znear":.05,"zfar":30.}}],
         "extras":{"archive":ORIGINAL_ARCHIVE,"stage_scope":"Two separate original absolute stored-coordinate cages, no animation or native frame parity.",
                   "camera_scope":"New neutral comparison camera, not an original or render camera.","soil_seating":None,"verge_not_exported":True}}
    need(len(scenes)==2+(habitat_dir is not None) and "animations" not in doc,"no composed frame, clip, or morph")
    body=json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    body+=b" "*(-len(body)%4)
    compiled=struct.pack("<4sII",b"glTF",2,28+len(body)+len(data))+struct.pack("<I4s",len(body),b"JSON")+body+struct.pack("<I4s",len(data),b"BIN\0")+data
    return compiled,{"format":"GLB 2.0","scene_count":len(scenes),"new_shared_comparison_camera":True,"isolated_original_grade":habitat_dir is not None,
                     "raw_stage_records":out,"no_morph_or_mount":True,"glb_bytes":len(compiled),"glb_sha256":sha(compiled)}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("published_pose_pair_dir",type=Path)
    p.add_argument("--separate-grade",type=Path)
    p.add_argument("--receipt-only",action="store_true")
    a=p.parse_args()
    image,proof=glb(a.published_pose_pair_dir,a.separate_grade)
    if a.receipt_only:print(json.dumps(proof,ensure_ascii=False,indent=2,sort_keys=True))
    else:sys.stdout.buffer.write(image)
