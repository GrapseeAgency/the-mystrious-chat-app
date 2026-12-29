"""Actual R584 newly emerging annual needles. Four-angled closed cross section
and exact living basal root retained, independent longitudinal and radial
elongation phases. Full old/possible concurrent new local peer screen; no
external/canopy/wind/native/art acceptance.
"""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def smooth(x):return x*x*(3-2*x)
def partial(p,f):
    q=p.reshape(4,4,3);c=q.mean(1);o=q.copy();length=.08+.92*smooth(f);rad=.44+.56*smooth(f)
    for j in range(1,4):
        o[j]=c[0]+(c[j]-c[0])*length+(q[j]-c[j])*rad
    assert np.array_equal(o[0],q[0]);return o.reshape(-1,3)
def main(original,renew,fullsource,fullproof,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query
    a=original.read_bytes();r=renew.read_bytes();b=fullsource.read_bytes();proof=json.loads(fullproof.read_bytes());assert H(a)=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b'and H(r)=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef' and H(b)==proof['actual_new_source_sha256'];D=json.loads(a);R=json.loads(r);P=json.loads(b);out.mkdir(exist_ok=False);results=[]
    for var in (0,1):
        old=D['templates'][var]['donors'];new=P['templates'][var];src=R['templates'][var];q=proof['templates'][var];assert not q['actual_wood_hold_rows']and not q['actual_old_concurrent_peer_hold_rows']and not q['actual_new_possible_concurrent_peer_hold_rows'];oldmesh=[mesh(np.asarray(x['vertices'],'f8'),[tuple(f)for f in x['faces']])for x in old];oldlo=np.asarray([x['lo']for x in oldmesh]);oldhi=np.asarray([x['hi']for x in oldmesh]);full=[mesh(np.asarray(x['vertices'],'f8'),[tuple(f)for f in x['faces']])for x in new];lo=np.asarray([x['lo']for x in full]);hi=np.asarray([x['hi']for x in full]);g=np.asarray([x['generation']for x in new]);WV=[];WF=[];owners=[];off=0
        for h in src:
            v=np.asarray(h['wood_vertices'],'f8');f=faces_for_rings(len(v)//6);WV.extend(v.tolist());WF.extend(tuple(k+off for k in z)for z in f);owners.extend([h['wood_id']]*len(f));off+=len(v)
        wood=mesh(np.asarray(WV),WF);owners=np.asarray(owners);tests=0
        def peer(a,b):
            n=0;h=[]
            for d in (0,1):
                X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
                if len(u):
                    z=tri_hits(X['T'][u],Y['T'][v])
                    if np.any(z):h.append([d,int(z.sum())])
            return n,h
        for f in (.25,.5,.75):
            cand=[mesh(partial(x['vertices'],f),x['faces'])for x in full];clo=np.asarray([x['lo']for x in cand]);chi=np.asarray([x['hi']for x in cand]);holds=[];minimum=math.inf
            for i,(a0,o)in enumerate(zip(cand,new)):
                assert np.array_equal(a0['vertices'][:4],full[i]['vertices'][:4])
                for d in (0,1):
                    X=a0['Q'][d];Y=wood['Q'][d];area=np.linalg.norm(np.cross(X['T'][:,1]-X['T'][:,0],X['T'][:,2]-X['T'][:,0]),axis=1);minimum=min(minimum,float(area.min()));assert np.all(area>1e-15);u,v=query(X,Y);tests+=len(u);mine=owners[Y['face'][v]]==o['host_stem'];allowed=np.isin(X['face'][u],[0,1,2,3,13]);ok=~(mine&allowed);u=u[ok];v=v[ok]
                    if len(u):
                        z=tri_hits(X['T'][u],Y['T'][v]);
                        if np.any(z):holds.append(dict(kind='wood',id=i,fan=d,count=int(z.sum())))
                    u,v=query(X,X);ix=u<v;u=u[ix];v=v[ix];T=X['T'];inc=np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[~inc];v=v[~inc];tests+=len(u)
                    if len(u):
                        z=tri_hits(T[u],T[v])
                        if np.any(z):holds.append(dict(kind='self',id=i,fan=d,count=int(z.sum())))
                if o['generation']<=8:
                    ids=np.flatnonzero(np.all(oldhi>=a0['lo'],axis=1)&np.all(oldlo<=a0['hi'],axis=1))
                    for j in ids:
                        n,h=peer(a0,oldmesh[j]);tests+=n
                        if h:holds.append(dict(kind='old_peer',id=i,peer=int(j),hits=h))
                ids=np.flatnonzero((np.abs(g-g[i])<=9)&(np.arange(len(full))!=i)&np.all(hi>=a0['lo'],axis=1)&np.all(lo<=a0['hi'],axis=1))
                for j in ids:
                    n,h=peer(a0,full[j]);tests+=n
                    if h:holds.append(dict(kind='full_peer',id=i,peer=int(j),hits=h))
                ids=np.flatnonzero((np.abs(g-g[i])<=9)&(np.arange(len(cand))>i)&np.all(chi>=a0['lo'],axis=1)&np.all(clo<=a0['hi'],axis=1))
                for j in ids:
                    n,h=peer(a0,cand[j]);tests+=n
                    if h:holds.append(dict(kind='partial_peer',id=i,peer=int(j),hits=h))
                if tests>25_000_000:raise RuntimeError('R586 physical source bound held; no partial qualification')
            z=dict(variant=var,actual_fraction=f,actual_needle_states=len(cand),actual_basal_root_ring_exact=True,actual_min_double_area_m2=minimum,actual_strict_contact_holds=holds,actual_narrow_candidates_cumulative=tests,actual_source_geometry_sha256=H(np.concatenate([a['vertices']for a in cand]).astype('<f8').tobytes()));results.append(z);(out/f'variant-{var}-fraction-{f}.json').write_bytes(raw(z));print('variant',var,'fraction',f,'actual states',len(cand),'holds',len(holds),'narrow',tests,flush=True)
    q=dict(scope='Actual R584 successor needle early/mid/late growth, fixed four-point living root and independent realistic elongation/radius source. Exact local mature wood, original and possible concurrent new needle contacts at sampled stages only. Full external/wind/native/art held.',actual_old_source_sha256=H(a),actual_renewal_source_sha256=H(r),actual_full_needle_source_sha256=H(b),actual_total_needle_states=sum(z['actual_needle_states']for z in results),actual_sampled_results=results,original_full_donor_unchanged=True)
    (out/'spruce-actual-new-needle-elongation-r586-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_sampled_results'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('original','renew','fullsource','fullproof','out')];a=p.parse_args();main(a.original,a.renew,a.fullsource,a.fullproof,a.out)
