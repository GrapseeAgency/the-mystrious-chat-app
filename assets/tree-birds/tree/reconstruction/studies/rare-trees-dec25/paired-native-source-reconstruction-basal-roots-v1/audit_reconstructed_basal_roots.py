#!/usr/bin/env python3
"""Actual readable source comparison, without Blender, against the exact prior
published V4/V5 pure cambial source. No old R10C/R11 geometry is reconstructed by
claim. All measurements here are on the generated candidate and stock arrays."""
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
import numpy as np
def need(x,m):
    if not bool(x):raise RuntimeError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gid(s,vals):
    return s._dense[np.asarray(vals,dtype=np.int64)]
def ground(x):
    a,b=x[...,0],x[...,1]
    return .008*np.cos(.71*a+.48*b)-.008+.026*np.sin(.14*a)*np.sin(.12*b)-.016*(1-np.exp(-.22*(a*a+b*b)))
def roots(s,V):
    q=[]
    for b in s.axes:
        if b.order!=-1:continue
        idx=gid(s,np.arange(s.offset[b.id],s.offset[b.id]+b.rings*b.sides)).reshape(b.rings,b.sides)
        need(np.all(idx>=0),"original entire root body preserved")
        vv=V[idx].astype(float);C=vv.mean(axis=1)
        H=vv[...,2]-ground(vv)
        maxH=H.max(1);minH=H.min(1)
        # Ground intersects the visible near-root sections, or lower skin is
        # already below grade. This rejects a floating elevated limb.
        visible=maxH>.005
        floating=visible & (minH>.003)
        diam=2*np.max(np.linalg.norm(vv-C[:,None,:],axis=2),axis=1)
        # True angular normal opposition of tube quads relative to their
        # measured centerline. Degenerate inactive skin is not accepted as a
        # visible body, and is counted explicitly rather than scored as good.
        a=vv[:-1]; bb=np.roll(a,-1,axis=1); c=np.roll(vv[1:],-1,axis=1);d=vv[1:]
        nn=np.cross(bb-a,c-a)+np.cross(c-a,d-a)
        r=(a+bb+c+d)*.25-(C[:-1,None,:]+C[1:,None,:])*.5
        area=np.linalg.norm(nn,axis=2);den=area*np.linalg.norm(r,axis=2)
        cos=np.divide(np.sum(nn*r,axis=2),den,out=np.zeros_like(den),where=den>1e-15)
        active=den>1e-12
        q.append({"axis":b.id,"start":b.start,"full":b.full,"socket":list(s.sockets[b.id]),"crest_m":np.round(maxH,8).tolist(),
        "lowest_m":np.round(minH,8).tolist(),"diameter_m":np.round(diam,8).tolist(),"floating_visible_station_count":int(np.count_nonzero(floating)),
        "visible_station_count":int(np.count_nonzero(visible)),"crest_max":float(maxH.max()),"tip_max":float(maxH[-1]),
        "strict_diameter_increase_stations":int(np.count_nonzero(np.diff(diam)>.0005)),"active_root_face_count":int(active.sum()),
        "non_outward_tube_quad_count":int(np.count_nonzero((cos<=0)&active)),"min_active_outward_cos":float(cos[active].min()) if active.any() else None})
    return q
def basal(s,V):
    b=s.axes[0];out=[]
    for i in range(12):
        ids=gid(s,np.arange(s.offset[0]+i*b.sides,s.offset[0]+(i+1)*b.sides));q=V[ids[ids>=0]].astype(float)
        center=np.array(s._cached_state[0][0][i]);rr=np.linalg.norm(q[:,:2]-center[:2],axis=1)
        out.append({"ring":i,"z_m":float(q[:,2].mean()),"max_radius_m":float(rr.max()),"median_radius_m":float(np.median(rr))})
    return out
def topo(p):
    # Full current directed manifold verification, vectorized; actual vertex
    # labels, not merely face normals or stock summary numbers.
    counts=np.asarray([len(f) for f in p.faces],dtype=np.int64)
    starts=np.r_[0,np.cumsum(counts)[:-1]]
    v=np.fromiter((x for f in p.faces for x in f),dtype=np.int64,count=int(counts.sum()))
    w=np.roll(v,-1);w[starts+counts-1]=v[starts]
    need(v.min()==0 and v.max()<p.n_verts and np.unique(v).size==p.n_verts,"no unused/new orphan vertex")
    need(np.all(v!=w),"nondegenerate edge topology")
    lo=np.minimum(v,w);hi=np.maximum(v,w);key=lo*p.n_verts+hi
    order=np.argsort(key);ks=key[order];need(len(ks)%2==0 and np.array_equal(ks[::2],ks[1::2]) and not np.any(ks[1:-1:2]==ks[2::2]),"all closed paired manifold edges")
    d=(v<w)[order];need(np.all(d[::2]!=d[1::2]),"opposite paired edge directions")
    E=len(ks)//2;need(p.n_verts-E+len(p.faces)==2,"Euler two")
    # All original axes remain within the existing connected trunk tree; prove
    # actual mesh component with a union over edges if scipy present.
    import scipy.sparse
    from scipy.sparse.csgraph import connected_components
    graph=scipy.sparse.coo_matrix((np.ones(len(lo),dtype=np.uint8),(lo,hi)),shape=(p.n_verts,p.n_verts)).tocsr()
    n,_=connected_components(graph,directed=False);need(n==1,"one actual connected closed surface")
    return {"vertices":p.n_verts,"faces":len(p.faces),"edges":E,"oriented_manifold":True,"connected_components":int(n),"euler":2}
def main():
    a=argparse.ArgumentParser();a.add_argument("--species",choices=("sweetgum","ginkgo"),required=True);a.add_argument("--stock",type=Path,required=True);a.add_argument("--out",type=Path,required=True);a.add_argument("--ages",default="0,.236,.635,1");q=a.parse_args()
    need(not q.out.exists(),"fresh independent immutable receipt")
    base=Path(__file__).resolve().parent;sys.path[:0]=[str(q.stock.resolve()),str(base)]
    from botanical_presets import SPEC,AGE_KEYS,YEAR_KEYS
    from cambial_geometry import CambialPlant as Old
    from reconstructed_cambial_geometry import CambialPlant as New
    start=time.monotonic();old=Old(SPEC[q.species]);new=New(SPEC[q.species])
    print("actual source stock/candidate initialized",flush=True)
    need(old.axes==new.axes and old.source.axes==new.source.axes,"all exact axis hierarchy, seed, birth, growth and orientations")
    need(all(old.sockets[x.id]==new.sockets[x.id] for x in old.axes if x.order>=1),"all original nonroot sockets exact")
    oL,oR=old.organs();nL,nR=new.organs()
    need(len(oL)==len(nL) and len(oR)==len(nR),"original exact organ roster")
    for x,y in zip(oL+oR,nL+nR):
        need(all(x[k]==y[k] for k in x if k!="host") and old._keep[x["host"]]==new._keep[y["host"]],"all original donor IDs/clocks and physical logical hosts")
    print("original organs and clocks preserved",flush=True)
    del oL,oR,nL,nR
    n=topo(new);print("candidate closed topology",n,flush=True)
    common=np.flatnonzero((old._dense>=0)&(new._dense>=0))
    unchanged=np.ones(old._all_vertices,dtype=bool)
    b=old.axes[0];unchanged[old.offset[0]:old.offset[0]+12*b.sides]=False
    for b in old.axes:
        if b.order==-1:
            unchanged[old.offset[b.id]:old.offset[b.id]+b.rings*b.sides]=False
            for lo in old.collar_offsets[b.id]:unchanged[lo:lo+b.sides]=False
    same=common[unchanged[common]]
    ages=[];positive=True
    for z in map(float,q.ages.split(",")):
        v=old.wood(z);w=new.wood(z)
        need(np.isfinite(v).all() and np.isfinite(w).all(),"finite actual shape keys")
        diff=np.abs(v[old._dense[same]]-w[new._dense[same]])
        need(not np.any(diff),"all non-root/basal logical source coordinates exact")
        tr=roots(old,v);nr=roots(new,w);tb=basal(old,v);nb=basal(new,w)
        report={"age":z,"outside_local_root_geometry_exact_vertices":len(same),"old_basal":tb,"new_basal":nb,"old_roots":tr,"new_roots":nr}
        if z==1.:
            checks={"every_root_embedded_distal":all(x["tip_max"]<-.035 for x in nr),"all_root_crests_visible":all(x["crest_max"]>.020 for x in nr),
            "no_floating_visible_root_stations":all(x["floating_visible_station_count"]==0 for x in nr),
            "root_crest_max_reduced":max(x["crest_max"]for x in nr)<max(x["crest_max"]for x in tr)*.8,
            "basal_radius_reduced":nb[0]["max_radius_m"]<tb[0]["max_radius_m"]*.87,
            "no_taper_upturn":all(x["strict_diameter_increase_stations"]==0 for x in nr),
            "all_active_tube_quads_outward":all(x["non_outward_tube_quad_count"]==0 for x in nr)}
            report["adult_geometry_checks"]=checks;positive=positive and all(checks.values())
        print(json.dumps({"age":z,"old_max":max(x["crest_max"]for x in tr),"new_max":max(x["crest_max"]for x in nr),"new_floating":sum(x["floating_visible_station_count"] for x in nr),"new_bad_quads":sum(x["non_outward_tube_quad_count"] for x in nr),"checks":report.get("adult_geometry_checks")}),flush=True)
        ages.append(report)
    j={"scope":"Pure actual source topology and sampled geometry only. No native, optics, full continuous collision/all-age claim or app integration.","species":q.species,"stock_cambial_source_sha256":sha(q.stock/"cambial_geometry.py"),"new_cambial_source_sha256":sha(base/"reconstructed_cambial_geometry.py"),"unchanged_source_age_clock":AGE_KEYS,"unchanged_source_season_clock":YEAR_KEYS,"axes":len(new.axes),"root_axes":7,"leaves":len(new.source.organs()[0]),"topology":n,"age_samples":ages,"adult_positive":positive,"elapsed_s":time.monotonic()-start}
    q.out.parent.mkdir(parents=True,exist_ok=True)
    with q.out.open("x") as f:json.dump(j,f,sort_keys=True,indent=2);f.write("\n")
    print("actual source receipt",sha(q.out),flush=True)
    if not positive:sys.exit(3)
if __name__=="__main__":main()
