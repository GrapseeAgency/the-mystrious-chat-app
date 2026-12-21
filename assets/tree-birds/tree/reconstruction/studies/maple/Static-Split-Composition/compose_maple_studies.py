#!/usr/bin/env python3
"""Compose the two exact original Maple GLBs by reference. Python 3 stdlib only."""
import argparse
import gzip
import hashlib
import json
import struct
import sys
from pathlib import Path

CORE = {
    "filename": "Maple-R11-Original-Core-Wood-Surfaces.glb",
    "commit": "9e6715de1425be14e092fb7f4b8a475b12bf4279",
    "sha256": "1922a0fe7c07aada99c63c5dc952f929152818625f6340b05f78fc038748d010",
    "bytes": 7955620, "actors": 2889, "accessors": 2900, "id": "source_organ_id",
    "gzip_bytes": 5897673,
    "gzip_sha256": "cb2010c849f85871431cc3a6ae4d47397c5ec6322e15ee60854893b2351ba694",
}
LATERALS = {
    "filename": "Maple-R11-Original-Lateral-Surfaces.glb",
    "commit": "0b1ca6ab13ec3441e444d54536fc49dd3a483004",
    "sha256": "72d9c575f7499a3cf18b344bb8d13bca89afe179f469e97e464614380c9db4f5",
    "bytes": 1433060, "actors": 492, "accessors": 1477, "id": "source_node",
}
SCOPE = ("Reference-only composition of separately published static Maple core wood and lateral meshes. "
         "No geometry copies, positional edits, welding, viewport rendering, evaluated growth, season, foliage, terrain or app.")

def check(test, why):
    if not test:
        raise ValueError(why)

def hash256(b):
    return hashlib.sha256(b).hexdigest()

def read_source(p, pin):
    if p.name == pin["filename"]:
        check(p.stat().st_size == pin["bytes"], "wrong source GLB length")
        b = p.read_bytes()
    elif pin is CORE and p.name == pin["filename"]+".gz":
        check(p.stat().st_size == pin["gzip_bytes"], "wrong core gzip length")
        z = p.read_bytes()
        check(hash256(z) == pin["gzip_sha256"], "wrong core gzip bytes")
        b = gzip.decompress(z)
    else:
        raise ValueError("input name does not match pinned resource")
    check(len(b) == pin["bytes"] and hash256(b) == pin["sha256"], "wrong pinned source GLB bytes")
    check(struct.unpack_from("<4sII", b) == (b"glTF", 2, len(b)), "bad GLB header")
    json_len, json_id = struct.unpack_from("<I4s", b, 12)
    bin_len, bin_id = struct.unpack_from("<I4s", b, 20 + json_len)
    base = 28 + json_len
    check(json_id == b"JSON" and bin_id == b"BIN\0" and base%4 == 0 and
          len(b) == base + bin_len, "wrong GLB chunk layout")
    d = json.loads(b[20:20+json_len])
    check(set(d) == {"asset","scene","scenes","nodes","meshes","materials","buffers","bufferViews","accessors"},
          "unrecognized pinned source document")
    check(d["asset"]["version"]=="2.0" and d["buffers"] == [{"byteLength":bin_len}], "unexpected BIN contract")
    nodes = d["nodes"]
    check(d["scene"]==0 and len(d["scenes"])==1 and len(nodes)==pin["actors"] and
          d["scenes"][0]["nodes"]==list(range(len(nodes))) and len(nodes)==len(d["meshes"]) and
          len(d["accessors"])==pin["accessors"], "wrong source population")
    check(all(set(n) <= {"name","mesh","translation","extras"} for n in nodes), "unexpected source node hierarchy")
    ids = [n["extras"][pin["id"]] for n in nodes]
    check(len(set(ids))==len(ids), "duplicate source selector IDs")
    return d, b, base, ids

def source_graph(core, laterals, cids):
    root = "1c73bbb2b483902c68e1709e"
    p = {oid:n["extras"]["source_parent_id"] for oid,n in zip(cids,core["nodes"])}
    check([k for k,v in p.items() if v is None]==[root], "unexpected root identity")
    for k in p:
        seen = set()
        while k is not None:
            check(k in p and k not in seen, "invalid core parent lineage")
            seen.add(k)
            k = p[k]
        check(root in seen, "core branch does not reach source root")
    parents = {n["extras"]["source_parent_id"] for n in laterals["nodes"]}
    check(len(parents)==305 and parents <= set(p), "unresolved source lateral parents")
    return len(parents)

def append_group(out, src, raw, bin_offset, pin, hidden, label):
    maps = {k:len(out[k]) for k in ("buffers","bufferViews","accessors","materials","meshes","nodes")}
    out["buffers"].append({"uri":pin["filename"],"byteLength":len(raw)})
    for v in src["bufferViews"]:
        check(v["buffer"]==0 and v["byteOffset"]%4==0 and
              v["byteOffset"] + v["byteLength"] <= len(raw)-bin_offset, "invalid source view")
        out["bufferViews"].append({**v,"buffer":maps["buffers"],"byteOffset":v["byteOffset"]+bin_offset})
    for a in src["accessors"]:
        check("sparse" not in a and "bufferView" in a, "unexpected sparse source accessor")
        out["accessors"].append({**a,"bufferView":a["bufferView"]+maps["bufferViews"]})
    out["materials"].extend(src["materials"])
    for m in src["meshes"]:
        check(set(m)=={"primitives"} and len(m["primitives"])==1, "unexpected mesh primitive routing")
        pp = []
        for p in m["primitives"]:
            check(set(p)=={"attributes","indices","material","mode"} and p["mode"]==4, "non-triangle source mesh")
            pp.append({**p,"material":p["material"]+maps["materials"],"indices":p["indices"]+maps["accessors"],
                       "attributes":{k:v+maps["accessors"] for k,v in p["attributes"].items()}})
        out["meshes"].append({**m,"primitives":pp})
    chosen = []
    for i,n in enumerate(src["nodes"]):
        out["nodes"].append({**n,"mesh":n["mesh"]+maps["meshes"]})
        if n["extras"][pin["id"]] not in hidden:
            chosen.append(maps["nodes"]+i)
    root = len(out["nodes"])
    out["nodes"].append({"name":label,"extras":{"selector_key":pin["id"],"selected_actor_count":len(chosen)},
                         **({"children":chosen} if chosen else {})})
    return root,maps,len(chosen)

def gltf_json(obj):
    return (json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")

def mem_slice(raw, start, n):
    check(0<=start<=len(raw) and 0<=n<=len(raw)-start, "out-of-bounds accessor span")
    return memoryview(raw)[start:start+n]

def verify_refs(result, src, raw, base, pin, maps, root, hidden):
    check(result["buffers"][maps["buffers"]] == {"uri":pin["filename"],"byteLength":len(raw)}, "wrong external URI")
    vv = result["bufferViews"]
    aa = result["accessors"]
    spans = hashlib.sha256()
    for i,s in enumerate(src["accessors"]):
        a=aa[maps["accessors"]+i]
        check({**a,"bufferView":a["bufferView"]-maps["bufferViews"]}==s, "altered accessor")
        orig=src["bufferViews"][s["bufferView"]]
        dst=vv[a["bufferView"]]
        check({**dst,"buffer":dst["buffer"]-maps["buffers"],"byteOffset":dst["byteOffset"]-base}==orig,
              "altered source view or binary offset")
        item={5123:2,5126:4}[s["componentType"]]*{"SCALAR":1,"VEC3":3}[s["type"]]
        stride=orig.get("byteStride",item)
        ofs=s.get("byteOffset",0)
        length=(s["count"]-1)*stride+item
        check(item<=stride and ofs+length<=orig["byteLength"], "invalid source accessor length")
        old=mem_slice(raw,base+orig["byteOffset"]+ofs,length)
        linked=mem_slice(raw,dst["byteOffset"]+ofs,length)
        check(old==linked, "referenced source bytes changed")
        spans.update(old)
    actual = result["nodes"][root]
    ids=[]
    for i,n in enumerate(src["nodes"]):
        ni=i+maps["nodes"]
        copied=result["nodes"][ni]
        check({**copied,"mesh":copied["mesh"]-maps["meshes"]}==n,"altered source transform/identity")
        sp=src["meshes"][n["mesh"]]["primitives"][0]
        dp=result["meshes"][copied["mesh"]]["primitives"][0]
        check(dp["indices"]-maps["accessors"]==sp["indices"] and
              dp["material"]-maps["materials"]==sp["material"] and dp["mode"]==sp["mode"] and
              {k:v-maps["accessors"] for k,v in dp["attributes"].items()}==sp["attributes"], "altered mesh routing")
        if n["extras"][pin["id"]] not in hidden:
            ids.append(ni)
    check(actual.get("children",[])==ids and not ({"matrix","translation","rotation","scale","mesh"}&actual.keys()),
          "wrong group selection or transform")
    return spans.hexdigest()

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--core",type=Path,default=Path(CORE["filename"]))
    a.add_argument("--laterals",type=Path,default=Path(LATERALS["filename"]))
    a.add_argument("--scene",choices=("both","core","laterals"),default="both")
    a.add_argument("--hide-core",action="append",default=[],metavar="WOOD_ID")
    a.add_argument("--hide-lateral",action="append",default=[],metavar="SOURCE_NODE")
    q=a.parse_args()
    cc, cb, co, ci=read_source(q.core,CORE)
    la, lb, lo, li=read_source(q.laterals,LATERALS)
    hc, hl=set(q.hide_core),set(q.hide_lateral)
    check(hc<=set(ci) and hl<=set(li),"unknown source selector")
    np=source_graph(cc,la,ci)
    out={"asset":{"version":"2.0","generator":"Maple static original reference composition",
       "extras":{"scope":SCOPE,"core_source":cc["asset"]["extras"],"lateral_source":la["asset"]["extras"],
        "input_pins":[CORE,LATERALS],"attachment_semantics":"Original parent IDs are metadata, not glTF parenting or a surface weld."}},
        "scene":{"both":0,"core":1,"laterals":2}[q.scene],
        "scenes":[],"buffers":[],"bufferViews":[],"accessors":[],"materials":[],"meshes":[],"nodes":[]}
    g,cm,nc=append_group(out,cc,cb,co,CORE,hc,"Core wood · original")
    h,lm,nl=append_group(out,la,lb,lo,LATERALS,hl,"Laterals · original")
    out["scenes"]=[{"name":"Core and laterals · static","nodes":[g,h]},
                   {"name":"Core wood only · static","nodes":[g]},
                   {"name":"Laterals only · static","nodes":[h]}]
    txt=gltf_json(out)
    back=json.loads(txt)
    ca=verify_refs(back,cc,cb,co,CORE,cm,g,hc)
    ll=verify_refs(back,la,lb,lo,LATERALS,lm,h,hl)
    check(len(back["nodes"])==3383 and len(back["meshes"])==3381 and len(back["buffers"])==2
          and back["scenes"]==out["scenes"] and back["scene"]==out["scene"],"composition round-trip mismatch")
    receipt={"scope":SCOPE,"source_sha256":[CORE["sha256"],LATERALS["sha256"]],
             "default_scene":q.scene,"source_actors":{"core":len(ci),"laterals":len(li)},
             "selected_actors":{"core":nc,"laterals":nl},"resolved_lateral_parents":np,
             "exact_referenced_accessor_spans":{"core":len(cc["accessors"]),"laterals":len(la["accessors"])},
             "source_accessor_span_digests":[ca,ll],"external_binary_resources":[x["uri"] for x in out["buffers"]],
             "new_embedded_geometry_bytes":0,"descriptor_sha256":hash256(txt),"descriptor_bytes":len(txt),
             "viewer_or_native_run":False}
    print(json.dumps(receipt,indent=2,ensure_ascii=False),file=sys.stderr)
    sys.stdout.buffer.write(txt)

if __name__=="__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error):
        # A pathname from an environment or user selector is never printed.
        sys.exit("Cannot compose: files, selection or pinned source contract do not match.")
