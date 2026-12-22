
"""Measure and expose exact f832 indexed renderer-input streams, without writing a duplicate asset."""
import argparse,array,collections,hashlib,json,runpy,struct,sys
from pathlib import Path
_s=Path(__file__).with_name("select_wisteria_profile_stage.py")
if hashlib.sha256(_s.read_bytes()).hexdigest()!="a4367e5adf8a39d815b637cf4690be30c84fcdf2460b1deae326e28ad3438773":
    raise RuntimeError("unexpected reviewed Wisteria selector source")
_ns=runpy.run_path(str(_s))
module,read_exact,require=(_ns[k] for k in ("module","read_exact","require"))

RESOLVER="79cc8ac4dfd0a3a922444ea98733d475bc809b2cd139e167a707ff719fc02587"
MANIFEST="9d7f49cc4fa06e4b54836ef59ee00c948368d741a7600283be6fde27be2aecb7"
LOGICAL="f93dccfd49524b32db0e90e7526805738f7f526c9afdf1315bdc44ad866323e8"
F420="523ad49c40d19ecb848be7f825a208d865e69e69d8284d1389e92d3361b4c1fb"
MAX_DRAW_RAW=96*1024**2
STRIDE=28

def ints(b):
    a=array.array("i");a.frombytes(b);require(a.itemsize==4,"host int32 required")
    if sys.byteorder!="little":a.byteswap()
    return a
def vari(n):
    require(0<=n<2**31,"invalid source ordinal delta")
    b=bytearray()
    while n>127:b.append(128|(n&127));n>>=7
    b.append(n);return b
def sha(b):return hashlib.sha256(b).hexdigest()

def role_batch_stream(release,f420_zip,write=None):
    """Stream per-role chunks to an optional consumer (role, stream_name, bytes).
    The consumer must use a transaction and not expose any partial result before
    final verification returns. This command itself only generates metrics on stdout.
    """
    read_exact(release/"components.json",MANIFEST,max_bytes=16*2**20)
    mod=module(release/"resolve_f832_components.py",RESOLVER)
    predecessor=mod["Predecessor"](f420_zip)
    try:
        stage,actors=mod["top_metadata"](release);pools=stage["pools"]
        raw_actor_order=sorted(actors,key=lambda x:x["prototype"])
        require([x["prototype"] for x in raw_actor_order]==list(range(1733)) and all(a["instance_carrier"] is None for a in actors)
            and len(pools)==1733 and stage["camera"]["raster"]==[768,1366] and len(stage["native_fibre_component_rows"])==8
            and stage["camera"]["inspection_camera"]=="20 · Wisteria | full specimen","wrong exact mature source context")
        require(all(a["matrix_world"][12:]==[0.,0.,0.,1.] for a in raw_actor_order),"actor palette affine representation")
        palette=b"".join(struct.pack("<16f",*a["matrix_world"]) for a in raw_actor_order)
        scopes={};pending={};done=set()
        for p in pools:
            n=p["index"]; require(n not in pending,"duplicate native prototype")
            pending[n]=[p,{}]
            for kind,v in p["arrays"].items():
                path=v["path"]; require(path not in scopes,"repeated typed native member");scopes[path]=(n,kind)
            for i,(name,v) in enumerate(p["uv"]):
                path=v["path"];require(path not in scopes,"repeated native UV member");scopes[path]=(n,"uv"+str(i))
        role_data={};total_tri=0;uncovered_pos=uncovered_corners=0;raw_size=len(palette); actor_visible=0
        if write is not None:write(None,"actor-matrix-palette.f32",palette)
        def emit(n,streams,p,out_role):
            nonlocal raw_size
            for name,b in streams.items():
                raw_size+=len(b);require(raw_size<=MAX_DRAW_RAW,"decoded renderer stream budget")
                out_role["hash"][name].update(b);out_role["bytes"][name]+=len(b)
                if write is not None and len(b):write(n,name,bytes(b))
        def bake(n,mesh,parts):
            nonlocal total_tri,uncovered_pos,uncovered_corners,actor_visible
            require(n==actor_visible,"canonical ordered native actor/mesh sequence moved")
            actor_visible+=1
            src=raw_actor_order[n];C=mesh["count"]
            pos,normal=parts["pos"],parts["normal"]
            corners,tri,face,slot=(ints(parts[k]) for k in ("corner","tri","owner_face","slots"))
            require(len(pos)==12*C["v"] and len(normal)==12*C["c"] and len(corners)==C["c"]
             and len(tri)==3*C["t"] and len(face)==C["t"] and len(slot)==C["f"] and min(corners)>=0 and max(corners)<C["v"]
             and min(tri)>=0 and max(tri)<C["c"] and min(face)>=0 and max(face)<C["f"],"source topology dimensions/addressing")
            uv=[parts["uv"+str(i)] for i in range(len(mesh["uv"]))]
            require(all(len(a)==8*C["c"] for a in uv) and len(uv)<=16,"source UV addresses")
            mats=src["effective_slots"]; require(min(slot)>=0 and max(slot)<len(mats),"source material slot indices")
            slots={}
            for j in set(slot):
                m=mats[j];name=m["original"];rgba=m["linear_preview_rgba"]
                require(name and len(rgba)==4,"captured source material role")
                if name not in role_data:
                    role_data[name]=dict(vertex=0,triangles=0,uv_vertices=0,previous_global_source_triangle=0,roles_color=rgba,
                     bytes=collections.Counter(),hash={k:hashlib.sha256() for k in ("vertices","indices","sparse_uv","native_triangle_deltas")})
                z=role_data[name];require(z["roles_color"]==rgba,"ambiguous archived viewport material role")
                if name not in slots:slots[name]=(z,{}, {k:bytearray() for k in z["hash"]})
            sid={j:mats[j]["original"] for j in set(slot)}
            usedp=set();usedc=set()
            for i in range(C["t"]):
                name=sid[slot[face[i]]];state,lut,s=slots[name];out_index=[]
                for j in range(3):
                    c=tri[3*i+j];v=corners[c]
                    usedp.add(v);usedc.add(c)
                    bits=normal[12*c:12*c+12];uvbits=b"".join(u[c*8:c*8+8] for u in uv); key=(v,bits,uvbits)
                    q=lut.get(key)
                    if q is None:
                        q=state["vertex"];state["vertex"]+=1;lut[key]=q
                        s["vertices"].extend(pos[12*v:12*v+12]+bits+struct.pack("<I",n))
                        if uvbits:
                            s["sparse_uv"].extend(struct.pack("<IB",q,len(uv))+uvbits);state["uv_vertices"]+=1
                    out_index.append(q)
                s["indices"].extend(struct.pack("<3I",*out_index));state["triangles"]+=1
                global_i=total_tri+i
                s["native_triangle_deltas"].extend(vari(global_i-state["previous_global_source_triangle"]))
                state["previous_global_source_triangle"]=global_i
            for name,(state,lut,substream) in slots.items():emit(name,substream,mesh,state)
            uncovered_pos+=C["v"]-len(usedp);uncovered_corners+=C["c"]-len(usedc);total_tri+=C["t"]
        def ingest(path,b):
            if path in {"actors.ndjson","stage.json"}:return
            n,k=scopes.pop(path);m,ready=pending[n]
            require(k not in ready,"duplicated native typed component")
            ready[k]=b
            if len(ready)==len(m["arrays"])+len(m["uv"]):
                bake(n,m,ready);done.add(n);pending.pop(n)
        auth=mod["resolve"](release,predecessor,ingest)
        require(auth["ordered_logical_sha256"]==LOGICAL and auth["f420_refs"]==6395 and not scopes and not pending and
              len(done)==actor_visible==1733 and total_tri==2605443,"whole lossless source stream was not resolved")
        rows=[]
        for name,d in sorted(role_data.items()):
            require(d["bytes"]["vertices"]==STRIDE*d["vertex"] and d["bytes"]["indices"]==12*d["triangles"],"renderer source stride/indices")
            rows.append(dict(name=name,viewport_rgba=d["roles_color"],vertices=d["vertex"],triangles=d["triangles"],
                sparse_uv_vertex_count=d["uv_vertices"],stream_bytes=dict(d["bytes"]),stream_sha256={k:h.hexdigest() for k,h in d["hash"].items()}))
        require(len(rows)==42 and sum(x["triangles"] for x in rows)==2605443 and sum(r["vertices"] for r in rows)>0,"role batch ledger closure")
        return dict(frame=832,resolved_source_logical_sha256=LOGICAL,source_predecessor_zip_sha256=F420,source_placements=1733,
                    native_fibre_pairs=8,original_camera=stage["camera"]["inspection_camera"],raster=stage["camera"]["raster"],
                    distinct_exact_role_batches=len(rows),triangles=total_tri,packed_vertex_records=sum(x["vertices"] for x in rows),
                    binary_renderer_stream_bytes=raw_size,vertex_stride_bytes=STRIDE,
                    source_vertices_unreferenced_by_triangles=uncovered_pos,source_corners_unreferenced_by_triangles=uncovered_corners,
                    role_palette_bytes=len(palette),role_palette_sha256=sha(palette),batches=rows,
                    binary_asset_emitted=write is not None,scope="Exact source derived indexed stream metrics, not a phone memory or draw benchmark. No trim, interpolation, change to camera, soil or physical fit.")
    finally:predecessor.close()

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("f832_release",type=Path);a.add_argument("published_f420_zip",type=Path)
    q=a.parse_args()
    print(json.dumps(role_batch_stream(q.f832_release,q.published_f420_zip),ensure_ascii=False,allow_nan=False,separators=(",",":"),sort_keys=True))
