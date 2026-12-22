
"""Offline f420 archive-to-Profile indexed draw pack. Standard Python only; no Blender/app/network."""
import argparse,array,collections,hashlib,io,itertools,json,math,os,re,struct,sys,zipfile
from pathlib import Path

ORIG_SHA="523ad49c40d19ecb848be7f825a208d865e69e69d8284d1389e92d3361b4c1fb"
ORIG_SIZE=11933091
SOURCE_SHA="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
LIMIT_RAW=96*1024*1024
MAX_OUT=16*1024*1024
PREVIEW_MODES=("positions_local_f32","normals_corner_f32","uint32_indices","actor_palette_local_to_world_f32")

def require(v,m):
    if not v:raise ValueError(m)

def sha(b):return hashlib.sha256(b).hexdigest()
def js(o):return (json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(",",":"),sort_keys=True)+"\n").encode()
def floats(b):return struct.unpack("<"+"f"*(len(b)//4),b)
def ia(b):
    r=array.array("i");r.frombytes(b)
    require(r.itemsize==4,"unexpected integer width")
    if sys.byteorder!="little":r.byteswap()
    return r
def enc32(x):return struct.pack("<I",x)
def var(n):
    require(0<=n<2**31,"triangle delta range")
    out=bytearray()
    while n>=128:out.append((n&127)|128);n>>=7
    out.append(n);return out
def unvar(b):
    seq=[];value=shift=0
    for x in b:
        value|=(x&127)<<shift
        if x&128:
            shift+=7;require(shift<=28,"malformed triangle delta")
        else:seq.append(value);value=shift=0
    require(shift==0,"truncated triangle delta")
    return seq
def invert4(flat):
    a=[[float(flat[i*4+j]) for j in range(4)]+[float(i==j) for j in range(4)] for i in range(4)]
    for i in range(4):
        k=max(range(i,4),key=lambda j:abs(a[j][i]));a[i],a[k]=a[k],a[i]
        div=a[i][i];require(abs(div)>1e-10,"singular archived camera")
        a[i]=[x/div for x in a[i]]
        for j in range(4):
            if i!=j:
                f=a[j][i];a[j]=[v-f*w for v,w in zip(a[j],a[i])]
    return [v for r in a for v in r[4:]]
def mm(a,b):return [sum(a[4*i+k]*b[4*k+j] for k in range(4)) for i in range(4) for j in range(4)]
def mv(a,b):return [sum(a[4*i+j]*b[j] for j in range(4)) for i in range(4)]
def parse_source(path):
    require(path.stat().st_size==ORIG_SIZE,"wrong authorized f420 source size")
    raw=path.read_bytes();require(sha(raw)==ORIG_SHA,"wrong exact f420 source")
    z=zipfile.ZipFile(io.BytesIO(raw))
    require(len(z.infolist())==2872 and sum(q.file_size for q in z.infolist())==30603119 and z.testzip() is None,"wrong ZIP closure")
    def get(q):
        b=z.read(q["path"])
        require(len(b)==q["bytes"] and sha(b)==q["sha256"],"source array readback "+q["path"])
        return b
    d=json.loads(z.read("stage.json")); act=get(d["rows"]); actors=[json.loads(l) for l in act.splitlines()]
    require(d["frame"]==420 and d["source_sha256"]==SOURCE_SHA and d["mode"]=="VIEWPORT" and len(actors)==len(d["pools"])==477
         and d["camera"]["raster"]==[390,640] and d["camera"]["inspection_camera"]=="Fujidana · matched front"
         and d["camera"]["owning_scene_camera"]=="20 · Wisteria | full specimen" and d["studio_firsthits"]==6851
         and d["archived_air_gap_witness"]["section_gap_m"]==.031909234943011455,"source authority")
    ps=d["native_fibre_component_rows"];os=d["actual_fibre_rows"]
    require(len(ps)==8 and set(ps)==set(os) and all(x["shared_placement_verified"] and x["owner"]==x["carrier"]==k
       and x["persistent_id"]==[0]+[2147483647]*7 and x["prototype"]==os[k]["prototype"] and
       x["geometry_sha256"]==os[k]["geometry_sha256"] and x["world_matrix_f32_sha256"]==os[k]["world_matrix_f32_sha256"] for k,x in ps.items()),
       "source paired representations do not share one placement")
    return z,get,d,act,actors
def mat_key(actor,p):
    r=actor["effective_slots"][p]
    need=r["original"];rgba=tuple(r["linear_preview_rgba"] or ())
    require(isinstance(need,str) and len(rgba)==4 and all(math.isfinite(q) for q in rgba),"material preview role")
    return need,rgba
def blocks(pkg,archive):
    allowed=set()
    def get(r):
        n=r["path"];require(n not in allowed,"duplicated output block")
        allowed.add(n);b=pkg.read(n)
        require(len(b)==r["bytes"] and sha(b)==r["sha256"],"packed block digest: "+n)
        return b
    d=json.loads(pkg.read("profile.json"));allowed.add("profile.json")
    require(d["source_zip_sha256"]==ORIG_SHA and d["source_master_sha256"]==SOURCE_SHA and
            d["raster_px"]==[390,640] and d["frame"]==420 and d["default_grade"] is None,"viewer metadata")
    o,getsrc,n,act,actors=archive
    require(get(d["actors_ndjson"])==act,"actor original metadata altered")
    require(d["authored_camera"]==n["camera"] and d["fibre_components"]==n["native_fibre_component_rows"] and
            d["canonical_fibre"]==n["actual_fibre_rows"],"original camera/fibre metadata altered")
    palette=get(d["actor_matrix_palette"])
    predicted=b"".join(struct.pack("<16f",*a["matrix_world"]) for a in actors)
    require(palette==predicted,"original 477 exact placement matrices changed")
    # Exact original source rows allow independent repeated-role ordered payload verification.
    src=[];last=0
    for k,p in enumerate(n["pools"]):
        require(actors[k]["prototype"]==p["index"]==k,"owner/prototype correspondence")
        v=p["arrays"]; uv=[(name,getsrc(q)) for name,q in p["uv"]]
        src.append((last,p,getsrc(v["pos"]),getsrc(v["normal"]),ia(getsrc(v["corner"])),
                    ia(getsrc(v["tri"])),ia(getsrc(v["owner_face"])),ia(getsrc(v["slots"])),uv))
        last+=p["count"]["t"]
    require(last==521724,"source triangle inventory")
    import bisect
    starts=[x[0] for x in src];seen=bytearray(last)
    batch_sizes=[];uvrecords=0;used_vertices=0
    for row in d["batches"]:
        v=get(row["vertices"]);tri=get(row["indices"]);delta=get(row["source_triangle_deltas"]);u=get(row["uv_vertices"])
        N=row["vertex_count"];T=row["triangle_count"]; ids=ia(tri)
        require(len(v)==28*N and len(ids)==3*T and 0<=min(ids)<=max(ids)<N,"geometry indices or stride")
        uv={};ui=0; uview=memoryview(u)
        while ui<len(uview):
            vi,uc=struct.unpack_from("<IB",uview,ui);ui+=5
            require(vi not in uv and vi<N and 1<=uc<=16 and ui+8*uc<=len(uview),"sparse UV vertex index")
            uv[vi]=bytes(uview[ui:ui+8*uc]);ui+=8*uc
        values=unvar(delta)
        require(len(values)==T and all(x>0 for x in values[1:]),"Source triangle delta order")
        tnum=0; us=set(); covered=set()
        for i,di in enumerate(values):
            tnum+=di
            require(tnum<last and not seen[tnum],"source triangle duplicated or missing")
            seen[tnum]=1
            k=bisect.bisect_right(starts,tnum)-1
            start,p,xyz,nrm,co,ct,fc,sl,uvlayer=src[k]
            t=tnum-start
            material,col=mat_key(actors[k],sl[fc[t]])
            require(material==row["original_material"] and list(col)==row["linear_preview_rgba"],"triangle material changed")
            for i0 in range(3):
                c=ct[3*t+i0];si=co[c];ix=ids[3*i+i0];base=ix*28
                require(v[base:base+12]==xyz[si*12:si*12+12] and v[base+12:base+24]==nrm[c*12:c*12+12] and
                        v[base+24:base+28]==enc32(k),"local position/normal/actor bytes differ")
                u0=b"".join(data[c*8:c*8+8] for _name,data in uvlayer)
                require(uv.get(ix,b"")==u0,"original UV tuple differs")
                if u0:us.add(ix)
                covered.add(ix)
        require(us==set(uv) and len(covered)==N,"unreferenced binary palette vertices")
        uvrecords+=len(uv);used_vertices+=N;batch_sizes.append(T)
    # Unused source points/corners, if present, stay in canonical exact source archive.
    require(len(d["batches"])==30 and all(seen) and set(pkg.namelist())==allowed,"capture coverage or packed entry set")
    return dict(batch_count=len(batch_sizes),compiled_triangle_count=sum(batch_sizes),render_vertices_after_exact_seam_split=used_vertices,
                sparse_uv_vertex_records=uvrecords,geometry_bits_preserved=True,camera_exact_archived_optics=True,native_fibre_shared_placements=8,
                original_editable_source_is_separate=True)

def build(source,out):
    require(out.is_dir() and not list(out.iterdir()),"output directory must exist and be empty")
    archive=parse_source(source);z,get,d,act,actors=archive
    batches={};preview={}; total_triangle=0; unused_pos=0;unused_corner=0; bounds=[float("inf"),float("inf"),-float("inf"),-float("inf")]
    Pw=mm(d["camera"]["projection"],invert4(d["camera"]["world"]))
    local_to_clip=[]
    palette=bytearray()
    for k,(p,a) in enumerate(zip(d["pools"],actors)):
        require(p["index"]==a["prototype"]==k and a["instance_carrier"] is None and a["persistent_id"] is None,"unique direct placement required")
        M=a["matrix_world"];require(len(M)==16 and M[12:]==[0.,0.,0.,1.] and all(math.isfinite(x) for x in M),"bad exact affine matrix")
        ltc=mm(Pw,M);local_to_clip.append(ltc);palette.extend(struct.pack("<16f",*M))
        ar=p["arrays"];x=get(ar["pos"]);nm=get(ar["normal"]);co=ia(get(ar["corner"]));ct=ia(get(ar["tri"]));fc=ia(get(ar["owner_face"]));sl=ia(get(ar["slots"]))
        uv=[(name,get(q)) for name,q in p["uv"]]
        require(len(uv)<=16 and all(len(b)==8*p["count"]["c"] for _,b in uv),"invalid source UVs")
        for q in struct.iter_unpack("<3f",x):
            c=mv(ltc,(*q,1.))
            require(c[3]>0. and -c[3]<c[2]<c[3],"source vertex out of exact camera depth")
            px=390*(.5+.5*c[0]/c[3]);py=640*(.5+.5*c[1]/c[3])
            bounds=[min(bounds[0],px),min(bounds[1],py),max(bounds[2],px),max(bounds[3],py)]
        # One owner is staged at a time. Distinct actor transforms never share a vertex;
        # material/surface seams split only where a role or original float bit pattern differs.
        lookup=collections.defaultdict(dict);used_pos=set();used_corner=set()
        for i in range(p["count"]["t"]):
            role,rgba=mat_key(a,sl[fc[i]])
            require(preview.setdefault(role,rgba)==rgba,"inconsistent original viewport RGBA")
            E=batches.get(role)
            if E is None:
                E=dict(v=bytearray(),i=bytearray(),t=bytearray(),u=bytearray(),last=0,n=0);batches[role]=E
            lut=lookup[role];R=[]
            for j in range(3):
                c=ct[3*i+j];vi=co[c]
                used_pos.add(vi);used_corner.add(c)
                op=x[12*vi:12*vi+12];nn=nm[12*c:12*c+12];uu=b"".join(b[c*8:c*8+8] for n,b in uv)
                sig=(vi,nn,uu)
                ix=lut.get(sig)
                if ix is None:
                    ix=len(E["v"])//28;lut[sig]=ix;E["v"].extend(op+nn+enc32(k))
                    if uu:E["u"].extend(struct.pack("<IB",ix,len(uv))+uu)
                R.append(ix)
            E["i"].extend(struct.pack("<3I",*R));tid=total_triangle+i
            E["t"].extend(var(tid-E["last"]));E["last"]=tid;E["n"]+=1
        total_triangle+=p["count"]["t"];unused_pos+=p["count"]["v"]-len(used_pos);unused_corner+=p["count"]["c"]-len(used_corner)
    margins=[bounds[0],bounds[1],390-bounds[2],640-bounds[3]]
    require(total_triangle==521724 and len(batches)==30 and len(palette)==477*64 and unused_pos==unused_corner==0 and min(margins)>=12 and
         max(abs(a-b) for a,b in zip(margins,d["margin_px"]))<.002,
         "lossless Profile composition around original camera diverged")
    packed=out/"Wisteria-f420-Profile-Draw-Pack.zip.partial"
    final=out/"Wisteria-f420-Profile-Draw-Pack.zip"
    try:
        with zipfile.ZipFile(packed,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
            decoded=0
            def put(n,b):
                nonlocal decoded
                decoded+=len(b);require(decoded<=LIMIT_RAW,"decoded output cap")
                q=zipfile.ZipInfo(n);q.compress_type=zipfile.ZIP_DEFLATED;q.external_attr=0o100644<<16
                zz.writestr(q,b,compresslevel=6)
                require(zz.fp.tell()<=MAX_OUT,"packed output cap")
                return dict(path=n,bytes=len(b),sha256=sha(b))
            actorfile=put("actors.ndjson",act)
            palettefile=put("actor-matrix-palette.f32",palette)
            table=[]
            for i,(n,piece) in enumerate(sorted(batches.items())):
                base=f"batch/{i:02d}/";table.append(dict(index=i,original_material=n,linear_preview_rgba=preview[n],
                    vertex_count=len(piece["v"])//28,triangle_count=piece["n"],
                    vertices=put(base+"vertices.pos-norm-actor.bin",piece["v"]),indices=put(base+"indices.u32",piece["i"]),
                    source_triangle_deltas=put(base+"triangle-source-delta.uvarint",piece["t"]),
                    uv_vertices=put(base+"sparse-source-uv.bin",piece["u"])))
            meta=dict(schema="anuxeve.profile.wisteria-f420-draw-pack.v1",frame=420,source_zip_sha256=ORIG_SHA,source_master_sha256=SOURCE_SHA,
                      raster_px=[390,640],authored_camera=d["camera"],source_world_to_clip_f32=list(floats(struct.pack("<16f",*Pw))),
                      camera_resolution_policy="letterbox/pillarbox outside 390:640; never crop or change original camera",
                      source_margin_px_left_bottom_right_top=d["margin_px"],rebuilt_projection_margin_px_left_bottom_right_top=margins,
                      axes="source Blender Z-up metres; original local vertex and corner floats; binary little-endian",
                      preview_scope="exact source viewport role RGBA only; no shader/render parity or style; no soil or grade",
                      studio_scope="studio sweep measured by original source rays only; sweep geometry not in payload",
                      default_grade=None,archive_support_gap_m=d["archived_air_gap_witness"]["section_gap_m"],
                      authoring_scope="original 477 placements and exact paired provenance; use the published logical source archive for editable untriangulated ownership",
                      original_first_hits=d["wood_and_cedar_firsthits"],first_hits_source_leaf=d["leaf_firsthits_per_shoulder"],studio_firsthits=d["studio_firsthits"],
                      retained_zero_area_archived_triangles=85,unreferenced_source_position_count=unused_pos,unreferenced_source_corner_count=unused_corner,
                      vertex_format=dict(stride_bytes=28,position_offset=0,corner_normal_offset=12,actor_index_offset=24,actor_index_type="uint32"),
                      uv_format="for each packed vertex that has source UVs: uint32 vertex index, uint8 layer count, then that many exact float32 XY pairs in the owner's source layer order",
                      source_triangle_map="unsigned LEB128 positive deltas of archive-global triangle ordinal; first can be zero. Batches preserve upload order of source rows",
                      actor_matrix_palette=palettefile,actors_ndjson=actorfile,uv_layer_names_by_actor={str(i):[n for n,_ in p["uv"]] for i,p in enumerate(d["pools"]) if p["uv"]},
                      canonical_fibre=d["actual_fibre_rows"],fibre_components=d["native_fibre_component_rows"],batches=table)
            put("profile.json",js(meta))
        require(packed.stat().st_size<=MAX_OUT,"finished pack exceeds cap")
        with zipfile.ZipFile(packed) as pp:
            require(pp.testzip() is None,"bad compact pack CRC")
            receipt=blocks(pp,archive)
        with packed.open("rb") as f:out_sha=hashlib.file_digest(f,"sha256").hexdigest()
        receipt.update(source_zip_sha256=ORIG_SHA,pack_sha256=out_sha,
                       pack_bytes=packed.stat().st_size,source_placement_count=len(actors),decoded_bytes=decoded,
                       unreferenced_source_positions=unused_pos,unreferenced_source_corners=unused_corner,
                       original_viewport_margins_px=d["margin_px"],computed_frustum_margins_px=margins,
                       role_batches_represent_source_partitions_not_measured_draw_calls=True,
                       no_new_native_capture_or_viewer_run=True)
        os.link(packed,final)
        with (out/"f420-profile-draw-pack.receipt.json").open("xb") as f:f.write(js(receipt))
        print(js(receipt).decode(),end="")
    finally:
        packed.unlink(missing_ok=True)
        z.close()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source_zip",type=Path);p.add_argument("output_directory",type=Path)
    x=p.parse_args();build(x.source_zip,x.output_directory)
