"""Produce a conservative neutral f1382 one-lens draw source. No image or native run.

Scope: existing original living-tree archive; opaque, two-sided, single exact
pixel-center sampling; frozen affine model. A primitive is excluded only if
every possible sample is hidden by a certainly covered nearer primitive, or
its conservative footprint has no samples. Uncertain depth and edges stay.
This does not reproduce native translucency, app raster conventions or motion.
"""
import argparse,collections,gzip,hashlib,io,json,os,struct,time,zlib
from pathlib import Path
from zipfile import ZipFile
import numpy as np

SOURCE="d09c9958de19ba4842e87d24b9b72fe12c700fae1dacc66d70bdd464ef8e28bf"
FITTING_K=3.649223540173158
ROOT_UV=(.5,.08575)
WH=(390,844)
E=2.**-22
DEADLINE=520.
MIB=1024**2
COLL={"01 Woody organs","02 | Nursery leaves","03 | Last-order spurs","04 | Flowers and leaves","06 | Sweeping lateral fans",
"07 | New umbel and leaf stations","08 | Root collar","10 | Transient nurse branches","11 | Spurs in the young crown",
"12 | First leaves on reaching boughs","13 | Shoots across two summers","14 | Where the branches were",
"Living Forks | exact branch seats and wind","Yoshino R9 | Crown renewal and habitat","Yoshino R9 | Verified mature woodland perch"}
OMIT=("falling petals","drifting petals","petal fall","| scatter","litter")
RDT=np.dtype([("actor","<u4"),("source_proto","<u4"),("source_tri","<u4"),("slot","<u4"),
              ("source_vertices","<u4",(3,)),("source_xyz","<f4",(3,3))])

def need(x,msg):
    if not x:raise ValueError(msg)

def sha(b):return hashlib.sha256(b).hexdigest()
def jd(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def keep_actor(a):
    q=a["source_carrier"]
    w=(q or a["object"])[0].casefold()
    return (a["object"][0]!="Icosphere" and not any(j in w for j in OMIT) and bool(
         COLL.intersection(a["original_carrier_collections"] if q else a["original_owner_collections"])))

def camera(m):
    c=m["camera"];need(c["name"]=="Profile | 390 × 844" and tuple(c["raster_effective"])==WH,"original lens")
    C=np.array(c["projection_matrix"],dtype=np.float64).reshape(4,4) @ np.linalg.inv(
        np.array(c["world_matrix"],dtype=np.float64).reshape(4,4))
    need(np.array_equal(C[3],np.array([0.,0.,0.,1.])),"orthography")
    C[:2]=C[:2]/FITTING_K+np.outer(2*np.array(ROOT_UV)-1-C[:2,3]/FITTING_K,C[3])
    need(np.allclose((C[:2,3]+1)*.5,ROOT_UV,rtol=0,atol=1e-13),"companion anchor")
    return C

def arr(z,p,k,typ):
    i=p["streams"][k]
    b=z.read(i["path"])
    need(0<len(b)==i["bytes"]<=42*MIB and sha(b)==i["sha256"],"exact native stream")
    return np.frombuffer(b,dtype=typ)

def load(z,p,paint=False):
    f=arr(z,p,"xyz_f32","<f4").reshape(-1,3)
    cv=arr(z,p,"corner_vertex_i32","<i4")
    tc=arr(z,p,"triangle_corner_i32","<i4")
    need(tc.size and tc.min()>=0 and tc.max()<len(cv),"canonical corner indices")
    i=cv[tc].reshape(-1,3)
    need(i.min()>=0 and i.max()<len(f) and np.isfinite(f).all() and np.abs(f).max()<=1024,"canonical xyz or assumed source bound")
    c=p["counts"]
    need(c["vertex"]==len(f) and c["triangle"]==len(i) and c["corner"]==len(cv),"prototype count")
    color=None
    if paint:
        fc=arr(z,p,"triangle_face_i32","<i4")
        q=arr(z,p,"face_material_i32","<i4")
        need(fc.size==len(i) and fc.min()>=0 and fc.max()<len(q) and q.min()>=0,"canonical face/slot indices")
        color=q[fc]
    return f,i,color

def morton_order(q):
    l=q.min(axis=0);w=q.max(axis=0)-l
    u=(np.clip((q-l)/np.where(w>0,w,1),0,1)*1023).astype(np.uint32)
    k=np.zeros(len(u),dtype=np.uint32)
    for b in range(10):
        for a in range(3):k|=((u[:,a]>>b)&1)<<(3*b+a)
    return np.argsort(k,kind="stable")

def bounds_for_raster(lo,hi,wh,pad):
    w=np.asarray(wh,dtype=np.float64)
    # E=2^-22 is far above roundoff for the frozen finite <=1024 affine domain.
    # A second outward term covers viewport conversion arithmetic.
    a=np.ceil((lo[:,:2]+1-pad)*(w*.5)-.5-2.**-25).astype(np.int32)
    b=np.floor((hi[:,:2]+1+pad)*(w*.5)-.5+2.**-25).astype(np.int32)
    return np.maximum(a,0),np.minimum(b,w.astype(np.int32)-1)

def candidate_batches(X,T,M,clock_limit,group=32):
    tri=X[T].astype(np.float64)
    order=morton_order(tri.mean(axis=1))
    at=np.arange(0,len(tri),group)
    lo=np.minimum.reduceat(tri.min(axis=1)[order],at,axis=0)
    hi=np.maximum.reduceat(tri.max(axis=1)[order],at,axis=0)
    c=(lo+hi)*.5
    r=(hi-lo)*.5
    for base in range(0,len(M),64):
        if time.monotonic()>clock_limit:raise TimeoutError("source selection deadline")
        A=M[base:base+64]
        k=np.einsum("aij,gj->agi",A[:,:,:3],c)+A[:,None,:,3]
        e=np.einsum("aij,gj->agi",np.abs(A[:,:,:3]),r)
        L=(k-e).reshape(-1,3);H=(k+e).reshape(-1,3)
        u,v=bounds_for_raster(L,H,WH,8*E)
        admitted=np.flatnonzero(((v>=u).all(axis=1))&(L[:,2]<=1+8*E)&(H[:,2]>=-1-8*E))
        for off in range(0,len(admitted),2048):
            d=admitted[off:off+2048]
            j=np.repeat((base+d//len(c)),group)
            pseudo=(d[:,None]%len(c)*group+np.arange(group)[None,:]).ravel()
            ok=pseudo<len(order)
            if ok.any():
                t=order[pseudo[ok]];n=j[ok]
                yield n,t

def edge(P,Q,S):
    A=Q-P;B=S-P
    v=A[:,0]*B[:,1]-A[:,1]*B[:,0]
    # Triangle vertices each have <=E projected-coordinate error; difference
    # errors (including binary64 subtraction and exact-rational sample-center
    # rounding) are bounded by D. Account for perturbations in both products.
    D=4*E
    e=D*(np.abs(A).sum(axis=1)+np.abs(B).sum(axis=1))+2*D*D
    e+=2.**-43*(1+np.abs(A[:,0]*B[:,1])+np.abs(A[:,1]*B[:,0]))
    return v-e,v+e

def project(X,T,M,actor,tri):
    G=M[actor]
    can=np.einsum("nij,nkj->nki",G[:,:,:3],X[T[tri]].astype(np.float64))+G[:,None,:,3]
    need(np.isfinite(can).all() and np.max(np.abs(can))<2**23,"derived projection bound")
    return can

def sample_batches(Q,stop,wh):
    # Pair list is bounded by disjoint slices; a pathological large source
    # triangle does not force unbounded materialization of its footprint.
    w,h=wh
    lo,hi=Q.min(axis=1),Q.max(axis=1)
    l,r=bounds_for_raster(lo,hi,wh,2*E)
    dd=np.maximum(r-l+1,0)
    alln=dd[:,0]*dd[:,1]
    alln[(lo[:,2]>1+2*E)|(hi[:,2]<-1-2*E)]=0
    z=np.flatnonzero(alln)
    if not len(z):return
    n=alln[z].astype(np.int64)
    ends=np.cumsum(n)
    need(int(ends[-1])<=18000000,"one geometry batch footprint budget")
    starts=np.r_[0,ends[:-1]]
    for ix in range(0,ends[-1],120000):
        if time.monotonic()>stop:raise TimeoutError("source sample deadline")
        q=np.arange(ix,min(ends[-1],ix+120000),dtype=np.int64)
        j=np.searchsorted(ends,q,side="right");i=z[j];k=q-starts[j]
        px=l[i,0]+k%dd[i,0];py=l[i,1]+k//dd[i,0]
        s=np.column_stack(((2*px+1-w)/w,(2*py+1-h)/h))
        P=Q[i,:,:2]
        al,ah=edge(P[:,0,:],P[:,1,:],P[:,2,:])
        el,eh=zip(*(edge(P[:,u,:],P[:,v,:],s)for u,v in ((0,1),(1,2),(2,0))),strict=True)
        el=np.array(el);eh=np.array(eh)
        possible=((ah>=0)&(eh>=0).all(axis=0))|((al<=0)&(el<=0).all(axis=0))
        certain=(((al>0)&(el>0).all(axis=0))|((ah<0)&(eh<0).all(axis=0)))
        certain&=(lo[i,2]>-1+2*E)&(hi[i,2]<1-2*E)
        yield i,(py*w+px),possible,certain,lo[i,2]-2*E,hi[i,2]+2*E

def update(Q,barrier,stop,wh,retention=False):
    chosen=np.zeros(len(Q),dtype=bool)
    samples=0
    for tri,pix,possible,strict,near,far in sample_batches(Q,stop,wh):
        samples+=len(tri)
        if retention:
            # Conservative: this triangle might cover a center and might lie
            # in front of (or tie) the closest certain opaque blocking bound.
            q=possible&(near<=barrier[pix])
            chosen[tri[q]]=True
        else:np.minimum.at(barrier,pix[strict],far[strict])
    return chosen,samples

def diagnostic(f,ids,proof):
    probes={(0,3637),(0,1113),(14073,4043),(28500,2579)}
    q=set(tuple(map(int,k))for k in ids)
    need(probes<=q,"authentic previously verified nearest source witness was lost")
    proof["previous_exact_nearest_source_controls_retained"]=len(probes)

def source(raw,output=None,deadline=DEADLINE):
    p=Path(raw)
    need(p.is_file()and not p.is_symlink()and p.stat().st_size==86794357,"immutable f1382 archived source path")
    with p.open("rb")as f:need(hashlib.file_digest(f,"sha256").hexdigest()==SOURCE,"immutable f1382 archived source")
    stop=time.monotonic()+deadline
    stages=collections.Counter();meta={}
    with ZipFile(p)as z:
        m=json.loads(z.read("stage.json"))
        need(m["frame"]==1382 and m["preceding_original_marker_names"]==["Full bloom"],"authored full bloom date")
        B=camera(m)
        rr=z.read("actors.ndjson")
        need(len(rr)==m["rows"]["bytes"]and sha(rr)==m["rows"]["sha256"],"actor roster proof")
        rows=rr.splitlines(keepends=True)
        a=list(map(json.loads,rows));N=len(a)
        need(N==32153,"canonical occurrence total")
        grouped=collections.defaultdict(list)
        M=(B@np.array([x["matrix_world"]for x in a],dtype=np.float64).reshape(N,4,4))[:,:3]
        need(np.isfinite(M).all()and np.max(np.abs(M))<=1024,"assumed affine error bound")
        for i,o in enumerate(a):
            if keep_actor(o):grouped[o["mesh"]].append(i)
        protos=m["prototype_table"]
        baseline=sum(len(v)*protos[k]["counts"]["triangle"]for k,v in grouped.items())
        need(baseline==1489119180 and sum(map(len,grouped.values()))==31191,"expected exact original living scope")
        barrier=np.full(WH[0]*WH[1],np.inf)
        allsel={}
        for mode in ("barrier","retain"):
            for pass_index,pi in enumerate(sorted(grouped)):
                if pass_index % 200 == 0:
                    import sys
                    print("SOURCE_ANALYSIS",mode,pass_index,len(grouped),str(dict(stages)),file=sys.stderr,flush=True)
                X,T,_=load(z,protos[pi])
                indices=np.asarray(grouped[pi],dtype=np.int32)
                cam=M[indices]
                matches=[]
                for ai,ti in candidate_batches(X,T,cam,stop):
                    # Break up a projected quad covering many pixels without pathological peak memory.
                    for pos in range(0,len(ai),8192):
                        q,r=ai[pos:pos+8192],ti[pos:pos+8192]
                        Q=project(X,T,cam,q,r)
                        pick,cost=update(Q,barrier,stop,WH,retention=mode=="retain")
                        stages[mode+"_triangle_envelopes"]+=len(Q)
                        stages[mode+"_find_sample_pairs"]+=cost
                        need(stages[mode+"_triangle_envelopes"]<85000000 and stages[mode+"_find_sample_pairs"]<22000000,
                             "scoped workload budget")
                        if mode=="retain" and np.any(pick):
                            matches.append(np.column_stack((indices[q[pick]],r[pick])).astype("<u4"))
                if matches:allsel[pi]=np.vstack(matches)
        count=sum(len(vis)for vis in allsel.values())
        need(0<count<=400000,"retained triangle budget; no partial artifact")
        ids=np.vstack(list(allsel.values()));need(len(np.unique(ids,axis=0))==count,"repeated native triangle identity")
        diagnostic(p,ids,meta)
        replay=np.full(len(barrier),np.inf)
        packet=[]
        selected=np.unique(ids[:,0])
        for pi,vis in sorted(allsel.items()):
            X,T,S=load(z,protos[pi],True)
            actor,tri=vis.T
            R=np.empty(len(vis),dtype=RDT);R["actor"]=actor;R["source_proto"]=pi;R["source_tri"]=tri
            R["slot"]=S[tri];R["source_vertices"]=T[tri];R["source_xyz"]=X[T[tri]]
            packet.append(R)
            for i in range(0,len(vis),8192):
                aa,tt=actor[i:i+8192],tri[i:i+8192]
                Q=project(X,T,M,aa,tt)
                update(Q,replay,stop,WH)
        need(np.array_equal(replay,barrier),"retained geometry changes conservative barrier")
        packed_actor=b"".join(rows[int(i)]for i in selected)
        geom=np.concatenate(packet);order=np.lexsort((geom["source_tri"],geom["actor"]))
        geom=geom[order]
        camera_header=dict(schema="yoshino-fit-f1382-conservative-draw-source-v1",archive_sha256=SOURCE,frame=1382,
             companion_matrix_f64=B.tolist(),raster=WH,geometry_model="opaque two-sided single center; neutral source only",
             coverage_contract="conservative interval geometry only; neutral matched raster not claimed",
             retained_count=count,roster_count=len(selected),record_stride=RDT.itemsize,
             actor_bytes=len(packed_actor),dtype=RDT.descr,preview_draw_available=False)
        hdr=jd(camera_header)
        mem=io.BytesIO()
        with gzip.GzipFile(fileobj=mem,filename="",mode="wb",mtime=0,compresslevel=6) as out:
            out.write(b"YFS1382\0"+struct.pack("<I",len(hdr))+hdr)
            out.write(np.ascontiguousarray(geom).tobytes());out.write(packed_actor)
        result=mem.getvalue()
        verify_pack(result,z,protos,rows,hdr)
        meta.update(dict(raw_baseline_living_triangle_instances=baseline,retained_original_triangles=count,
                        retained_original_actors=len(selected),all_model_depth_bound_samples_match=True,
                        model_guaranteed_covered_samples=int(np.count_nonzero(np.isfinite(barrier))),
                        draw_source_pack_sha256=sha(result),draw_source_pack_bytes=len(result),
                        compressed_encoding="gzip6/mtime0/zlib "+zlib.ZLIB_RUNTIME_VERSION,work=dict(stages),
                        no_image_or_viewer_output=True,app_preview_eligible=False,archive_sha256=SOURCE))
        if output is not None:
            out=Path(output)
            part=out.with_name(out.name+".partial")
            need(not out.exists() and not part.exists(),"existing output path")
            owned=False
            try:
                with part.open("xb") as f:
                    owned=True
                    f.write(result);f.flush();os.fsync(f.fileno())
                os.link(part,out)
            finally:
                if owned:part.unlink(missing_ok=True)
        return meta

def verify_pack(b,z,P,rows,header):
    with gzip.GzipFile(fileobj=io.BytesIO(b),mode="rb") as f:
        need(f.read(8)==b"YFS1382\0","draw source magic")
        n,=struct.unpack("<I",f.read(4));need(0<n<=65536 and f.read(n)==header,"draw source header")
        h=json.loads(header)
        size=RDT.itemsize*h["retained_count"];data=f.read(size)
        need(len(data)==size,"draw source record length")
        allrows=np.frombuffer(data,dtype=RDT)
        for ident in np.unique(allrows["source_proto"]):
            X,T,S=load(z,P[ident],True)
            q=allrows[allrows["source_proto"]==ident];ti=q["source_tri"]
            need(np.array_equal(q["source_vertices"],T[ti])and np.array_equal(q["source_xyz"],X[T[ti]])
                 and np.array_equal(q["slot"],S[ti]),"draw source provenance mismatch")
        actors=np.unique(allrows["actor"])
        need(len(actors)==h["roster_count"]and f.read(h["actor_bytes"])==b"".join(rows[int(j)]for j in actors)
             and f.read(1)==b"","draw source exact actor stream")

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    p.add_argument("--output",help="new, separately authorized staging path, never an app resource")
    a=p.parse_args()
    print(json.dumps(source(a.archive,a.output),ensure_ascii=False,indent=2))
