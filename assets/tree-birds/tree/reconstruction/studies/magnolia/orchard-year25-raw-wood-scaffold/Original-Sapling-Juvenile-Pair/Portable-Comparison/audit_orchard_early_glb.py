"""Read-only independent GLB decode of the exact small Orchard interchange handoff."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct
from pygltflib import GLTF2

GLB="0fee92c1f0c9c864d673d74721343cd2d10d9d771089f3ba73ec895c6bf2d4a7"
POSE="7aa82323b60c0609a4b004c1202fb121aa1c561c0524c5457093be8c6938177c"
GRADE="7008235fc5dcae2307b856a2ac7b165959b6afed6a8165add39ff447f037118f"
ROOT="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
AXIS=[1,0,0,0,0,0,-1,0,0,1,0,0,0,0,0,1]

def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def audit(glb,pose,grade):
    raw=glb.read_bytes()
    need(len(raw)==292824 and sha(raw)==GLB,"exact compiled asset")
    g=GLTF2().load_binary(str(glb));payload=g.binary_blob()
    need(g.scene==0 and len(g.scenes)==len(g.meshes)==3 and len(g.cameras)==1 and len(g.nodes)==8
         and not g.animations and not g.materials and not g.images and not g.skins and not g.extensionsUsed,"three separate neutral scenes only")
    camera=g.cameras[0]
    c=camera.orthographic
    need(camera.type=="orthographic" and (c.xmag,c.ymag,c.znear,c.zfar)==(3,3,.05,30),
         "explicit review camera projection")
    prm=pose/"Orchard-Raw-Early-Pose-Pair.provenance.json"
    pb=prm.read_bytes();need(sha(pb)==POSE,"exact original wood provenance")
    meta=json.loads(pb)
    mat=meta["common_specimen_to_world_f32_row_major"]
    need(sha(struct.pack("<16f",*mat))==ROOT,"pinned exact transform")
    world=[mat[r*4+i] for i in range(4) for r in range(4)]
    s=[]
    def acc(i,ctype,typ):
        a=g.accessors[i];v=g.bufferViews[a.bufferView]
        need(a.componentType==ctype and a.type==typ and not a.normalized and not a.sparse
             and v.byteStride is None and v.buffer==0,"original serialization accessor layout")
        size=a.count*({"VEC3":12,"SCALAR":2}[typ])
        start=(v.byteOffset or 0)+(a.byteOffset or 0)
        need(size==v.byteLength and start+size<=len(payload),"accessor extent and backing BIN")
        return a.count,payload[start:start+size]
    for i,sc in enumerate(g.scenes):
        need(sc.nodes==([i*3,i*3+2] if i<2 else [6]),"separate scene topology or stray context")
        root=g.nodes[sc.nodes[0]]
        need(root.matrix==AXIS and root.children==[sc.nodes[0]+1],"one explicit original axes transport")
        node=g.nodes[root.children[0]];need(node.mesh==i,"wrong source geometry in scene")
        mesh=g.meshes[i];prim,=mesh.primitives
        need(prim.mode==4 and not prim.targets and prim.material is None,"no morph or appearance")
        nv,xyz=acc(prim.attributes.POSITION,5126,"VEC3")
        ct,ib=acc(prim.indices,5123,"SCALAR")
        I=list(struct.unpack("<"+"H"*ct,ib))
        if i<2:
            a=meta["endpoints"][("2","9")[i]]
            cam=g.nodes[sc.nodes[1]]
            need(cam.camera==0 and cam.translation==[0,2.35,12] and node.matrix==world
                 and not sc.extras["habitat_mounted"],"one identical explicit comparison-camera transform and wood basis")
            b=(pose/a["asset"]).read_bytes();need(sha(b)==a["gzip_sha256"],"source compressed PLY")
            rawply=gzip.decompress(b);need(sha(rawply)==a["decoded_sha256"],"source decoded PLY")
            geom=rawply.split(b"end_header\n",1)[1]
            need(nv==a["vertex_count"] and xyz==geom[:12*nv],"exact independent decoder source POSITION bytes")
            at=12*nv;tri=[];runs=[]
            for r in a["members"]:
                t0=len(tri)//3
                for j in range(r["face_count"]):
                    n=geom[at];at+=1
                    *face,k=struct.unpack_from("<"+"i"*n+"H",geom,at);at+=4*n+2
                    need(k==r["wood_object"],"source face owner")
                    tri.extend(t for q in range(1,n-1) for t in (face[0],face[q],face[q+1]))
                runs.append([r["wood_object"],t0,len(tri)//3-t0,r["first_vertex"],r["vertex_count"],r["first_face"],r["face_count"]])
            need(at==len(geom) and tri==I and mesh.extras["original_face_owner_runs"]==runs,"exact source face fan and stable owner ranges")
            s.append({"scene":sc.name,"vertices":nv,"triangles":ct//3,"owners":len(runs),"position_sha256":sha(xyz),"no_grade_or_verge":True})
        else:
            b=grade.read_bytes();need(sha(b)==GRADE,"unchanged optional grade asset")
            vel=[list(map(float,l.split()[1:])) for l in b.decode().splitlines() if l.startswith("v ")]
            q,=[tuple(int(x)-1 for x in l.split()[1:]) for l in b.decode().splitlines() if l.startswith("f ")]
            need(nv==4 and xyz==b"".join(struct.pack("<3f",*v) for v in vel) and I==[q[0],q[1],q[2],q[0],q[2],q[3]]
                 and node.camera is None and sc.extras.get("mount") is None,"authentic isolated grade positions, independent scene")
            s.append({"scene":sc.name,"vertices":4,"triangles":2,"no_wood_or_verge":True})
    return {"blend_load":False,"renderer_used":False,"app_imported":False,"decoder":"pygltflib 1.16.5 serialized GLB2",
            "glb_sha256":GLB,"glb_bytes":len(raw),"review_camera_is_author_added":True,"components":s}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("glb",type=Path);p.add_argument("published_pose_dir",type=Path);p.add_argument("published_grade_obj",type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.glb,a.published_pose_dir,a.published_grade_obj),ensure_ascii=False,sort_keys=True,indent=2))
