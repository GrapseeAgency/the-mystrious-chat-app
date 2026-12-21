"""Read the actual GLB and compare its selected native geometry with the capture buffers."""
import argparse,json,struct
from pathlib import Path
from pygltflib import GLTF2
from emit_first_wood_portable import AXIS, CAPTURE, extract_capture, iarr, need, sha

SHA="7b6a2b3bd4127d9c0a8f940064773062ca905f04715cb29f8dd559e99d50059a"

def verify(path,record):
    b=path.read_bytes()
    need(len(b)==314156 and sha(b)==SHA,"exact supplied portable file")
    g=GLTF2().load_binary(str(path));bin=g.binary_blob()
    need(g.scene==0 and len(g.scenes)==2 and len(g.meshes)==2 and len(g.cameras)==1
         and not g.animations and not g.materials and not g.images and not g.skins
         and g.extras["source_detached_capture_sha256"]==CAPTURE and g.extras["narrative_frame"]==1258,
         "exact two unanimated scene scopes")
    need([z.nodes for z in g.scenes]==[[0,3],[4,6]] and g.nodes[0].children==[1,2]
         and g.nodes[4].children==[5] and g.nodes[0].matrix==g.nodes[4].matrix==AXIS,
         "close context and stem-only scene membership")
    need(g.nodes[3].camera==g.nodes[6].camera==0 and g.nodes[3].rotation==g.nodes[6].rotation
         and g.nodes[3].translation==g.nodes[6].translation and g.extras["default_close_camera_is_new"],
         "matched new default review camera")
    def view(i,n):
        d=g.bufferViews[i];off=d.byteOffset or 0
        need(d.buffer==0 and off%4==0 and d.byteLength==n and off+n<=len(bin),"exact buffer extent")
        return bin[off:off+n]
    def attr(i,component,kind,stride):
        a=g.accessors[i]
        need(a.componentType==component and a.type==kind and not a.byteOffset and not a.sparse,"exact accessor description")
        return view(a.bufferView,a.count*stride)
    W={}
    for k,key in enumerate(("stem","grade")):
        d=record[key]; raw=d["raw"];m=g.meshes[k]
        prim,=m.primitives
        need(prim.material is None and not prim.targets and prim.mode==4,"neutral display only")
        pos=attr(prim.attributes.POSITION,5126,"VEC3",12);ib=attr(prim.indices,5123,"SCALAR",2)
        need(pos==raw["vertices"],"exact original native f32 xyz")
        for name,n in m.extras["source_archive_bufferViews"].items():
            need(name in {"edges","loops_verts","offsets"} and view(n,len(raw[name]))==raw[name],"lossless raw indexed native topology")
        need(set(m.extras["source_archive_bufferViews"])=={"edges","loops_verts","offsets"},"source archive topology buffers all present")
        cs=iarr(raw["loops_verts"]);ff=iarr(raw["offsets"])
        tri=[i for a,b in zip(ff,ff[1:]) for j in range(a+1,b-1) for i in (cs[a],cs[j],cs[j+1])]
        need(ib==struct.pack("<"+"H"*len(tri),*tri),"display triangulation, unchanged winding")
        node=g.nodes[1+k];M=d["matrix"]
        need(node.mesh==k and node.matrix==[M[r][q] for q in range(4) for r in range(4)]
             and m.extras["source_matrix_f32_row_major"]==M,"actual source capture world matrix")
        if k==0:need(g.nodes[5].mesh==0 and g.nodes[5].matrix==node.matrix,"optional stem-only view same mesh/matrix")
        W[key]=[tuple(sum(a*b for a,b in zip(row,(*p,1))) for row in M[:3]) for p in struct.iter_unpack("<3f",pos)]
    grade=W["grade"]; z=grade[0][2]
    need(len(grade)==4 and {p[:2] for p in grade}=={(-900.,-900.),(900.,-900.),(-900.,900.),(900.,900.)}
         and all(p[2]==z for p in grade),"actual full original grade plane")
    V=W["stem"]
    crossings=sum((V[a][2]-z)*(V[b][2]-z)<0 for a,b in struct.iter_unpack("<2i",record["stem"]["raw"]["edges"]))
    need(crossings==112 and all(abs(p[0])<900 and abs(p[1])<900 for p in V),"archived mesh/grade metric only")
    return {"glb_sha256":SHA,"glb_bytes":len(b),"source_topology_and_world_affines_exact":True,
            "geometry_only_rederived_archived_edge_crossings":crossings,"no_runtime_contact_claim":True,
            "new_camera":True,"default_joint_and_optional_stem_only":True,"decoder":"pygltflib 1.16.5"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("glb",type=Path);p.add_argument("exact_detached_capture",type=Path);p.add_argument("capture_receipt",type=Path)
    a=p.parse_args()
    print(json.dumps(verify(a.glb,extract_capture(a.exact_detached_capture,a.capture_receipt)),sort_keys=True,indent=2))
