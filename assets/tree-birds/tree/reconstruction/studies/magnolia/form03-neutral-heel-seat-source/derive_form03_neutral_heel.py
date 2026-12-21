"""Derive one neutral Form03 Hinge source override from the pinned archived donor geometry."""
import hashlib,json,math,struct,sys
from pathlib import Path
from verify_orchard_station_ledger import Source,SOURCE_SHA

HUE="Heel index • from 16 source flowers"
HEART="Cup 03 • exposed heart"
DONOR="Tepal 03.00 • attached to ground"
SEAT="e8a1b3373b2c80f21b000012bd989eef4cb06be5d5398a0ae52203168c906b1b"
ANATOMY="8d973c5921d6ab330565828b7e9935536aec990a1ce765ddcd33dabef245bf85"
def need(v,m):
    if not v:raise ValueError(m)
def read(p,h):
    b=Path(p).read_bytes()
    need(hashlib.sha256(b).hexdigest()==h,"wrong published input")
    return json.loads(b)
def sub(a,b):return [x-y for x,y in zip(a,b)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def mul(a,s):return [x*s for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    x,y,z=a;u,v,w=b
    return [y*w-z*v,z*u-x*w,x*v-y*u]
def norm(a):return math.sqrt(dot(a,a))
def plane(a,b,c):
    n=cross(sub(b,a),sub(c,a))
    need(norm(n)>1e-8,"degenerate receiver face")
    return mul(n,1/norm(n))
def inside(p,a,b,c,m=1e-5):
    u,v,w=sub(b,a),sub(c,a),sub(p,a)
    A,B,C,D,E=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    den=A*C-B*B
    j,k=(D*C-E*B)/den,(E*A-D*B)/den
    return min(j,k,1-j-k)>m

def main():
    if len(sys.argv)!=4:raise SystemExit("usage: derive_form03_neutral_heel.py R10.blend ANATOMY.json ARCHIVED_SEAT.json")
    src=Source(Path(sys.argv[1]))
    anatomy=read(sys.argv[2],ANATOMY)
    archived=read(sys.argv[3],SEAT)["donors"]
    witness,=[v for v in anatomy["candidates"] if v["candidate"]=="main:50/ledger-1200"]
    need(witness["form"]==3 and witness["tepals"][0]["atlas_row"]==27,"wrong authored row")
    need(archived[DONOR]["edge_id"]==242 and archived[DONOR]["vertices"]==[3,66],"wrong archived heel")
    nodes={n:src.by_name("Mesh",n) for n in (HUE,HEART)}
    def layer(m,dom,name,typ):
        cd=src.field(m,"Mesh",dom)
        raw=src.resolve(src.pointer(cd,"CustomData","layers"),"CustomDataLayer")
        step=src.layout["CustomDataLayer"][1]
        x,=[raw[i:i+step] for i in range(0,len(raw),step)
             if src.string(raw[i:i+step],"CustomDataLayer","name")==name]
        need(src.integer(x,"CustomDataLayer","type")==typ,"attribute layout")
        return src.pointer(x,"CustomDataLayer","data")
    heart,atlas=nodes[HEART],nodes[HUE]
    ptr={"vertices":layer(heart,"vdata","position",48),"corners":layer(heart,"ldata",".corner_vert",11),
         "poly":src.pointer(heart,"Mesh","poly_offset_indices"),"hinge":layer(atlas,"vdata","Hinge",48)}
    raw={p:b for _,p,_,_,b in src.blocks(lambda c,x,p,t,n:p in ptr.values())}
    need(set(ptr.values())==set(raw),"archive buffer incomplete")
    for k in ("vertices","corners","poly"):
        need(hashlib.sha256(raw[ptr[k]]).hexdigest()==archived[HEART]["buffer_sha256"][k],"heart geometry drift")
    coords=list(struct.iter_unpack("<3f",raw[ptr["vertices"]]))
    loops=[i for i, in struct.iter_unpack("<i",raw[ptr["corners"]])]
    offsets=[i for i, in struct.iter_unpack("<i",raw[ptr["poly"]])]
    face=loops[offsets[20]:offsets[21]]
    need(face==[24,25,33,32],"upper receiver polygon provenance")
    v=[coords[j] for j in face]
    hinge=raw[ptr["hinge"]]; at=27*12
    need(len(hinge)==144*12,"atlas size")
    before=struct.unpack_from("<3f",hinge,at)
    need(list(before)==witness["tepals"][0]["hinge_local"],"original row mismatch")
    n=plane(*v[:3])
    planarity=abs(dot(sub(v[3],v[0]),n))
    need(planarity<0.00000005,"nonplanar insertion face")
    displacement=dot(sub(before,v[0]),n)
    need(.00055<displacement<.00070,"source offset not in the narrow measured envelope")
    after=struct.unpack("<3f",struct.pack("<3f",*sub(before,mul(n,displacement))))
    heel=archived[DONOR]["endpoints_local_m"]
    def trace(anchor, triangles):
        values=[]
        for ids in triangles:
            a,b,c=[v[j] for j in ids];N=plane(a,b,c)
            x,y=[add(anchor,e) for e in heel]
            d,e=[dot(sub(q,a),N) for q in (x,y)]
            p=add(x,mul(sub(y,x),d/(d-e))) if d*e<0 else None
            values.append({"triangle_vertex_ids":[face[j] for j in ids],
                           "endpoint_signed_m":[d,e],"proper_crossing":p is not None and inside(p,a,b,c)})
        return values
    diagonals=([(0,1,2),(0,2,3)],[(0,1,3),(1,2,3)])
    checks=[]
    for tris in diagonals:
        old,new=trace(before,tris),trace(after,tris)
        need(all(min(t["endpoint_signed_m"])>.00050 for t in old),"source exterior clearance not proven")
        need(sum(t["proper_crossing"] for t in new)==1,"patched edge is not an interior crossing")
        checks.append({"original":old,"candidate":new})
    override=hinge[:at]+struct.pack("<3f",*after)+hinge[at+12:]
    need(override[:at]==hinge[:at] and override[at+12:]==hinge[at+12:] and override!=hinge,"nonlocal change")
    print(json.dumps({"schema":"anuxeve.magnolia.form03-neutral-seat-override.v1","archive_sha256":SOURCE_SHA,
       "anatomy_sha256":ANATOMY,"archived_seat_sha256":SEAT,"candidate_id":"main:50/ledger-1200",
       "scope":"Neutral donor basis only: not evaluated f9615, activation, rendered visibility, or live attachment.",
       "apply_scope":"Additive and detached one-site branch only; no global edit of shared atlas or master.",
       "atlas_mesh":HUE,"attribute":"Hinge","row":27,"original_float32_xyz_m":before,
       "override_float32_xyz_m":after,"delta_m":sub(after,before),
       "original_row_le_f32_hex":hinge[at:at+12].hex(),"override_row_le_f32_hex":override[at:at+12].hex(),
       "unapplied_atlas_original_sha256":hashlib.sha256(hinge).hexdigest(),
       "conceptual_one_row_atlas_override_sha256":hashlib.sha256(override).hexdigest(),
       "receiver_mesh":HEART,"receiver_face":20,"receiver_face_vertex_ids":face,
       "face_max_planarity_error_m":planarity,"tepal_mesh":DONOR,"tepal_edge":242,"tepal_edge_vertex_ids":[3,66],
       "alternative_receiver_diagonal_checks":checks},ensure_ascii=False,indent=2,sort_keys=True))
if __name__=="__main__":main()
