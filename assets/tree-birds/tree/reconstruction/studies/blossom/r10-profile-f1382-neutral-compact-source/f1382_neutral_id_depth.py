"""Independent neutral f1382 ID/depth reference against its exact compact packet.

Software-only coverage (390x844, two-sided opaque, integer pixel centers,
Q16 snapped x/y, top-left fill, Q32 vertex z mapped to D24 with exact integer
interpolation, depth LESS with original occurrence/triangle-order ties).
No Blender or native app. No colors, beauty, shader or GPU equivalence claim.
"""
import argparse,collections,gzip,hashlib,io,json,os,struct,time
from pathlib import Path
from zipfile import ZipFile
import numpy as np

PARENT="d09c9958de19ba4842e87d24b9b72fe12c700fae1dacc66d70bdd464ef8e28bf"
PACK="6f8a3c6cd87ee645d3c8239e8bc9d37f81fe25c44462cc6373749e9128651d8a"
K=3.649223540173158
AUV=(.5,.08575)
W,H=390,844
I=1<<16
HALF=I//2
FAR=(1<<24)-1
ZRES=(1<<32)-1
EMPTY=(1<<32)-1
MIB=2**20
RDT=np.dtype([("actor","<u4"),("source_proto","<u4"),("source_tri","<u4"),("slot","<u4"),
              ("source_vertices","<u4",(3,)),("source_xyz","<f4",(3,3))])
COLL={"01 Woody organs","02 | Nursery leaves","03 | Last-order spurs","04 | Flowers and leaves","06 | Sweeping lateral fans",
"07 | New umbel and leaf stations","08 | Root collar","10 | Transient nurse branches","11 | Spurs in the young crown",
"12 | First leaves on reaching boughs","13 | Shoots across two summers","14 | Where the branches were",
"Living Forks | exact branch seats and wind","Yoshino R9 | Crown renewal and habitat","Yoshino R9 | Verified mature woodland perch"}
OMIT=("falling petals","drifting petals","petal fall","| scatter","litter")

def need(c,why):
    if not c:raise ValueError(why)

def sha(b):return hashlib.sha256(b).hexdigest()

def canon(o):return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()

def verify_path(path,n,d):
    p=Path(path)
    need(p.is_file() and not p.is_symlink() and p.stat().st_size==n,"exact pinned file path or size")
    with p.open("rb") as f:need(hashlib.file_digest(f,"sha256").hexdigest()==d,"exact pinned file digest")
    return p

def in_scope(r):
    a=r["source_carrier"]
    name=(a or r["object"])[0].casefold()
    labels=r["original_carrier_collections"] if a else r["original_owner_collections"]
    return r["object"][0]!="Icosphere" and bool(COLL.intersection(labels)) and not any(w in name for w in OMIT)

def camera(m):
    c=m["camera"]
    need(c["name"]=="Profile | 390 × 844" and c["raster_effective"]==[W,H] and c["type"]=="ORTHO","authored original camera")
    A=np.array(c["projection_matrix"],np.float64).reshape(4,4)@np.linalg.inv(np.array(c["world_matrix"],np.float64).reshape(4,4))
    B=A.copy()
    B[:2]=A[:2]/K+np.outer(2*np.array(AUV)-1.-A[:2,3]/K,A[3])
    need(np.all(B[3]==[0,0,0,1]) and np.allclose((B[:2,3]+1)/2,AUV,atol=1e-14,rtol=0),"authored companion")
    return B

def stream(z,p,k,typ):
    i=p["streams"][k]; b=z.read(i["path"])
    need(0<len(b)==i["bytes"]<=42*MIB and sha(b)==i["sha256"],"native array fingerprint")
    return np.frombuffer(b,dtype=typ)

def geometry(z,p,face_slots=False):
    X=stream(z,p,"xyz_f32","<f4").reshape(-1,3)
    t=stream(z,p,"triangle_corner_i32","<i4")
    c=stream(z,p,"corner_vertex_i32","<i4")
    need(t.min()>=0 and t.max()<len(c),"original corner indices")
    T=c[t].reshape(-1,3)
    need(T.min()>=0 and T.max()<len(X) and np.isfinite(X).all() and np.max(np.abs(X))<=1024 and
         len(T)==p["counts"]["triangle"] and len(X)==p["counts"]["vertex"],"original vertex indices/coordinates")
    S=None
    if face_slots:S=stream(z,p,"face_material_i32","<i4")[stream(z,p,"triangle_face_i32","<i4")]
    return X,T,S

def transform(G,X):
    # Identical explicit independent x/y/z evaluation for both source streams.
    return ((G[:,None,:,0]*X[:,:,None,0]+G[:,None,:,1]*X[:,:,None,1])
              +G[:,None,:,2]*X[:,:,None,2])+G[:,None,:,3]

def window(Q):
    w=Q.copy()
    w[:,:,:2]=(Q[:,:,:2]+1)*np.array([W/2,H/2],dtype=np.float64)
    need(np.isfinite(w).all() and np.max(np.abs(w[:,:,:2]))<4096, "raster coordinate magnitude")
    w[:,:,:2]=np.rint(w[:,:,:2]*I)
    # Actual pinned living source vertices are depth-admitted. Fail on a
    # new capture that would require homogeneous near/far triangle clipping.
    need(np.min(Q[:,:,2])>=-1. and np.max(Q[:,:,2])<=1.,"this matched view would require depth clipping")
    w[:,:,2]=np.rint((Q[:,:,2]+1)*(.5*ZRES))
    return w.astype(np.int64)

def ori(A,B,S):
    u=B-A;v=S-A
    return u[:,0]*v[:,1]-u[:,1]*v[:,0]

def top_left(A,B):
    d=B-A
    return (d[:,1]<0)|((d[:,1]==0)&(d[:,0]<0))

def bounds(Q,offset=0):
    l=(Q[:,:,:2].min(axis=1)-HALF-offset+(I-1))//I
    r=(Q[:,:,:2].max(axis=1)-HALF+offset)//I
    return np.maximum(l,0),np.minimum(r,np.array([W-1,H-1]))

class Raster:
    def __init__(self):
        self.d=np.full(W*H,FAR,dtype="<u4")
        self.a=np.full(W*H,EMPTY,dtype="<u4")
        self.t=np.full(W*H,EMPTY,dtype="<u4")
        self.work=collections.Counter()

    def draw(self,actor,tri,Q):
        q=window(Q)
        l,h=bounds(q)
        N=np.maximum(h-l+1,0)
        n=N[:,0]*N[:,1]
        use=np.flatnonzero(n)
        if not len(use):return
        # Normalized winding, scope deliberately two-sided.
        u=ori(q[:,0,:2],q[:,1,:2],q[:,2,:2])
        inv=u<0
        q[inv,1:]=q[inv,1:][:,::-1]
        u=np.abs(u)
        e=n[use]
        ends=np.cumsum(e)
        need(int(ends[-1])<=13000000,"per-batch candidate sample budget")
        starts=np.r_[0,ends[:-1]]
        self.work["integer_bbox_sample_pairs"]+=int(ends[-1])
        for begin in range(0,ends[-1],60000):
            j=np.arange(begin,min(ends[-1],begin+60000))
            k=np.searchsorted(ends,j,side="right")
            g=use[k];p=j-starts[k]
            x=l[g,0]+p%N[g,0];y=l[g,1]+p//N[g,0]
            S=np.column_stack((x*I+HALF,y*I+HALF))
            V=q[g,:,:2]
            edges=[];ok=u[g]>0
            for s,t in ((1,2),(2,0),(0,1)):
                a=ori(V[:,s],V[:,t],S)
                ok&=(a>0)|((a==0)&top_left(V[:,s],V[:,t]))
                edges.append(a)
            mask=np.flatnonzero(ok)
            self.work["covered_fragments_before_depth"]+=len(mask)
            for slot in mask:
                source=int(g[slot]);src_a=int(actor[source]);src_t=int(tri[source])
                d0,d1,d2=map(int,q[source,:,2])
                w0,w1,w2=(int(e[slot])for e in edges)
                area=int(u[source])
                if w0+w1+w2!=area:raise ValueError("integer barycentric normalization")
                numerator=(w0*d0+w1*d1+w2*d2)*FAR
                den=area*ZRES
                # Exact integer D24 half-up after exact fixed-point interpolation.
                d=(2*numerator+den)//(2*den)
                j=int(y[slot])*W+int(x[slot])
                # Emulate original occurrence-major/triangle-major strict LESS
                # regardless of acceleration order.
                old=int(self.d[j])
                if d<old or (d==old and d<FAR and (src_a,src_t)<(int(self.a[j]),int(self.t[j]))):
                    self.d[j]=d
                    self.a[j]=src_a
                    self.t[j]=src_t

    def serial(self):
        return np.column_stack((self.a,self.t,self.d)).astype("<u4").tobytes()

def bvh_leaves(X,T,batch=24):
    """Independent longest-center-spread median partitions, not Morton grouping."""
    q=X[T].astype(np.float64)
    c=q.mean(axis=1)
    a=q.min(axis=1);b=q.max(axis=1)
    todo=[np.arange(len(T),dtype=np.int32)]
    leaves=[]
    while todo:
        x=todo.pop()
        if len(x)<=batch:
            leaves.append(x);continue
        p=c[x]
        k=int(np.argmax(p.max(axis=0)-p.min(axis=0)))
        h=len(x)//2
        y=x[np.argpartition(p[:,k],h,kind="introselect")]
        todo.append(y[h:]);todo.append(y[:h])
    R=np.full((len(leaves),batch),-1,dtype=np.int32)
    lo=[];hi=[]
    for i,x in enumerate(leaves):
        R[i,:len(x)]=x
        lo.append(a[x].min(axis=0));hi.append(b[x].max(axis=0))
    return R,np.array(lo),np.array(hi)

def archive_candidates(X,T,M,stop):
    groups,lo,hi=bvh_leaves(X,T)
    for start in range(0,len(M),60):
        if time.monotonic()>stop:raise TimeoutError("bounded source reference deadline")
        F=M[start:start+60]
        # Independent interval envelope: choose lower/upper source endpoint
        # for each coefficient, not center/radius.
        low=np.broadcast_to(F[:,None,:2,3],(len(F),len(groups),2)).copy()
        high=low.copy()
        for j in range(3):
            p=F[:,None,:2,j]*lo[None,:,j,None]
            q=F[:,None,:2,j]*hi[None,:,j,None]
            low+=np.minimum(p,q);high+=np.maximum(p,q)
        # Outward pad of two subpixels in window coordinates, comfortably
        # covering Q16 quantization and finite binary64 product/add rounding.
        sc=np.array([W/2,H/2])
        first=np.ceil(((low+1)*sc-.5)-2./I).astype(np.int32)
        last=np.floor(((high+1)*sc-.5)+2./I).astype(np.int32)
        ok=np.flatnonzero(((last>=first).all(axis=2)&(last>=0).all(axis=2)&
                           (first<np.array([W,H])).all(axis=2)).ravel())
        for p in range(0,len(ok),512):
            d=ok[p:p+512]
            a=np.repeat(start+d//len(groups),groups.shape[1])
            t=groups[d%len(groups)].ravel()
            good=t>=0
            if np.any(good):yield a[good],t[good]

def read_pack(path,header,C):
    p=verify_path(path,3149876,PACK)
    b=p.read_bytes()
    with gzip.GzipFile(fileobj=io.BytesIO(b),mode="rb")as f:
        need(f.read(8)==b"YFS1382\0","reduced capture magic")
        n,=struct.unpack("<I",f.read(4))
        need(0<n<=65536,"reduced header cap")
        m=json.loads(f.read(n))
        need(m["schema"]=="yoshino-fit-f1382-conservative-draw-source-v1" and m["archive_sha256"]==PARENT
             and m["frame"]==1382 and m["raster"]==[W,H] and m["retained_count"]==39898
             and m["roster_count"]==12580 and m["record_stride"]==RDT.itemsize and not m["preview_draw_available"]
             and np.array_equal(C,np.array(m["companion_matrix_f64"],dtype=np.float64)),"source packet fit or dossier")
        q=np.frombuffer(f.read(m["retained_count"]*RDT.itemsize),dtype=RDT)
        need(len(q)==39898 and 0<m["actor_bytes"]<32*MIB,"source packet counts")
        ids=np.unique(q["actor"])
        need(len(ids)==12580 and int(ids.max())<len(header) and
             f.read(m["actor_bytes"])==b"".join(header[int(a)] for a in ids) and not f.read(1),"verbatim original affected occurrence table")
        k=q["actor"].astype(np.uint64)*2**32+q["source_tri"].astype(np.uint64)
        need((k[1:]>k[:-1]).all(),"retained native stable IDs")
    return q

def write_new(p,data):
    q=Path(p);temp=q.with_name(q.name+".partial")
    need(not q.exists() and not temp.exists(),"existing reference output")
    mine=False
    try:
        with temp.open("xb") as f:
            mine=True;f.write(data);f.flush();os.fsync(f.fileno())
        os.link(temp,q)
    finally:
        if mine:temp.unlink(missing_ok=True)

def run(original,compact,out=None,appendix=None,budget=550):
    archive=verify_path(original,86794357,PARENT)
    stop=time.monotonic()+budget
    with ZipFile(archive)as z:
        m=json.loads(z.read("stage.json"));C=camera(m)
        need(m["frame"]==1382 and m["preceding_original_marker_names"]==["Full bloom"],"authored mature date")
        P=m["prototype_table"]
        raw=z.read("actors.ndjson");rows=raw.splitlines(keepends=True)
        need(sha(raw)==m["rows"]["sha256"] and len(rows)==32153 and len(P)==1682,"full canonical actor roster")
        a=list(map(json.loads,rows))
        pick=np.array([in_scope(q)for q in a])
        proto=np.array([q["mesh"] for q in a],dtype=np.int32)
        baseW=np.array([q["matrix_world"]for q in a],dtype=np.float64).reshape(-1,4,4)
        M=(C@baseW)[:,:3].copy()
        need(np.isfinite(M).all()and np.max(np.abs(M))<=1024,"precision model bounds")
        r=read_pack(compact,rows,C)
        need(pick[r["actor"]].all()and np.array_equal(r["source_proto"],proto[r["actor"]]),"retained original living actor/prototype identity")
        ren=Raster()
        for i in np.unique(r["source_proto"]):
            X,T,S=geometry(z,P[i],True)
            q=r[r["source_proto"]==i];ti=q["source_tri"]
            need(int(ti.max())<len(T) and np.array_equal(q["source_vertices"],T[ti]) and
                 np.array_equal(q["source_xyz"],X[T[ti]]) and np.array_equal(q["slot"],S[ti]),
                 "compacted triangle ID geometry/slot mismatch")
        for pos in range(0,len(r),4000):
            q=r[pos:pos+4000]
            ren.draw(q["actor"],q["source_tri"],transform(M[q["actor"]],q["source_xyz"].astype(np.float64)))
        truth=Raster()
        G=collections.defaultdict(list)
        for k,i in enumerate(proto):
            if pick[k]:G[int(i)].append(k)
        need(sum(map(len,G.values()))==31191 and sum(len(x)*P[j]["counts"]["triangle"] for j,x in G.items())==1489119180,"identity of original neutral living scope")
        for ordinal,i in enumerate(sorted(G)):
            if ordinal%250==0:
                import sys
                print("ORIGINAL_RASTER_REFERENCE",ordinal,len(G),dict(truth.work),file=sys.stderr,flush=True)
            X,T,_=geometry(z,P[i]);rows0=np.array(G[i],dtype=np.int32)
            for local,tri in archive_candidates(X,T,M[rows0],stop):
                truth.work["projected_original_triangle_envelopes"]+=len(tri)
                need(truth.work["projected_original_triangle_envelopes"]<85000000,"bounded independent reference")
                actor=rows0[local]
                truth.draw(actor,tri,transform(M[actor],X[T[tri]].astype(np.float64)))
        A=truth.serial();B=ren.serial()
        different=(truth.a!=ren.a)|(truth.t!=ren.t)|(truth.d!=ren.d)
        q=np.flatnonzero(different)
        bad=[]
        for x in q[:16]:
            j=int(x)
            bad.append(dict(x=j%W,y=j//W, original=[int(truth.a[j]),int(truth.t[j]),int(truth.d[j])],
                          compact=[int(ren.a[j]),int(ren.t[j]),int(ren.d[j])]))
        result=dict(frame=1382,archive_sha256=PARENT,compact_pack_sha256=PACK,raster=[W,H],
                    rule="Q16 window x/y, nearest-even snap; two-sided top-left single center; Q32 vertices to D24 half-up exact rational interpolation, strict LESS with original source identity ties",
                    reference_id_depth_sha256=sha(A),compact_id_depth_sha256=sha(B),
                    identical_all_samples=A==B,original_visible_centers=int(np.count_nonzero(truth.a!=EMPTY)),
                    compact_visible_centers=int(np.count_nonzero(ren.a!=EMPTY)),
                    disagreeing_samples=len(q),mismatch_excerpt=bad,
                    reference_work=dict(truth.work),compact_work=dict(ren.work),
                    opaque_living_scope_only=True,native_appearance_or_device_eligibility=False,full_archive_unchanged=True)
        matched=A==B
        if appendix is not None and not matched:
            # Exact existing source records only; no renderer or altered master.
            # Derive a compatibility addendum only when a missing source winner
            # is the sole difference. Re-raster after adding and hard-check all.
            need(len(q)>0,"there is no compatibility addendum")
            picks={(int(truth.a[j]),int(truth.t[j]))for j in q if truth.a[j]!=EMPTY}
            old=set(zip(map(int,r["actor"]),map(int,r["source_tri"]),strict=True))
            add=sorted(picks-old)
            need(0<len(add)<=25000,"bounded source addendum")
            S=np.empty(len(add),dtype=RDT);cache={}
            for i,(act,tri) in enumerate(add):
                k=int(proto[act])
                if k not in cache:cache[k]=geometry(z,P[k],True)
                X,T,A0=cache[k];v=T[tri]
                S[i]=(act,k,tri,int(A0[tri]),v,X[v])
            for k in range(0,len(S),4000):
                t=S[k:k+4000];ren.draw(t["actor"],t["source_tri"],transform(M[t["actor"]],t["source_xyz"].astype(np.float64)))
            need(ren.serial()==A,"exact addendum failed matched full raster")
            matched=True
            actor_ids=np.unique(S["actor"]);by=b"".join(rows[int(i)]for i in actor_ids)
            hdr=canon(dict(archive_sha256=PARENT,compact_pack_sha256=PACK,witness_sha256=sha(A),raster=[W,H],
                           exact_added_records=len(S),exact_actors=len(actor_ids),actor_bytes=len(by),
                           record_stride=RDT.itemsize,original_core_unchanged=True,device_activation=False))
            s=io.BytesIO()
            with gzip.GzipFile(filename="",mode="wb",fileobj=s,mtime=0,compresslevel=6)as f:
                f.write(b"YA1382\0\0"+struct.pack("<I",len(hdr))+hdr+S.tobytes()+by)
            out_bytes=s.getvalue()
            if appendix!=":proof":write_new(appendix,out_bytes)
            result.update(compatible_addendum_exact_extra_triangles=len(S),matched_every_sample_with_addendum=True,
                          addendum_bytes=len(out_bytes),addendum_sha256=sha(out_bytes))
        result["reference_model_matches_retained_source"]=matched
        if out is not None:
            need(matched,"do not emit an equivalent reference if the loaded packet differs")
            j=canon(result)
            s=io.BytesIO()
            with gzip.GzipFile(filename="",mode="wb",fileobj=s,mtime=0,compresslevel=6) as f:
                f.write(b"YI1382\0\0"+struct.pack("<I",len(j))+j+A)
            blob=s.getvalue()
            need(gzip.decompress(blob)==b"YI1382\0\0"+struct.pack("<I",len(j))+j+A,
                 "full fixed-view neutral ID-depth readback")
            if str(out)!=":proof":write_new(out,blob)
            result.update(standalone_reference_pack_bytes=len(blob),standalone_reference_pack_sha256=sha(blob),
                          wrote_reference_file=str(out)!=":proof",reference_encoding="gzip6/mtime0")
        return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    p.add_argument("compact")
    p.add_argument("--output-reference",type=Path,help="new, separately authorized neutral proof output")
    p.add_argument("--compatibility-addendum",help="new, separately authorized path or :proof for in-memory only")
    a=p.parse_args()
    print(json.dumps(run(a.archive,a.compact,a.output_reference,a.compatibility_addendum),
                     ensure_ascii=False,indent=2))
