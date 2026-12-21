"""Stdout-only OBJ containing two exact archived neutral donor meshes and one heel translation."""
import hashlib,json,math,struct,sys
from pathlib import Path
from verify_orchard_station_ledger import Source

OVERRIDE="780404ea6c3d0b762e03e47bdac4e96679435f99486f69465a3cb994cd441b6d"
SEATS="e8a1b3373b2c80f21b000012bd989eef4cb06be5d5398a0ae52203168c906b1b"
HEART="Cup 03 • exposed heart"
TEPAL="Tepal 03.00 • attached to ground"

def need(v,m):
    if not v:raise ValueError(m)

def pin(p,expected):
    b=Path(p).read_bytes()
    need(hashlib.sha256(b).hexdigest()==expected,"source receipt SHA mismatch")
    return json.loads(b)

def main():
    if len(sys.argv)!=4:raise SystemExit("usage: emit_form03_neutral_obj.py ORIGINAL_R10.blend OVERRIDE.json ARCHIVED_SEATS.json")
    s=Source(Path(sys.argv[1]))
    patch=pin(sys.argv[2],OVERRIDE)
    seats=pin(sys.argv[3],SEATS)["donors"]
    need(patch["candidate_id"]=="main:50/ledger-1200" and patch["receiver_face"]==20 and
         patch["row"]==27 and patch["tepal_edge"]==242 and patch["receiver_mesh"]==HEART and
         patch["tepal_mesh"]==TEPAL,"unexpected authored patch scope")
    tr=struct.unpack("<3f",bytes.fromhex(patch["override_row_le_f32_hex"]))
    need(list(tr)==patch["override_float32_xyz_m"],"float32 row inconsistency")
    def layer(m,dom,name,typ):
        cd=s.field(m,"Mesh",dom)
        raw=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer")
        stride=s.layout["CustomDataLayer"][1]
        a,=[raw[i:i+stride] for i in range(0,len(raw),stride)
            if s.string(raw[i:i+stride],"CustomDataLayer","name")==name]
        need(s.integer(a,"CustomDataLayer","type")==typ,"altered packed layer type")
        return s.pointer(a,"CustomDataLayer","data")
    requests={}
    for n in (HEART,TEPAL):
        p=s.named["Mesh",n]
        ob=s.by_name("Object",n)
        need(p==s.pointer(ob,"Object","data"),"unverified original Object to Mesh")
        m=s.resolve(p,"Mesh")
        requests[n]=dict(vertices=layer(m,"vdata","position",48),edges=layer(m,"edata",".edge_verts",46),
            corners=layer(m,"ldata",".corner_vert",11),poly=s.pointer(m,"Mesh","poly_offset_indices"))
    all_ptr={p for wanted in requests.values() for p in wanted.values()}
    raw={p:b for _,p,_,_,b in s.blocks(lambda c,x,p,t,n:p in all_ptr)}
    need(set(raw)==all_ptr,"missing source geometry buffers")
    lines=["# Magnolia R10 authentic donor-space Form03 rank00 diagnostic",
           "# ORIGINAL NEUTRAL HEART + ONE HINGE-OVERRIDE TEPAL; not f9615, not a full cup or a render",
           "# Blender source axes (Z up), metres, no camera, material, texture or lighting",
           "# Heart unchanged. Tepal translated by exact published replacement Hinge float32 vector.",
           "# Override SHA-256 "+OVERRIDE,"# Archived seat SHA-256 "+SEATS]
    base=1
    for n,label,offset in ((HEART,"Original_Cup03_Heart",(0.,0.,0.)),
                          (TEPAL,"Rank00_Tepal_Neutral_Hinge_Candidate",tr)):
        arrays={k:raw[p] for k,p in requests[n].items()}
        for k,h in seats[n]["buffer_sha256"].items():
            need(hashlib.sha256(arrays[k]).hexdigest()==h,"source geometry fingerprint drift")
        verts=list(struct.iter_unpack("<3f",arrays["vertices"]))
        edges=list(struct.iter_unpack("<2i",arrays["edges"]))
        loop=[v for v, in struct.iter_unpack("<i",arrays["corners"])]
        polys=[v for v, in struct.iter_unpack("<i",arrays["poly"])]
        need(len(polys)>1 and polys[0]==0 and polys[-1]==len(loop) and
             all(0<=i<len(verts) for i in loop) and all(b-a>=3 for a,b in zip(polys,polys[1:])),
             "malformed native face topology")
        if n==HEART:
            need(loop[polys[20]:polys[21]]==patch["receiver_face_vertex_ids"],"neutral receiver drift")
        else:
            need(list(edges[242])==patch["tepal_edge_vertex_ids"] and
                 [list(verts[i]) for i in edges[242]]==seats[n]["endpoints_local_m"],"neutral heel drift")
        lines+=["o "+label]
        for p in verts:
            a=[x+y for x,y in zip(p,offset)]
            need(all(math.isfinite(x) for x in a),"nonfinite geometry")
            lines.append("v "+" ".join(format(x,".17g") for x in a))
        for a,b in zip(polys,polys[1:]):
            lines.append("f "+" ".join(str(base+i) for i in loop[a:b]))
        base+=len(verts)
    print("\n".join(lines))

if __name__=="__main__":main()
