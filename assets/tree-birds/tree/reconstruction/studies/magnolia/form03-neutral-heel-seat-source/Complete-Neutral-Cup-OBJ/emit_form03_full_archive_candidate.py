"""Emit one complete neutral Cup03 archive candidate. No bpy or original writes."""
import hashlib,json,math,struct,sys
from pathlib import Path
from verify_orchard_station_ledger import Source,SOURCE_SHA

ARCHIVE="Cup 03 • nine tepals"
ARCHIVE_MESH="Double tepals / trunk-0-0-2:n4-flower"
HEART="Cup 03 • exposed heart"
PATCH="780404ea6c3d0b762e03e47bdac4e96679435f99486f69465a3cb994cd441b6d"
ANATOMY="8d973c5921d6ab330565828b7e9935536aec990a1ce765ddcd33dabef245bf85"
SEAT="e8a1b3373b2c80f21b000012bd989eef4cb06be5d5398a0ae52203168c906b1b"
ARCHIVE_POINTS="19290f22d52e3df5cc7b2dcb19c74a48fce57d8ad61c006e750d03e620f3225f"

def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p,d):
    b=Path(p).read_bytes();need(sha(b)==d,"published dependency mismatch")
    return json.loads(b)
def sub(a,b):return [x-y for x,y in zip(a,b)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def mul(a,s):return [x*s for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    x,y,z=a;u,v,w=b
    return [y*w-z*v,z*u-x*w,x*v-y*u]
def norm(v):return math.sqrt(dot(v,v))
def interior(hit,a,b,c):
    u,v,w=sub(b,a),sub(c,a),sub(hit,a)
    A,B,C,D,E=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    det=A*C-B*B
    j,k=(D*C-E*B)/det,(E*A-D*B)/det
    return min(j,k,1-j-k)>1e-5

def main():
    if len(sys.argv)!=5:raise SystemExit("usage: emit_form03_full_archive_candidate.py R10.blend ANATOMY.json ARCHIVED-SEATS.json OVERRIDE.json")
    s=Source(Path(sys.argv[1]))
    anatomy=pin(sys.argv[2],ANATOMY); seats=pin(sys.argv[3],SEAT)["donors"]; patch=pin(sys.argv[4],PATCH)
    case,=[x for x in anatomy["candidates"] if x["candidate"]=="main:50/ledger-1200"]
    need(case["form"]==3 and patch["row"]==27 and patch["tepal_edge"]==242 and patch["receiver_face"]==20,
         "unexpected form or patch")
    names=[ARCHIVE,HEART]+[f"Tepal 03.{i:02} • attached to ground" for i in range(9)]
    req={}
    def layer(m,dom,key,typ):
        cd=s.field(m,"Mesh",dom)
        raw=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer")
        step=s.layout["CustomDataLayer"][1]
        q,=[raw[i:i+step] for i in range(0,len(raw),step)
            if s.string(raw[i:i+step],"CustomDataLayer","name")==key]
        need(s.integer(q,"CustomDataLayer","type")==typ,"attribute datatype drift")
        return s.pointer(q,"CustomDataLayer","data")
    for name in names:
        ob=s.by_name("Object",name); p=s.pointer(ob,"Object","data")
        need(p==s.named["Mesh",ARCHIVE_MESH if name==ARCHIVE else name],"original mesh binding")
        m=s.resolve(p,"Mesh")
        req[name]={"vertices":layer(m,"vdata","position",48),"edges":layer(m,"edata",".edge_verts",46),
                   "corners":layer(m,"ldata",".corner_vert",11),"poly":s.pointer(m,"Mesh","poly_offset_indices")}
    pointers={p for x in req.values() for p in x.values()}
    chunks={p:b for _,p,_,_,b in s.blocks(lambda k,x,p,t,n:p in pointers)}
    need(pointers==set(chunks),"archive buffer closure")
    def part(name):
        d={k:chunks[p] for k,p in req[name].items()}
        if name in seats:
            need(all(sha(d[k])==h for k,h in seats[name]["buffer_sha256"].items()),"archived donor buffer drift")
        verts=list(struct.iter_unpack("<3f",d["vertices"]))
        edges=list(struct.iter_unpack("<2i",d["edges"]))
        loops=[i for i, in struct.iter_unpack("<i",d["corners"])]
        offsets=[i for i, in struct.iter_unpack("<i",d["poly"])]
        need(offsets[0]==0 and offsets[-1]==len(loops) and all(b-a>=3 for a,b in zip(offsets,offsets[1:]))
             and all(0<=i<len(verts) for i in loops),"archive face topology limits")
        return d,verts,edges,[loops[a:b] for a,b in zip(offsets,offsets[1:])]
    d,v,e,f=part(ARCHIVE)
    need(sha(d["vertices"])==ARCHIVE_POINTS and len(v)==1620 and len(e)==3042 and len(f)==1518,"original assembly drift")
    adj=[set() for _ in v]
    for a,b in e:adj[a].add(b);adj[b].add(a)
    seen=set();components=[]
    for i in range(len(v)):
        if i in seen:continue
        c={i};q=[i]
        while q:
            for j in adj[q.pop()]:
                if j not in c:c.add(j);q.append(j)
        seen|=c;components.append(c)
    need([len(c) for c in components]==[126]*9+[18,24]+[12]*37,"original cup component layout")
    cd,_,_,hf=part(HEART)
    need(cd["vertices"]==d["vertices"][1134*12:1176*12] and hf[20]==[24,25,33,32],"exact embedded heart/face identity")
    for r,name in enumerate(names[2:]):
        _,x,edges,faces=part(name); u=r*126; pool=set(range(u,u+126))
        need(len(x)==126 and components[r]==pool,"archived rank range")
        found_edges={tuple(sorted((a-u,b-u))) for a,b in e if a in pool and b in pool}
        need(found_edges=={tuple(sorted(z)) for z in edges},"rank edge indexing mismatch")
        found_faces={tuple(sorted(a-u for a in face)) for face in f if all(a in pool for a in face)}
        need(found_faces=={tuple(sorted(z)) for z in faces},"rank face indexing mismatch")
        j,k=seats[name]["vertices"]
        need((j,k)==(3,66),"unexpected original material edge")
        midpoint=mul(add(v[u+j],v[u+k]),.5)
        need(math.dist(midpoint,case["tepals"][r]["hinge_local"])<=2.1e-9,"rank/atlas midpoint mismatch")
    old=struct.unpack("<3f",bytes.fromhex(patch["original_row_le_f32_hex"]))
    new=struct.unpack("<3f",bytes.fromhex(patch["override_row_le_f32_hex"]))
    delta=sub(new,old);need(delta==patch["delta_m"],"not the published translation")
    upper=[v[1134+k] for k in hf[20]]
    before=[v[3],v[66]]
    after=[add(x,delta) for x in before]
    tags=[]
    for diagonal in (((0,1,2),(0,2,3)),((0,1,3),(1,2,3))):
        crossings=0; dims=[]
        for q in diagonal:
            a,b,c=(upper[j] for j in q)
            N=cross(sub(b,a),sub(c,a));N=mul(N,1/norm(N))
            B=[dot(sub(vv,a),N) for vv in before];A=[dot(sub(vv,a),N) for vv in after]
            need(.00028<min(B)<.00034 and .00093<max(B)<.00097,"original assembled heel clearance")
            need(min(A)<-.00031 and max(A)>.00031,"corrected assembled material edge doesn't straddle receiver")
            t=A[0]/(A[0]-A[1]); p=add(after[0],mul(sub(after[1],after[0]),t))
            crossings+=interior(p,a,b,c)
            dims.append((B,A))
        need(crossings==1,"assembled neutral corrected edge misses interior")
        tags.append(dims)
    output=[add(p,delta) if i<126 else p for i,p in enumerate(v)]
    need(sum(tuple(a)!=tuple(b) for a,b in zip(v,output))==126 and output[126:]==v[126:],
         "rank-zero-only candidate")
    print("# Magnolia R10 authored Cup03 FULL neutral form; one detached localized candidate; not f9615 or a render")
    print("# 1620 vertices; 1518 original polygons; nine tepals, two heart components, 37 filament components")
    print("# 126 original rank00 points translated by the exact published neutral correction, all other points and topology frozen")
    print("# Z up, metres, neutral donor-space; original reference-layout object offset intentionally not included")
    print(f"# R10 {SOURCE_SHA}; archived Position field {ARCHIVE_POINTS}; patch {PATCH}")
    print("# Assembled rank00 edge/receiver signed distances, original/candidate metrics: "+json.dumps(tags,separators=(",",":")))
    print("o Cup03_CompleteOriginalNeutral_Rank00_Seat_Candidate")
    for p in output: print("v "+" ".join(format(x,".17g") for x in p))
    for face in f: print("f "+" ".join(str(j+1) for j in face))
if __name__=="__main__":main()
