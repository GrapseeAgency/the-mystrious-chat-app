"""Extract exact pre-modifier Orchard Year-25 wood as a standalone gzipped binary PLY."""
import argparse,gzip,hashlib,json,math,re,struct
from pathlib import Path
from verify_orchard_station_ledger import Source,SOURCE_SHA,SCENE

WOOD=re.compile(r"(?:trunk(?:-[A-Za-z0-9]+)*|Root flare [0-9]{2})\Z")
ORIGIN="Magnolia • specimen origin"
WORLD_SHA="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
IDENT=[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.]
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]

def archive(path):
    s=Source(path)
    kinds={"Key","KeyBlock"}
    for _,p,t,n,b in s.blocks(lambda k,x,p,t,n:s.types.get(t) in kinds):
        s.raw[p]=(s.types[t],b)
    sc=s.by_name("Scene",SCENE);seen=set();objects=set()
    def walk(p):
        if p in seen:return
        seen.add(p);b=s.resolve(p,"Collection")
        objects.update(s.pointer(x,"CollectionObject","ob") for x in s.entries(b,"Collection","gobject","CollectionObject"))
        for c in s.entries(b,"Collection","children","CollectionChild"):
            walk(s.pointer(c,"CollectionChild","collection"))
    walk(s.pointer(sc,"Scene","master_collection"))
    selected={n:p for (t,n),p in s.named.items() if t=="Object" and p in objects and WOOD.fullmatch(n)}
    need(len(selected)==1025 and sum(n.startswith("Root flare ") for n in selected)==9 and "trunk" in selected,
         "wood/flare scope changed")
    named={p:n for n,p in selected.items()}
    origin_ptr=s.named["Object",ORIGIN];origin=s.resolve(origin_ptr,"Object")
    need(origin_ptr in objects and s.pointer(origin,"Object","parent")==0 and s.pointer(origin,"Object","adt")==0,
         "specimen origin hierarchy/animation")
    def unpack(b,n):return list(struct.unpack("<3f",s.field(b,"Object",n)))
    zeros=[0.]*3;ones=[1.]*3
    def static_basis(ob):
        return (all(unpack(ob,n)==zeros for n in ("loc","dloc","drot","dsize")) and
                all(unpack(ob,n)==ones for n in ("size","dscale")) and
                s.integer(ob,"Object","rotmode")==1 and list(struct.unpack("<16f",s.field(ob,"Object","parentinv")))==IDENT
                and not any(s.field(ob,"Object","constraints")))
    need(static_basis(origin) and unpack(origin,"rot")==[0.,0.,3.1415927410125732],"original root basis")
    z=unpack(origin,"rot")[2]; c,si=f32(math.cos(z)),f32(math.sin(z))
    world=[c,-si,0.,0.,si,c,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.]
    need(sha(struct.pack("<16f",*world))==WORLD_SHA,"specimen world transform fingerprint")
    def layer(m,dom,name,ty):
        cd=s.field(m,"Mesh",dom)
        b=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer"); w=s.layout["CustomDataLayer"][1]
        q,=[b[i:i+w] for i in range(0,len(b),w) if s.string(b[i:i+w],"CustomDataLayer","name")==name]
        need(s.integer(q,"CustomDataLayer","type")==ty,"original topology attribute type")
        return s.pointer(q,"CustomDataLayer","data")
    request={};meta={};mp_seen=set()
    for n,p in sorted(selected.items()):
        o=s.resolve(p,"Object")
        need(static_basis(o) and unpack(o,"rot")==zeros,"nonidentity descendant transform")
        pp=s.pointer(o,"Object","parent")
        need((pp==origin_ptr if n=="trunk" else pp in named),"unrecognized original direct wood parent")
        visited={p}; pp2=pp
        while pp2!=origin_ptr:
            need(pp2 in named and pp2 not in visited,"disjoint or cyclic wood ancestry")
            visited.add(pp2);pp2=s.pointer(s.resolve(pp2,"Object"),"Object","parent")
        mp=s.pointer(o,"Object","data")
        need(mp not in mp_seen,"unexpected duplicate mesh object");mp_seen.add(mp)
        m=s.resolve(mp,"Mesh");name=s.string(s.field(m,"Mesh","id"),"ID","name")[2:]
        nverts,nedges,nloops,nfaces=[s.integer(m,"Mesh",x) for x in ("totvert","totedge","totloop","totpoly")]
        k=s.resolve(s.pointer(m,"Mesh","key"),"Key")
        need(s.integer(k,"Key","type")==0 and s.integer(k,"Key","elemsize")==12,"not exact absolute key positions")
        y,=[q for q in s.entries(k,"Key","block","KeyBlock") if s.string(q,"KeyBlock","name")=="Year 25"]
        need(s.integer(y,"KeyBlock","totelem")==nverts,"Year25 coordinate count")
        request[n]={"v":s.pointer(y,"KeyBlock","data"),"e":layer(m,"edata",".edge_verts",46),
                    "l":layer(m,"ldata",".corner_vert",11),"f":s.pointer(m,"Mesh","poly_offset_indices")}
        meta[n]={"object":n,"mesh":name,"parent":ORIGIN if pp==origin_ptr else named[pp],
                 "key":s.string(s.field(k,"Key","id"),"ID","name")[2:],
                 "key_position":struct.unpack("<f",s.field(y,"KeyBlock","pos"))[0],
                 "nv":nverts,"ne":nedges,"nl":nloops,"nf":nfaces}
    wanted={p for q in request.values() for p in q.values()}
    raw={p:b for _,p,_,_,b in s.blocks(lambda c,x,p,t,n:p in wanted)}
    need(set(raw)==wanted,"incomplete original geometry buffers")
    vb=bytearray();fb=bytearray();receipts=[];edges_total=loops_total=0
    lo=[math.inf]*3; hi=[-math.inf]*3
    for owner,(n,member) in enumerate(request.items()):
        d={k:raw[p] for k,p in member.items()};r=meta[n]; nv,ne,nl,nf=[r[k] for k in ("nv","ne","nl","nf")]
        e=list(struct.iter_unpack("<2i",d["e"])); q=[i for i, in struct.iter_unpack("<i",d["l"])]
        offsets=[i for i, in struct.iter_unpack("<i",d["f"])]
        need(len(d["v"])==nv*12 and len(e)==ne and len(q)==nl and len(offsets)==nf+1
             and offsets[0]==0 and offsets[-1]==nl and all(0<=j<nv for j in q),"invalid original topology sizes")
        polys=[q[a:b] for a,b in zip(offsets,offsets[1:])]
        need(all(3<=len(p)<=255 and len(set(p))==len(p) for p in polys),"nonportable original polygon")
        edge_set={tuple(sorted((a,b))) for p in polys for a,b in zip(p,p[1:]+p[:1])}
        need(len(edge_set)==ne and edge_set=={tuple(sorted(row)) for row in e},"edge closure not reconstructible from source polys")
        first_vertex=len(vb)//12
        first_face=sum(z["nf"] for z in receipts)
        for p in polys:
            fb.extend(struct.pack("<B"+"i"*len(p)+"H",len(p),*(i+first_vertex for i in p),owner))
        for v in struct.iter_unpack("<3f",d["v"]):
            for j,x in enumerate(v):
                need(math.isfinite(x),"non-finite Year25 point")
                lo[j]=min(lo[j],x);hi[j]=max(hi[j],x)
        vb.extend(d["v"]); edges_total+=ne;loops_total+=nl
        receipts.append({**r,"owner_index":owner,"first_vertex":first_vertex,"first_face":first_face,
                         "year25_xyz_sha256":sha(d["v"]),"original_corner_sha256":sha(d["l"]),
                         "original_offsets_sha256":sha(d["f"])})
    nv,nf=len(vb)//12,sum(r["nf"] for r in receipts)
    need((nv,edges_total,loops_total,nf)==(63777,120435,240870,58708),"authored poly/point inventory differs")
    header=(f"ply\nformat binary_little_endian 1.0\n"
        "comment Magnolia Orchard ABSOLUTE Year 25 KeyBlock coordinates. Pre-modifier specimen-local, Z up metres.\n"
        "comment Not a sampled frame or appearance. No terrain, leaves, buds, wood modifiers, or material.\n"
        "comment Apply authored world matrix from sidecar only when world placement is desired.\n"
        f"element vertex {nv}\nproperty float x\nproperty float y\nproperty float z\n"
        f"element face {nf}\nproperty list uchar int vertex_indices\nproperty ushort wood_object\nend_header\n").encode()
    model=header+vb+fb
    gz=gzip.compress(model,compresslevel=9,mtime=0)
    report={"schema":"magnolia.orchard.raw-year25-wood.v1","master_sha256":SOURCE_SHA,
        "scene":SCENE,"scope":"saved pre-modifier absolute Year 25 KeyBlock, unanimated, no frame evaluation",
        "coords":"original specimen-local float32 XYZ, metres, Z up","origin":ORIGIN,
        "original_specimen_to_world_row_major":world,"original_specimen_to_world_le_f32_sha256":WORLD_SHA,
        "source_owner_counts":{"axis":1016,"root_flare":9},"vertex_count":nv,"edge_count_reconstructed":edges_total,
        "face_count":nf,"corner_count":loops_total,"bounds_specimen_local":[lo,hi],"counts":"unmodified source cages",
        "raw_ply_sha256":sha(model),"raw_ply_bytes":len(model),"gzip_sha256":sha(gz),"gzip_bytes":len(gz),
        "vertex_bytes_sha256":sha(vb),"face_bytes_sha256":sha(fb),"members":receipts}
    return gz,report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("new_output_directory",type=Path)
    a=p.parse_args();a.new_output_directory.mkdir(exist_ok=False)
    gz,receipt=archive(a.archive)
    for name,b in (("Magnolia-Orchard-Year25-Raw-Wood.ply.gz",gz),
                   ("Orchard-Year25-Raw-Wood.provenance.json",(json.dumps(receipt,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n").encode())):
        with (a.new_output_directory/name).open("xb") as f:f.write(b)
if __name__=="__main__":main()
