"""Actual R583 annual spruce wood ring-prefix closure. Full previous growth
vertices exact; literal current cap ring interpolated on actual full source
segment. Local changed terminal cap/strip strict cross/self checks; no old
woody donor shape change, no external/native/whole lifecycle claim.
"""
import argparse,collections,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(renew,proof,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query
    b=renew.read_bytes();P=json.loads(proof.read_bytes());assert H(b)==P['actual_source_sha256']=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef';D=json.loads(b);out.mkdir(exist_ok=False);results=[];tests=0;minimum=float('inf');holds=[]
    for var,t in enumerate(D['templates']):
        full=[mesh(np.asarray(r['wood_vertices'],'f8'),faces_for_rings(len(r['wood_vertices'])//6))for r in t]
        for i,r in enumerate(t):
            if not r['productive']:continue
            V=np.asarray(r['wood_vertices'],'f8').reshape(-1,6,3)
            for seg in r['segments']:
                g=seg['generation'];k0=seg['start_ring'];k1=seg['end_ring'];assert k1-k0==3
                for f in (.25,.5,.75):
                    z=3*f;k=k0+int(z);q=z-int(z);cap=V[k]*(1-q)+V[k+1]*q;W=np.concatenate((V[:k+1],cap[None,:,:])).reshape(-1,3);assert np.array_equal(W[:(k+1)*6],V[:k+1].reshape(-1,3))
                    F=faces_for_rings(len(W)//6);edge=collections.Counter(tuple(sorted((a,b)))for z in F for a,b in zip(z,z[1:]+z[:1]));assert set(edge.values())=={2}and len(W)-len(edge)+len(F)==2
                    # Full earlier rings/skin exact. Changed strip and current
                    # terminal cap tested explicitly against every retained
                    # nonincident triangle and every other mature local stem.
                    M=mesh(W,F);changed=set(range(6*k,6*k+6))|{len(F)-1};hits=[]
                    for d in (0,1):
                        X=M['Q'][d];u,v=query(X,X);keep=(u<v)&(np.isin(X['face'][u],list(changed))|np.isin(X['face'][v],list(changed)));u=u[keep];v=v[keep];T=X['T'];t0=np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[~t0];v=v[~t0];tests+=len(u)
                        area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);minimum=min(minimum,float(area.min()));assert np.all(area>0)
                        if len(u):
                            a=tri_hits(T[u],T[v])
                            if np.any(a):hits.append(dict(kind='self',fan=d,count=int(a.sum())))
                        for j,n in enumerate(full):
                            if j==i:continue
                            Y=n['Q'][d];u,v=query(X,Y);q0=np.isin(X['face'][u],list(changed));u=u[q0];v=v[q0];tests+=len(u)
                            if len(u):
                                a=tri_hits(T[u],Y['T'][v])
                                if np.any(a):hits.append(dict(kind='other_full_stem',fan=d,host=j,count=int(a.sum())))
                    if tests>25_000_000:raise RuntimeError('R588 current prefix exact source cap held')
                    if hits:holds.append(dict(variant=var,host=i,generation=g,fraction=f,actual_hits=hits))
                    results.append(dict(variant=var,host=i,generation=g,fraction=f,actual_prior_ring_count=k+1,actual_current_cap_vertex_sha256=H(cap.astype('<f8').tobytes()),actual_prefix_vertices=len(W),actual_prefix_faces=len(F),actual_prefix_source_sha256=H(W.astype('<f8').tobytes()),actual_new_cap_contacts=hits))
        print('variant',var,'states',len(results),'holds',len(holds),'narrow',tests,flush=True)
    assert len(results)==1344;b=raw(results);(out/'spruce-actual-annual-wood-prefix-r588-source.json').write_bytes(b);q=dict(scope='Actual R583 closed local new annual terminal stem prefixes, exact previous full rings and source interpolated current tip. Strict changed cap/strip vs local self/other full stems at sampled .25/.50/.75 only. Original linked source and old physical needle source untouched, external/native/continuous/art held.',actual_prior_R583_source_sha256=P['actual_source_sha256'],actual_sampled_prefix_states=len(results),actual_exact_previous_rings_all=True,actual_closed_prefix_topology_all=True,actual_min_positive_double_area_m2=minimum,actual_narrow_candidates=tests,actual_local_changed_cap_holds=holds,actual_source_sha256=H(b),actual_source_bytes=len(b),external_R580_full_crown_hold_preserved=True)
    (out/'spruce-actual-annual-wood-prefix-r588-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('renew','proof','out')];a=p.parse_args();main(a.renew,a.proof,a.out)
