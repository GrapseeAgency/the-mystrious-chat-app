"""Portable geometry of the exact published f726 Hanging Spray; no Blender, camera, or scene mixing."""
import argparse,collections,gzip,hashlib,importlib.util,json,math,re,struct,sys
from pathlib import Path

CAP="7af1ba1e0fc0c3223eb2bfe4045e5d0859314b395b158e946331249e7eff91fb"
FIT="067f1e188f202380f919f38bd688f19126f12d95063dfb0cd3990e0542ab3c93"
POLY="1a221a8153edea31848a0340caa7b88bd600c0ea1361b57fba72b0f1d3b01e0f"
TRI="706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
OUT="Wisteria-f726-One-Hanging-Spray-Portable.glb"
ROLE_COUNTS={"native upstream branch":1,"native same-shoot woody host":1,"native pendant axis":1,
             "native original floret":20,"native compound leaf on verified same shoot":2}
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(o):return json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def load(p,h,kind):
    b=p.read_bytes();need(sha(b)==h and not p.is_symlink(),"incorrect pinned "+kind)
    if kind in ("capture","fit"):return json.loads(b)
    s=importlib.util.spec_from_file_location(p.stem,p);a=importlib.util.module_from_spec(s);s.loader.exec_module(a);return a
def geo(v,f):
    h=hashlib.sha256()
    for p in v:h.update(struct.pack("<3f",*p))
    for face in f:h.update(struct.pack(f"<{1+len(face)}I",len(face),*face))
    return h.hexdigest()
def build(cap,fit,P,T):
    rows=cap["actors"]
    need(cap["frame"]==fit["frame"]==726 and cap["same_node_leaf_active"] and fit["detached_original_f726_sha256"]==CAP
         and len(rows)==25 and len({r["name"] for r in rows})==25 and collections.Counter(r["role"] for r in rows)==ROLE_COUNTS
         and cap["actor"].startswith(cap["original_native_host"]+"__n6__")
         and fit["native_same_node_leaf"]==cap["preferred_same_node_leaf"] and set(cap["native_visible_same_shoot_leaf_ids"])==
         {r["name"] for r in rows if r["role"]=="native compound leaf on verified same shoot"}
         and cap["axis_to_host_contact"]["actual_triangle_overlaps"]==fit["axis_host_bvh_overlaps"]==44
         and sum(r["axis_attachment_geometry"]["actual_triangle_overlaps"] for r in rows if r["role"]=="native original floret")==207,
         "wrong f726 organ/host/fit identity")
    buf=bytearray();views=[];access=[];nodes=[];meshes=[];mat=[];role={};expected={};parts={}
    def put(items,fmt,cnt,typ,id,target,bounds=None):
        buf.extend(b"\0"*((-len(buf))%4));p=struct.pack(f"<{len(items)}{fmt}",*items)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(p),target=target))
        a=dict(bufferView=len(views)-1,componentType=id,count=cnt,type=typ)
        if bounds:a.update(min=bounds[0],max=bounds[1])
        access.append(a);buf.extend(p);return len(access)-1
    def mk(dst,rgba):
        need(len(rgba)==4 and all(0.<=x<=1. for x in rgba) and rgba[3]==1.,"invalid source display role")
        if dst in role:
            i=role[dst];need(mat[i]["pbrMetallicRoughness"]["baseColorFactor"]==rgba,"conflicting saved palette")
            return i
        i=len(mat);role[dst]=i
        mat.append(dict(name=dst+" | source viewport color, neutral preview",doubleSided=True,
                        pbrMetallicRoughness=dict(baseColorFactor=rgba,metallicFactor=0.,roughnessFactor=.84)))
        return i
    # Per actor, a single shared position and regenerated smooth-normal bank is referenced
    # by its actual nonempty material-slot partitions. Never duplicate vertices at seams.
    for row in rows:
        name=row["name"];raw=row["xyz"];faces=row["faces"];mats=row["materials"];fi=row["face_slot"]
        need(len(fi)==len(faces)==len(row["smooth"]) and all(row["smooth"]) and len(raw)<65536
             and all(len(q)==3 and all(math.isfinite(x) and abs(x)<12. for x in q) for q in raw)
             and all(isinstance(i,int) and 0<=i<len(mats) for i in fi)
             and all(3<=len(f)<=24 and len(set(f))==len(f) and all(0<=i<len(raw) for i in f) for f in faces)
             and geo(raw,faces)==row["geometry_sha256"],"changed exact f726 coordinates or source roles")
        v=tuple(tuple(P.f32(c) for c in (x,z,-y)) for x,y,z in raw)
        slots=collections.defaultdict(list); ns=[[0.,0.,0.] for _ in v]; runs=[]
        for i,(f,k) in enumerate(zip(faces,fi)):
            try:
                t,scaled=P.split_poly(f,v,T);newell=False
                try:P.certify_face(f,t,v,T)
                except ValueError:
                    t=P.newell_split(f,v,T);newell=True
                    P.certify_face(f,t,v,T,newell=True)
            except ValueError as e:raise ValueError(f"{name} original polygon {i}: {e}") from e
            slots[k].extend(t);runs.append((f,k,t,scaled,newell))
            for a,b,c in t:
                n=T.cross(T.vec(v[a],v[b]),T.vec(v[a],v[c]))
                for k0 in (a,b,c):
                    for axis in range(3):ns[k0][axis]+=n[axis]
        need(all(math.hypot(*x)>0. for x in ns),"zero preview normal from degenerate or unreferenced source vertex")
        normals=tuple(tuple(P.f32(x/math.hypot(*p)) for x in p) for p in ns)
        box=[list(q(map(lambda p:p[k],v)) for k in range(3)) for q in (min,max)]
        va=put([x for p in v for x in p],"f",len(v),"VEC3",5126,34962,box)
        na=put([x for p in normals for x in p],"f",len(v),"VEC3",5126,34962)
        prim=[]
        for k,ts in sorted(slots.items()):
            slot=mats[k];ia=put([i for p in ts for i in p],"H",3*len(ts),"SCALAR",5123,34963)
            prim.append(dict(attributes=dict(POSITION=va,NORMAL=na),indices=ia,material=mk(slot["name"],slot["original_linear_viewport_rgba"]),
                             mode=4,extras=dict(original_face_slot=k)))
        meshes.append(dict(name=name,primitives=prim))
        nodes.append(dict(name=name,mesh=len(meshes)-1,extras=dict(source_sha256=row["geometry_sha256"],
                          source_role=row["role"],original_polygon_count=len(faces),source_original_slot_names=[m["name"] for m in mats])))
        parts[name]=(v,normals,slots,runs,row)
    fits={"source_receipt_sha256":FIT,"source_capture_sha256":CAP,
          "no_camera_in_portable_asset":True,"prior_macro_fit_only":fit["screen_geometry_fit"]}
    buf.extend(b"\0"*((-len(buf))%4));j=dict(asset=dict(version="2.0",generator="Wisteria f726 captured source portable"),
         scene=0,scenes=[dict(name="One Hanging Spray | exact f726 captures",nodes=list(range(25)),extras=fits)],
         nodes=nodes,meshes=meshes,materials=mat,buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=access)
    js=data(j);js+=b" "*((-len(js))%4)
    out=struct.pack("<4sII",b"glTF",2,len(js)+len(buf)+28)+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
    read=json.loads(out[20:20+len(js)]);bin=out[28+len(js):]
    need(read==json.loads(data(j)) and read["scenes"][0]["nodes"]==list(range(25)) and len(read["scenes"])==1
         and len({n["mesh"] for n in read["nodes"]})==25 and read["buffers"]==[{"byteLength":len(bin)}]
         and not ({"animations","cameras","images","skins","textures"}&set(read))
         and not re.search(rb"/workspace/|/home/|/tmp/|file://|github_pat_|ghp_[A-Za-z0-9]{15}",out)
         and len(out)<550000,"wrong serialized asset closure")
    def stream(i,fmt):
        q=read["bufferViews"][read["accessors"][i]["bufferView"]]
        return struct.unpack_from(f"<{q['byteLength']//struct.calcsize('<'+fmt)}{fmt}",bin,q["byteOffset"])
    stats={};nv=np=nt=unit_count=newell_count=0
    for i,node in enumerate(read["nodes"]):
        name=node["name"];v,n,slots,runs,row=parts[name];pm=read["meshes"][node["mesh"]]["primitives"]
        for p in pm:
            k=p["extras"]["original_face_slot"]
            v0=tuple(zip(*[stream(p["attributes"]["POSITION"],"f")[axis::3] for axis in range(3)]))
            ns=stream(p["attributes"]["NORMAL"],"f"); ix=stream(p["indices"],"H")
            need(v0==v and ns==tuple(x for u in n for x in u)
                 and all(abs(math.hypot(*ns[i:i+3])-1.)<2e-7 for i in range(0,len(ns),3))
                 and ix==tuple(a for q in slots[k] for a in q) and
                 read["materials"][p["material"]]["name"].startswith(row["materials"][k]["name"]+" | "),
                 "source mesh, accessors or exact role indices changed")
        minimum=min(P.certify_face(f,t,v0,T,newell=s) for f,k,t,r,s in runs)
        ct=sum(len(p) for p in slots.values()); u=sum(x[-2] for x in runs); ne=sum(x[-1] for x in runs)
        stats[name]=dict(source_sha256=row["geometry_sha256"],vertices=len(v),source_polygons=len(runs),portable_triangles=ct,
                         original_slot_triangles={k:len(v) for k,v in sorted(slots.items())},
                         lowest_positive_f32_triangle_double_area_m2=minimum,face_unit_cases=u,source_normal_plane_cases=ne)
        nv+=len(v);np+=len(runs);nt+=ct;unit_count+=u;newell_count+=ne
    need((nv,np,nt)==(10775,8717,17382),"lost original spring polygon(s)")
    return out,dict(asset=OUT,sha256=sha(out),bytes=len(out),deterministic_gzip9_bytes=len(gzip.compress(out,mtime=0,compresslevel=9)),
       original_pose=726,published_fit=fits,nodes=25,vertices=nv,source_polygons=np,triangles=nt,draw_primitives=sum(len(m["primitives"]) for m in meshes),
       used_palette_roles=len(mat),bounding_axes="Y-up, metres; exact captured world placement under one proper coordinate-axis rotation",
       unit_polygon_cases=unit_count,source_normal_plane_polygon_cases=newell_count,actors=stats,
       display="captured linear viewport base colors, smooth normals recalculated; roughness is a neutral preview setting",
       limits="static detached portable single exact date; no lighting, camera, native shader/split normal or viewer/app proof; no mature support, new physical seat, or added geometry")
if __name__=="__main__":
    sys.dont_write_bytecode=True
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("f726_capture","existing_fit_receipt","verified_polygon_helper","prior_triangulator","new_output"):p.add_argument(k,type=Path)
    a=p.parse_args()
    need(not a.new_output.exists() and a.new_output.parent.is_dir(),"fresh output directory only")
    g,r=build(load(a.f726_capture,CAP,"capture"),load(a.existing_fit_receipt,FIT,"fit"),
              load(a.verified_polygon_helper,POLY,"polygon"),load(a.prior_triangulator,TRI,"triangulator"))
    a.new_output.mkdir(mode=0o700)
    for n,b in ((OUT,g),("f726-spring-portable.receipt.json",data(r)+b"\n")):
        with (a.new_output/n).open("xb") as f:f.write(b)
