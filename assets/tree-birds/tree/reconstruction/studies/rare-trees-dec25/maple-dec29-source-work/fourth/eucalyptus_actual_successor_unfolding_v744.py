"""Actual V742 newly produced opposite-pair geometry during unfolding.
Root ring and physical attachment stay exact; petiole length increases,
lamina longitudinal and transverse dimensions open at separate rates.
Conservative full mature local wood clearance and possible concurrent
full-size/partial peers; any failure remains hold. V733 external unchanged.
"""
import argparse,hashlib,json,sys,math,collections
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def smooth(x):return x*x*(3-2*x)
def partial(full,f):
    V=full.reshape(14,12,3);c=V.mean(1);out=V.copy()
    # Real petiole retains the basal cambial seat exactly. A growing petiole
    # lengthens differently from expanding lamina; early thickness retained.
    pl=.26+.74*smooth(f);ll=.10+.90*smooth(f);wide=.05+.95*smooth(f);thick=.55+.45*f
    for j in range(1,4):
        out[j]=c[0]+(c[j]-c[0])*pl+(V[j]-c[j])*(.7+.3*f)
    # Width direction from genuine two opposing perimeter sectors; keep each
    # cross section center and thickness independent, no interpolation from
    # visible full source to an unrelated donor. Closed paired tissue remains.
    for j in range(4,14):
        x=unit(V[j,0]-V[j,6]);y=V[j,3]-V[j,9];y=unit(y-x*(y@x));d=V[j]-c[j];remainder=d-(d@x)[:,None]*x-(d@y)[:,None]*y
        out[j]=c[0]+(c[3]-c[0])*pl+(c[j]-c[3])*ll+(d@x)[:,None]*x*wide+(d@y)[:,None]*y*thick+remainder*ll
    assert np.array_equal(out[0],V[0]);return out.reshape(-1,3)
def main(woodsource,leafsource,leafproof,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)]
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query
    wb=woodsource.read_bytes();lb=leafsource.read_bytes();p=json.loads(leafproof.read_bytes());assert H(wb)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e' and H(lb)==p['actual_new_source_sha256']=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94';W=json.loads(wb);D=json.loads(lb);out.mkdir(exist_ok=False);results=[];records=[]
    for var in (0,1):
        woodtemp=W['templates'][var];old=D['templates'][var];assert len(old)==1100 and not p['templates'][var]['actual_remaining_new_wood_holds']and not p['templates'][var]['actual_remaining_concurrent_leaf_holds'];WV=[];WF=[];owners=[];offset=0
        for w in woodtemp:
            v=np.asarray(w['ring_vertices'],'f8');f=faces_for_rings(len(v)//6);WV.extend(v.tolist());WF.extend(tuple(offset+k for k in z)for z in f);owners.extend([w['wood_id']]*len(f));offset+=len(v)
        wood=mesh(np.asarray(WV),WF);owners=np.asarray(owners);full=[mesh(np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])for r in old];gen=np.asarray([r['generation']for r in old]);lo=np.asarray([x['lo']for x in full]);hi=np.asarray([x['hi']for x in full]);tests=0
        for f in (.25,.5,.75):
            cand=[mesh(partial(x['vertices'],f),x['faces'])for x in full];nlo=np.asarray([x['lo']for x in cand]);nhi=np.asarray([x['hi']for x in cand]);holds=[];min_area=math.inf;rootexact=0
            def peer(a,b):
                n=0;rr=[]
                for d in (0,1):
                    X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
                    if len(u):
                        z=tri_hits(X['T'][u],Y['T'][v]);
                        if np.any(z):rr.append([d,int(z.sum())])
                return rr,n
            for i,(r,a) in enumerate(zip(old,cand)):
                assert np.array_equal(a['vertices'][:12],full[i]['vertices'][:12]);rootexact+=1
                for d in (0,1):
                    X=a['Q'][d];Y=wood['Q'][d];area=np.linalg.norm(np.cross(X['T'][:,1]-X['T'][:,0],X['T'][:,2]-X['T'][:,0]),axis=1);min_area=min(min_area,float(area.min()));assert np.all(area>1e-15);u,v=query(X,Y);tests+=len(u);own=owners[Y['face'][v]]==r['host_stem'];root_faces=np.isin(X['face'][u],list(range(12))+[156]);okay=~(own&root_faces);u=u[okay];v=v[okay]
                    if len(u):
                        z=tri_hits(X['T'][u],Y['T'][v]);
                        if np.any(z):holds.append(dict(kind='wood',id=i,fan=d,count=int(z.sum())))
                    # Strict nonincident self pairs; source leaves are closed
                    # oriented meshes. Nonincident triangle contacts held.
                    u,v=query(X,X);ix=(u<v);u=u[ix];v=v[ix];T=X['T'];touch=np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[~touch];v=v[~touch];tests+=len(u)
                    if len(u):
                        z=tri_hits(T[u],T[v]);
                        if np.any(z):holds.append(dict(kind='self',id=i,fan=d,count=int(z.sum())))
                ids=np.flatnonzero((np.abs(gen-gen[i])<=3)&(np.arange(len(full))!=i)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1))
                for j in ids:
                    rr,n=peer(a,full[j]);tests+=n
                    if rr:holds.append(dict(kind='full_peer',id=i,peer=int(j),hits=rr))
                ids=np.flatnonzero((np.abs(gen-gen[i])<=3)&(np.arange(len(cand))>i)&np.all(nhi>=a['lo'],axis=1)&np.all(nlo<=a['hi'],axis=1))
                for j in ids:
                    rr,n=peer(a,cand[j]);tests+=n
                    if rr:holds.append(dict(kind='partial_peer',id=i,peer=int(j),hits=rr))
                if tests>40_000_000:raise RuntimeError('V744 actual local unfolding cap held; no partial source accepted')
            RR=dict(variant=var,actual_fraction=f,actual_actors=len(cand),actual_exact_basal_ring_count=rootexact,minimum_double_area_m2=min_area,actual_contacts=holds,narrow_candidates_cumulative=tests,actual_candidate_geometry_sha256=H(np.concatenate([a['vertices']for a in cand]).astype('<f8').tobytes()))
            results.append(RR);(out/f'variant-{var}-fraction-{f}.json').write_bytes(raw(RR));print('variant',var,'fraction',f,'contacts',len(holds),'narrow',tests,flush=True)
    q=dict(scope='Actual V742 successor linked local physical three partial leaf stages on fixed source root; all existing complete donors preserved; overconservative full mature wood/all possible concurrent local peer screen at three stages only, not continuous/full crown/native/art acceptance.',actual_source_sha256=H(lb),actual_wood_sha256=H(wb),actual_sampled_donor_states=6*1100,actual_source_results=results,actual_basal_ring_exact_all=True,prior_external_V733_held=True)
    (out/'eucalyptus-actual-successor-unfolding-v744-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_source_results'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('woodsource','leafsource','leafproof','out')];a=p.parse_args();main(a.woodsource,a.leafsource,a.leafproof,a.out)
