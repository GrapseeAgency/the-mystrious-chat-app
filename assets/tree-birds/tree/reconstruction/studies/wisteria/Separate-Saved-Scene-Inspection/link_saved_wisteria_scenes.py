"""Link two byte-pinned standalone GLBs as separate glTF inspection scenes.

No embedded geometry or geometry copying; external resources are the complete
preexisting GLBs treated as opaque bytes via buffer-view offsets. No viewer,
frame synthesis, realignment or changes to the inputs. Only these pins allowed.
"""
import argparse,copy,hashlib,json,struct
from pathlib import Path

CEDAR={
 "name":"f832 | mature cedar trainer and central braid — saved cages",
 "sha":"d8c6724f261f56ef753c5298222eb9464b8823bb26dc243b106e75d8f5e4e1f6",
 "blob":"816c93700cf62a427fc32d9eb0d35fde9b4613e6",
 "bytes":336104,"mesh_count":35,"animations":0,
 "uri":"../Fujidana-Mature-Cedar-And-Braid-Saved-Cages/Wisteria-Mature-Cedar-and-Braid-Saved-Cages.glb"}
BIRD={
 "name":"f726 | Mejiro branch-local cages — f720–749 body and wing cues",
 "sha":"8e5d37d6e5a582a84a3c7d032079f9e0f7eae52e121c2f2578d888d2a86d7a16",
 "blob":"7ce1a4d041dbeca6c18b8c9238f7da5a85084a73",
 "bytes":82432,"mesh_count":7,"animations":1,
 "uri":"../Mejiro-F726-Original-Perch-Saved-Cages/Local-Hinge-Motion/Wisteria-Mejiro-Saved-Body-and-Wing-Hinge-Motion.glb"}
FIELDS=("bufferViews","accessors","materials","meshes","nodes","animations")
NAME="Wisteria-Separate-Saved-Scene-Inspection.gltf"
EXPECTED_FIELDS={"asset","buffers","bufferViews","accessors","materials","meshes","nodes","animations","scene","scenes","extensionsUsed"}

def req(ok,why):
    if not ok:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(o):return json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def blob_sha(data):return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def take(path,key):
    b=path.read_bytes()
    req(len(b)==key["bytes"] and sha(b)==key["sha"] and blob_sha(b)==key["blob"],"wrong precise source GLB")
    magic,v,size=struct.unpack_from("<4sII",b); jj,jtag=struct.unpack_from("<I4s",b,12)
    bb,btag=struct.unpack_from("<I4s",b,20+jj);start=jj+28
    req((magic,v,size,jtag,btag)==(b"glTF",2,len(b),b"JSON",b"BIN\0")
        and len(b)==start+bb and start%4==0,"unsupported binary source closure")
    src=json.loads(b[20:20+jj])
    req(set(src)<=EXPECTED_FIELDS and src["asset"]["version"]=="2.0" and len(src["scenes"])==1
        and src["scene"]==0 and len(src["meshes"])==key["mesh_count"] and len(src.get("animations",[]))==key["animations"]
        and src["buffers"]==[{"byteLength":bb}] and src.get("extensionsUsed",[])==["KHR_materials_unlit"],
        "source has unsupported dependencies or scene structure")
    return b,src,start

def add_index(row,key,d,n,optional=False):
    if optional and key not in row:return
    t=row[key];req(type(t) is int and 0<=t<n,"unsupported local index")
    row[key]=t+d
def remap(src,d,which,start):
    s=copy.deepcopy(src);length={k:len(s.get(k,[])) for k in FIELDS}
    for v in s["bufferViews"]:
        req(v["buffer"]==0 and v.get("byteOffset",0)%4==0 and v["byteLength"]>0,"wrong original resource view")
        v["buffer"]=which; v["byteOffset"]=start+v.get("byteOffset",0)
    for a in s["accessors"]:
        req("sparse" not in a and "extensions" not in a,"unsupported accessor encoding")
        add_index(a,"bufferView",d["bufferViews"],length["bufferViews"])
    for m in s["materials"]:
        req(set(m.get("extensions",{}))=={"KHR_materials_unlit"} and
            not any(x in m for x in ("normalTexture","emissiveTexture","occlusionTexture")) and
            not any(x in m.get("pbrMetallicRoughness",{}) for x in ("baseColorTexture","metallicRoughnessTexture")),
            "source has nonportable material dependencies")
    for m in s["meshes"]:
        for p in m["primitives"]:
            req(p.get("mode",4)==4 and "extensions" not in p and "targets" not in p,"unexpected source mesh payload")
            add_index(p,"indices",d["accessors"],length["accessors"])
            add_index(p,"material",d["materials"],length["materials"])
            for k in p["attributes"]:
                add_index(p["attributes"],k,d["accessors"],length["accessors"])
    def remap_nodes(seq):
        req(all(type(v) is int and 0<=v<length["nodes"] for v in seq),"source node outside its own graph")
        return [v+d["nodes"] for v in seq]
    for node in s["nodes"]:
        req(not any(k in node for k in ("extensions","camera","skin")),"unexpected source object special dependency")
        add_index(node,"mesh",d["meshes"],length["meshes"],True)
        if "children" in node:node["children"]=remap_nodes(node["children"])
    for a in s.get("animations",[]):
        for sm in a["samplers"]:
            add_index(sm,"input",d["accessors"],length["accessors"])
            add_index(sm,"output",d["accessors"],length["accessors"])
        for c in a["channels"]:
            req(c["target"]["path"]=="rotation" and 0<=c["sampler"]<len(a["samplers"]),
                "unexpected animation beyond original hinge rotations")
            add_index(c["target"],"node",d["nodes"],length["nodes"])
    roots=remap_nodes(s["scenes"][0]["nodes"])
    return s,roots

def verify_separated(doc, source_sets):
    owned=[]
    for sc in doc["scenes"]:
        seen=set();stack=list(sc["nodes"])
        while stack:
            n=stack.pop()
            req(n not in seen and 0<=n<len(doc["nodes"]),"mixed, shared, cyclic or invalid node graph")
            seen.add(n);stack.extend(doc["nodes"][n].get("children",[]))
        owned.append(seen)
    req(owned==source_sets and not owned[0]&owned[1] and len(owned[0]|owned[1])==len(doc["nodes"]),
        "scene graphs are not disjoint exact original choices")
    req(len(doc["animations"])==1 and all(
        c["target"]["node"] in owned[1] for c in doc["animations"][0]["channels"]), "bird cue targets non-bird scene")
    return [len(x) for x in owned]

def assemble(paths):
    policy=(CEDAR,BIRD)
    data={"asset":{"version":"2.0","generator":"Exact reference-only Wisteria inspection index"},
        "scene":0,"scenes":[],"buffers":[],"extensionsUsed":["KHR_materials_unlit"],
        "extras":{"scope":"two independent source study scenes; no frame composite, world alignment, or plant reconstruction"}}
    for k in FIELDS:data[k]=[]
    bindings=[]; sets=[]; sources=[]
    for j,(p,key) in enumerate(zip(paths,policy)):
        binary,src,start=take(p,key);off={k:len(data[k]) for k in FIELDS}
        normalized,roots=remap(src,off,j,start)
        sets.append(set(range(off["nodes"],off["nodes"]+len(src["nodes"]))))
        data["buffers"].append({"byteLength":len(binary),"uri":key["uri"]})
        for k in FIELDS:
            data[k].extend(normalized.get(k,[]))
        data["scenes"].append({"name":key["name"],"nodes":roots,
            "extras":{"originalSceneAssetSHA256":key["sha"],"standaloneSource":key["uri"]}})
        edges=[]
        for idx,v in enumerate(src["bufferViews"]):
            bv=v.get("byteOffset",0);n=v["byteLength"]
            req(bv+n<=src["buffers"][0]["byteLength"],"source buffer view exceeds opaque resource")
            new=data["bufferViews"][off["bufferViews"]+idx]
            req(new["buffer"]==j and new["byteOffset"]==start+bv and new["byteLength"]==n and
                start+bv+n<=len(binary),"redirected range differs")
            edges.append((new["byteOffset"],n,sha(binary[start+bv:start+bv+n])))
        bindings.append({"scene_index":j,"name":key["name"],"uri":key["uri"],"asset_sha256":key["sha"],
            "asset_git_blob":key["blob"],"asset_bytes":len(binary),"original_meshes":len(src["meshes"]),
            "original_animations":len(src.get("animations",[])),"linked_buffer_views":len(edges),
            "linked_exact_byte_range_fingerprint_SHA256":sha(dump(edges))})
        sources.append((src,start,binary))
    reach=verify_separated(data,sets)
    encoded=dump(data)+b"\n"
    check=json.loads(encoded)
    req(check==data and all("uri" in b and not b["uri"].startswith("data:") for b in check["buffers"]),
        "embedded binaries or scene transport divergence")
    for j,(src,offset,b) in enumerate(sources):
        original=[(v.get("byteOffset",0),v["byteLength"]) for v in src["bufferViews"]]
        got=[(v["byteOffset"]-offset,v["byteLength"]) for v in check["bufferViews"] if v["buffer"]==j]
        req(got==original,"serialized original byte windows changed")
    report={"artifact":NAME,"bytes":len(encoded),"sha256":sha(encoded),
        "linked_scenes":bindings,"scene_reachable_nodes":reach,"duplicated_binary_bytes":0,
        "scope":"source-native timing labels only, no overlay, camera alignment, live evaluation or viewer check"}
    return encoded,report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("published_cedar_glb",type=Path);p.add_argument("published_mejiro_clip_glb",type=Path)
    p.add_argument("fresh_output_directory",type=Path);a=p.parse_args()
    result,receipt=assemble((a.published_cedar_glb,a.published_mejiro_clip_glb))
    d=a.fresh_output_directory;req(not d.exists() and d.parent.is_dir(),"fresh output only")
    d.mkdir(mode=0o700)
    for n,b in ((NAME,result),("linked-scene-inspection.receipt.json",json.dumps(receipt,ensure_ascii=False,indent=2).encode()+b"\n")):
        with (d/n).open("xb") as f:f.write(b)
    print(json.dumps(receipt,ensure_ascii=False,indent=2))
