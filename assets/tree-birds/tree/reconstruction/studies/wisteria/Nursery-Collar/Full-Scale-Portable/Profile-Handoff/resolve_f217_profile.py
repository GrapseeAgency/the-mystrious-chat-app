
"""Resolve the exact published f217 nursery GLB and one consumer-only orthographic view; never render or mutate it."""
import argparse, hashlib, itertools, json, math, struct
from pathlib import Path

JSON_HASH="ef54feb1a6c52b592a021e24da4f4c89fdbbc8439c87e4865422d359108ff984"
ASSET_HASH="cf10a4e69b549bb32a416d8487cb93fb0d4e5640a8926eaee40dfa889bffbd72"
BLOB="144eac2851a2716d288e27979f9f64c7b397a826"
FILE="Wisteria-f217-Full-Scale-Nursery-With-Optional-Grade.glb"
ROLE=("living_stem","first_split_cedar_stake","living_root","living_root","living_root",
      "loose_training_loop","loose_training_loop","loose_training_loop","optional_authored_grade")

def need(value, message):
    if not value:raise ValueError(message)

def digest(data):return hashlib.sha256(data).hexdigest()

def unpack_glb(raw):
    need(len(raw)==111340 and digest(raw)==ASSET_HASH,"pinned GLB bytes disagree")
    need(hashlib.sha1(b"blob 111340\0"+raw).hexdigest()==BLOB,"pinned Git blob disagrees")
    need(struct.unpack_from("<4sII",raw)==(b"glTF",2,len(raw)),"invalid GLB header")
    jl,jt=struct.unpack_from("<I4s",raw,12)
    end=20+jl
    need(jt==b"JSON" and jl%4==0 and end+8<len(raw),"invalid GLB JSON boundaries")
    bl,bt=struct.unpack_from("<I4s",raw,end)
    need(bt==b"BIN\0" and end+8+bl==len(raw) and bl%4==0,"invalid GLB BIN boundaries")
    j=json.loads(raw[20:end]); data=memoryview(raw)[end+8:]
    need(j["asset"]["version"]=="2.0" and j.get("extensionsUsed")==["KHR_materials_unlit"] and
         "extensionsRequired" not in j and all(x not in j for x in ("animations","cameras","images","textures","skins")),
         "unexpected portable runtime dependency")
    need(len(j["buffers"])==1 and "uri" not in j["buffers"][0] and j["buffers"][0]["byteLength"]<=len(data)
         and len(data)-j["buffers"][0]["byteLength"]<=3,"GLB is not self-contained")
    return j,data

def accessor(j,data,i,what):
    a=j["accessors"][i];v=j["bufferViews"][a["bufferView"]]
    typ,code,fmt,step=(("VEC3",5126,"<3f",12) if what=="POSITION" else ("SCALAR",5123,"<H",2))
    if what=="INDICES" and a["componentType"]==5125:code,fmt,step=5125,"<I",4
    need(a["type"]==typ and a["componentType"]==code and "sparse" not in a and not a.get("normalized",False)
         and v["buffer"]==0 and 0<a["count"]<=50000,"invalid supported accessor")
    size=v.get("byteStride",step);vo=v.get("byteOffset",0);ao=a.get("byteOffset",0);n=a["count"]
    need(size>=step and ao>=0 and vo>=0 and ao+(n-1)*size+step<=v["byteLength"] and
         vo+v["byteLength"]<=j["buffers"][0]["byteLength"],"accessor bounds")
    return [struct.unpack_from(fmt,data,vo+ao+k*size) for k in range(n)]

def ext(values):
    return dict(min=[min(r[i] for r in values) for i in range(3)],max=[max(r[i] for r in values) for i in range(3)])

def cameras(meta, rows, scene, width, height):
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    def unit(a):return [x/math.hypot(*a) for x in a]
    policy=meta["review_camera"]
    need(policy["kind"]=="new_orthographic_consumer_framing" and policy["authored_native_camera"] is False
         and not policy["world_placement_changed"],"do not present consumer framing as original")
    W,H=policy["reference_pixels"];fraction=policy["required_containment_fraction"]
    back=unit(policy["orbit_front_vector_xyz"]);right=unit(cross(policy["world_up_xyz"],back));up=cross(back,right)
    axes=[right,up,back];corners=[]
    for n in scene["nodes"]:
        b=rows[n]["bounds_m"]
        corners.extend(itertools.product(*[(lo,hi) for lo,hi in zip(b["min"],b["max"])]))
    need(ext(corners)==scene["bounds_m"],"geometry and optional-grade bounds differ")
    p=[[dot(axis,x) for x in corners] for axis in axes]
    spans=[max(x)-min(x) for x in p];mids=[(min(x)+max(x))*.5 for x in p]
    target=[sum(a[i]*m for a,m in zip(axes,mids)) for i in range(3)]
    eye=[x+4*z for x,z in zip(target,back)]
    ref=max(spans[1]/fraction,spans[0]/(fraction*(W/H)))
    witness=scene["review_camera_m"]
    expect=[witness["height_390x640"],*witness["target"],*witness["eye"],*witness["horizontal_vertical_depth_spans_m"],
            *(v for n in ("right","up","back") for v in witness["axes_camera_to_world"][n])]
    actual=[ref,*target,*eye,*spans,*right,*up,*back]
    need(all(math.isfinite(v) and abs(v-w)<1e-12 for v,w in zip(actual,expect)),"consumer framing witness differs")
    aspect=width/height
    lo,hi=policy["viewport_aspect_range"]
    near,far=policy["clip_m"]
    need(lo<=aspect<=hi and len(corners) in (64,72),"unsupported aspect or frame inventory")
    vspan=max(spans[1]/fraction,spans[0]/(fraction*aspect))
    hspan=vspan*aspect
    for point in corners:
        delta=[a-b for a,b in zip(point,target)]
        dep=4-dot(delta,back)
        need(near<dep<far and abs(dot(delta,right))*2/hspan<=fraction+1e-12 and
             abs(dot(delta,up))*2/vspan<=fraction+1e-12,"consumer camera clips a source extent")
    return dict(projection="orthographic",eye_m=eye,target_m=target,camera_up=up,scene_axis_up=policy["world_up_xyz"],
                left=-hspan/2,right=hspan/2,bottom=-vspan/2,top=vspan/2,near_m=near,far_m=far,
                provenance="new bounded consumer framing; no native optics or render claim")

def resolve(meta_path,asset_path,grade,width,height):
    need(width>0 and height>0 and max(width,height)<=8192,"viewport dimensions")
    need(meta_path.stat().st_size<=32768,"metadata file exceeds bound")
    raw=meta_path.read_bytes()
    need(digest(raw)==JSON_HASH,"metadata identity disagrees")
    meta=json.loads(raw);a=meta["asset"]
    need(meta["schema"]=="anuxeve.wisteria.profile.nursery-handoff.v1" and
         (a["uri"],a["sha256"],a["git_blob_sha1"],a["default_scene"],a["metres_per_unit"])==
         ("../"+FILE,ASSET_HASH,BLOB,0,1) and a["source_placement_to_gltf_xyz"]==["x","z","-y"],
         "portable asset metadata differs")
    asset=asset_path if asset_path is not None else meta_path.parent.parent/FILE
    need(asset.stat().st_size==a["byte_length"]==111340,"pinned asset length disagrees")
    j,bin_data=unpack_glb(asset.read_bytes())
    scenes=meta["scenes"];rows=meta["nodes"]
    need(j["scene"]==0 and len(j["scenes"])==len(scenes)==2 and
         j["scenes"][0]["nodes"]==scenes[0]["nodes"]==list(range(8)) and
         j["scenes"][1]["nodes"]==scenes[1]["nodes"]==list(range(9)) and
         len(rows)==len(j["nodes"])==len(j["meshes"])==9,"exact default/optional scene separation lost")
    for i, (row,node,mesh) in enumerate(zip(rows,j["nodes"],j["meshes"])):
        need(node["name"]==mesh["name"]==row["owner"] and node["mesh"]==row["mesh"]==row["node"]==i and
             set(node)<={"name","mesh","extras"} and row["role"]==ROLE[i] and row["native_actor"] is (i<8),
             "actor placement or role differs")
        need(len(mesh["primitives"])==1,"mesh partitions changed")
        prim=mesh["primitives"][0]
        need(prim["mode"]==4 and list(prim["attributes"])==["POSITION"],"portable triangle or attribute layout changed")
        material=j["materials"][prim["material"]]
        need(material["name"]==row["display_material"] and material["extensions"]=={"KHR_materials_unlit":{}},
             "neutral original role display changed")
        v=accessor(j,bin_data,prim["attributes"]["POSITION"],"POSITION")
        ix=accessor(j,bin_data,prim["indices"],"INDICES")
        need(len(v)==row["positions"] and all(math.isfinite(f) for p in v for f in p) and ext(v)==row["bounds_m"] and
             len(ix)==3*row["triangles"] and all(x[0]<len(v) for x in ix),"serialized geometry/bounds differ")
        if i<8:
            e=node["extras"]
            need(e["source_frame"]==217 and e["source_mesh_digest"]==row["original_mesh_sha256"] and
                 e["original_material_role"]==row["original_material"],"source capture identity drift")
        else:
            need("extras" not in node and row["original_material"] is None and row["original_mesh_sha256"] is None and
                 row["positions"]==50 and row["triangles"]==96,"new grade is not a captured actor")
    need(sum(r["positions"] for r in rows[:8])==4280 and sum(r["triangles"] for r in rows[:8])==8432,
         "original captured inventory changed")
    chosen=scenes[int(grade)]
    framing=cameras(meta,rows,chosen,width,height)
    return dict(asset_sha256=ASSET_HASH,asset_filename=FILE,viewport_px=[width,height],scene_index=chosen["id"],scene_key=chosen["key"],
                authored_grade_enabled=grade,original_actor_count=8,node_indices=chosen["nodes"],aabb_m=chosen["bounds_m"],camera=framing)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest",type=Path,default=Path(__file__).with_name("wisteria-f217-profile.json"))
    parser.add_argument("--asset",type=Path,help="Explicit local copy of the pinned original published GLB")
    parser.add_argument("--authored-grade",action="store_true",help="Opt in to the separate new grade scene; default contains no grade")
    parser.add_argument("--viewport",nargs=2,type=int,default=[390,640],metavar=("WIDTH","HEIGHT"))
    args=parser.parse_args()
    print(json.dumps(resolve(args.manifest,args.asset,args.authored_grade,*args.viewport),ensure_ascii=False,separators=(",",":"),allow_nan=False))

