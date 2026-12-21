"""Optional source-only standard-glTF fallback of a bounded original Maple leaf subset."""
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
PIN="2de5149f03583416a99c38ddbbb1a6b8a1324dcf55e60ad88fb67b8893f1f446"
COMMIT="a13afa0479431d3d40983ff20fe760faae8197c8"
CAP=32
def ck(ok,label):
    if not ok:raise ValueError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return json.dumps(v,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
def parse(b):
    magic,v,n,jlen,j=struct.unpack_from("<4sIII4s",b)
    size,tag=struct.unpack_from("<I4s",b,20+jlen)
    ck((magic,v,n,j,tag)==(b"glTF",2,len(b),b"JSON",b"BIN\0") and 28+jlen+size==len(b),"GLB chunks")
    return json.loads(b[20:20+jlen]),memoryview(b)[28+jlen:]
def make(path,n):
    ck(6<=n<=CAP and path.stat().st_size==582664,"bounded input/subset size")
    b=path.read_bytes();ck(sha(b)==PIN,"pinned input")
    d,old=parse(b)
    e,=d["nodes"];mesh,=d["meshes"]
    ck(e["mesh"]==0 and d["extensionsRequired"]==["EXT_mesh_gpu_instancing"],"source extension")
    extras=e["extras"]
    ids=extras["instance_identity"]
    ck(len(ids)==1727 and len({(k,tuple(i)) for k,i in ids})==1727,"source occurrence identities")
    def rawview(i):
        p=d["bufferViews"][i];o=p["byteOffset"];l=p["byteLength"]
        ck(p["buffer"]==0 and 0<=o<=len(old)-l,"source buffer range")
        return old[o:o+l]
    routes=e["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
    def poses(key,width):
        a=d["accessors"][routes[key]]
        ck(a["componentType"]==5126 and a["type"]=="VEC"+str(width) and a["count"]==1727 and
            a.get("byteOffset",0)==0,"source TRS accessor")
        x=rawview(a["bufferView"])
        ck(len(x)==1727*width*4,"source TRS stride")
        return list(struct.iter_unpack("<"+"f"*width,x))
    t,q,s=[poses(k,x) for k,x in [("TRANSLATION",3),("ROTATION",4),("SCALE",3)]]
    matmeta=extras["archival_blender_world_matrices"];w=rawview(matmeta["bufferView"])
    ck(matmeta["matrix_count"]==1727 and len(w)==1727*128 and
       sha(w)=="9c5b804e1e240ef65b13edf1366678741b64c06d6f811af40c0a57e96cd2d119","source exact matrix archive")
    rank=sorted(range(len(ids)),key=lambda i:sha(enc(ids[i])))
    per={}
    for i in rank:per.setdefault(ids[i][0],i)
    ck(len(per)==6,"six native owner cohort")
    chosen=set(per.values())
    for i in rank:
        if len(chosen)==n:break
        chosen.add(i)
    chosen=sorted(chosen)
    ck(len(chosen)==n,"selection cardinality")

    # Only the binary views referenced by one unchanged source prototype are
    # copied; no vertices are duplicated for any occurrence.
    dst={"asset":{"version":"2.0","generator":"Maple optional standard-node leaf subset",
         "extras":{"source_commit":COMMIT,"source_glb_sha256":PIN,
          "scope":"Bounded neutral subset of original f2897 slot01 occurrences. No full canopy, wood, attachment, shading or app/performance claim.",
          "case":"No EXT_mesh_gpu_instancing needed. Still submits separate nodes.",
          "original_slot_material_names_unpaired":d["asset"]["extras"]["native_material_names_unpaired"]}},
         "scene":0,"scenes":[{"name":"Maple original f2897 subset | neutral","nodes":[0]}],
         "nodes":[],"meshes":[],"materials":d["materials"],"bufferViews":[],"accessors":[],"buffers":[]}
    new=bytearray();views={};acc={}
    def addview(x,align=4,base=None):
        new.extend(bytes((-len(new))%align));start=len(new);new.extend(x)
        v={**(base or {}),"buffer":0,"byteOffset":start,"byteLength":len(x)}
        i=len(dst["bufferViews"]);dst["bufferViews"].append(v);return i
    def repack(i):
        if i in acc:return acc[i]
        a=d["accessors"][i];k=a["bufferView"]
        if k not in views:views[k]=addview(rawview(k),base=d["bufferViews"][k])
        acc[i]=len(dst["accessors"]);dst["accessors"].append({**a,"bufferView":views[k]})
        return acc[i]
    primitives=[]
    for p in mesh["primitives"]:
        primitives.append({**p,"indices":repack(p["indices"]),
                            "attributes":{key:repack(i) for key,i in p["attributes"].items()}})
    dst["meshes"]=[{**mesh,"primitives":primitives}]
    geo_bytes=len(new)
    sealed=b"".join(w[i*128:(i+1)*128] for i in chosen)
    mv=addview(sealed,8)
    dst["nodes"].append({"name":"Original f2897 bounded leaf cohort","children":list(range(1,n+1)),
      "extras":{"archival_blender_world_matrices":{"bufferView":mv,"matrix_layout":"little-endian float64 row-major 4x4","matrix_count":n}}})
    for i in chosen:
        ck(all(math.isfinite(a) for a in (*t[i],*q[i],*s[i])) and all(x>0 for x in s[i]),"source TRS values")
        dst["nodes"].append({"name":f"Original occurrence {i:04d}","mesh":0,"translation":t[i],"rotation":q[i],"scale":s[i],
        "extras":{"original_occurrence_index":i,"source_owner":ids[i][0],"native_persistent_occurrence_tuple":ids[i][1]}})
    new.extend(bytes((-len(new))%4))
    dst["buffers"]=[{"byteLength":len(new)}]
    js=enc(dst);js+=b" "*((-len(js))%4)
    out=struct.pack("<4sII",b"glTF",2,28+len(js)+len(new))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(new),b"BIN\0")+new
    ck(len(out)<=150000,"output byte cap")
    dd,rb=parse(out)
    def packedview(i):
        z=dd["bufferViews"][i];st=z["byteOffset"];return rb[st:st+z["byteLength"]]
    ck(len(dd["meshes"])==1 and "extensionsRequired" not in dd and packedview(mv)==sealed,"archive serialization")
    ck(all(packedview(b)==rawview(a) for a,b in views.items()),"exact shared geometry bytes")
    for j,(i,node) in enumerate(zip(chosen,dd["nodes"][1:])):
        x=node["extras"];ck(node["mesh"]==0 and x=={"original_occurrence_index":i,"source_owner":ids[i][0],
                  "native_persistent_occurrence_tuple":ids[i][1]} and
                  tuple(node["translation"])==t[i] and tuple(node["rotation"])==q[i] and tuple(node["scale"])==s[i] and
                  packedview(mv)[j*128:(j+1)*128]==w[i*128:(i+1)*128],"byte-preserving occurrence order")
    return out,{"scope":"Optional standard-node fallback generator output, no renderer or device verification.",
                "expected_source_sha256":PIN,"selected_instances":n,"full_cohort_count":1727,
                "native_owners_retained":6,"one_shared_prototype":True,"geometry_section_bytes_including_alignment":geo_bytes,
                "prototype_triangles":7006,"unculled_triangles_upper_bound":7006*n,
                "exact_archival_matrix_slice_sha256":sha(sealed),"exact_published_trs_and_occurrence_identities":True,
                "generated_glb_bytes":len(out),"generated_glb_sha256":sha(out)}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("--count",type=int,default=16)
    p.add_argument("--receipt-only",action="store_true")
    q=p.parse_args();b,r=make(q.source,q.count)
    if not q.receipt_only:sys.stdout.buffer.write(b)
    print(json.dumps(r,indent=2),file=sys.stdout if q.receipt_only else sys.stderr)
if __name__=="__main__":main()
