"""Offline, stdout-only GLB of previously published raw study assets.

No network, Blender, asset edits, placement fitting, or saved intermediate copies.
"""
import argparse,gzip,hashlib,io,json,math,struct,sys
from pathlib import Path

PIN="7df61959f5b06ee7dd8a9f96d919c95120d53b581a4922789ac737fe92443079"
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(directory,pin):
    p=directory/pin["filename"]
    need(p.is_file() and p.stat().st_size==pin["bytes"],"missing exact referenced file")
    b=p.read_bytes();need(sha(b)==pin["sha256"],"referenced byte pin mismatch")
    return b

def ply(b,a):
    with gzip.GzipFile(fileobj=io.BytesIO(b)) as g:p=g.read(a["decoded_ply_bytes"]+1)
    need(len(p)==a["decoded_ply_bytes"] and sha(p)==a["decoded_ply_sha256"],"decoded raw PLY hash")
    sep=b"end_header\n";j=p.index(sep)
    header=p[:j].decode("ascii").splitlines()
    marker="property ushort wood_object" if a["face_tag"]=="wood_object" else "property uint source_blade_index"
    expected=["ply","format binary_little_endian 1.0",f"element vertex {a['vertices']}",
         "property float x","property float y","property float z",f"element face {a['polygons']}",
         "property list uchar int vertex_indices",marker]
    need([x for x in header if not x.startswith("comment ")]==expected,"original PLY schema")
    off=j+len(sep);end=off+12*a["vertices"];v=p[off:end];polys=[];off=end
    for _ in range(a["polygons"]):
        count=p[off];off+=1
        need(3<=count<=255,"unexpected polygon degree in approved assets")
        f=struct.unpack_from("<"+"i"*count,p,off);off+=4*count
        off+=2 if a["face_tag"]=="wood_object" else 4
        polys.append(f)
    need(off==len(p),"PLY face coverage")
    return v,polys

def obj(b,a):
    v=[];f=[]
    for ln in b.decode().splitlines():
        q=ln.split()
        if not q or q[0] in ("#","o"):continue
        if q[0]=="v" and len(q)==4:v.extend(float(x) for x in q[1:])
        elif q[0]=="f":f.append(tuple(int(x)-1 for x in q[1:]))
        else:raise ValueError("Unexpected original grade OBJ fields")
    need(len(v)==3*a["vertices"] and len(f)==a["polygons"],"grade counts differ")
    return struct.pack("<"+"f"*len(v),*v),f

def build(spec,wood_dir,habitat_dir,excluded):
    wp,hp=spec["provenance_dependencies"]
    W=json.loads(read(wood_dir,wp));H=json.loads(read(habitat_dir,hp))
    need(W["master_sha256"]==H["master_sha256"]==spec["master_sha256"] and
         W["scene"]==H["scene"]==spec["scene"],"different originals or scenes")
    need(W["original_specimen_to_world_le_f32_sha256"]==H["prior_wood_world_matrix_sha256"]==spec["wood_world_matrix_sha256"],
         "archived wood/world registration mismatch")
    wood=next(a for a in spec["assets"] if a["id"]=="wood")
    need(wood["world_matrix_row_major"]==W["original_specimen_to_world_row_major"] and
         sha(struct.pack("<16f",*wood["world_matrix_row_major"]))==spec["wood_world_matrix_sha256"],
         "authoritative root matrix mismatch")
    for a in spec["assets"]:
        if a["id"]!="wood":
            need(a["world_matrix_row_major"]==[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],"non-wood already in original world axes")
    # Parent-axis rotation only: original Z-up (x,y,z) becomes glTF (x,z,-y).
    nodes=[{"name":"Original Orchard world axis conversion","matrix":[1,0,0,0,0,0,-1,0,0,1,0,0,0,0,0,1],"children":[]}]
    data=bytearray(); views=[]; accessories=[]; meshes=[]
    def accessor(payload,component,count,kind,target,limits=None):
        while len(data)%4:data.append(0)
        views.append({"buffer":0,"byteOffset":len(data),"byteLength":len(payload),"target":target})
        data.extend(payload)
        a={"bufferView":len(views)-1,"componentType":component,"count":count,"type":kind}
        if limits:a.update(min=limits[0],max=limits[1])
        accessories.append(a);return len(accessories)-1
    for asset in spec["assets"]:
        name=asset["id"]
        if name in excluded:continue
        b=read(wood_dir if name=="wood" else habitat_dir,asset)
        v,faces=obj(b,asset) if name=="grade" else ply(b,asset)
        original=list(struct.iter_unpack("<3f",v))
        need(len(original)==asset["vertices"] and len(faces)==asset["polygons"] and
             all(math.isfinite(x) for q in original for x in q),"vertex topology/finite count")
        need(all(3<=len(f) and len(set(f))==len(f) and all(0<=j<len(original) for j in f) for f in faces),
             "original polygon coverage")
        indices=[j for f in faces for k in range(1,len(f)-1) for j in (f[0],f[k],f[k+1])]
        # Preserve original f32 coordinate bytes; only an explicit display triangulation is used.
        need(len(original)<=65536,"16-bit index cap")
        position=accessor(v,5126,len(original),"VEC3",34962,(
             [min(q[i] for q in original) for i in range(3)],[max(q[i] for q in original) for i in range(3)]))
        idx=accessor(struct.pack("<"+"H"*len(indices),*indices),5123,len(indices),"SCALAR",34963)
        mat=asset["world_matrix_row_major"]
        node={"name":asset["name"],"mesh":len(meshes),
              "matrix":[mat[r*4+c] for c in range(4) for r in range(4)],
              "extras":{"source":asset["url"],"source_sha256":asset["sha256"],"layer_id":name,
                        "record":"Raw unmodified geometry orientation; no grounding adjustment."}}
        nodes[0]["children"].append(len(nodes));nodes.append(node)
        meshes.append({"name":asset["name"],"primitives":[{"attributes":{"POSITION":position},"indices":idx}],
                       "extras":{"original_polygon_count":len(faces),"topology":"portable triangle-fan display only; exact source polygons remain in pinned file"}})
    need(meshes,"at least one layer required")
    while len(data)%4:data.append(0)
    d={"asset":{"version":"2.0","generator":"Exact archived Magnolia Orchard composition"},
       "scene":0,"scenes":[{"nodes":[0]}],"nodes":nodes,"meshes":meshes,
       "buffers":[{"byteLength":len(data)}],"bufferViews":views,"accessors":accessories,
       "extras":{"composition_sha256":PIN,"scope":spec["scope"],"master_sha256":spec["master_sha256"],
                 "seating":None,"source_polygons_are_not_modified":True}}
    body=json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    body+=b" "*(-len(body)%4)
    return (struct.pack("<4sII",b"glTF",2,12+8+len(body)+8+len(data))+
            struct.pack("<I4s",len(body),b"JSON")+body+struct.pack("<I4s",len(data),b"BIN\0")+data)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path);p.add_argument("wood_dir",type=Path);p.add_argument("habitat_dir",type=Path)
    p.add_argument("--omit",action="append",choices=("wood","grade","verge"),default=[])
    a=p.parse_args();raw=a.manifest.read_bytes();need(sha(raw)==PIN,"exact composition manifest required")
    sys.stdout.buffer.write(build(json.loads(raw),a.wood_dir,a.habitat_dir,set(a.omit)))
if __name__=="__main__":main()
