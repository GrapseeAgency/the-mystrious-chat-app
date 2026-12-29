"""Independent exact V7441 written result readback; prior final JSON receipt
shadowed local raw variable, actual written result preserved. Reconstruct only
the twelve changed actual physical sampled donor states from exact emitted
source amplitudes/hash, independently check full local mature wood + all
possible concurrent full/partial peers. No old search rerun or native claim.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(woodsource,leafsource,held,actual,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third'),str(Path(__file__).resolve().parent)]
    from eucalyptus_actual_successor_unfolding_v744 import partial
    from eucalyptus_actual_unfolding_opposed_pair_correction_v7441 import twist
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    wb=woodsource.read_bytes();lb=leafsource.read_bytes();hb=held.read_bytes();ab=actual.read_bytes();assert H(wb)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e'and H(lb)=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94'and H(hb)=='4cbad1daf6b03334a6deb87b4904d4fce3caabc6ded4002c0072689cbdbe023b'and H(ab)=='23b12749fe98096b085219901c6bfa8d216e90b7f328cb23ea9b504002d891dc';W=json.loads(wb);L=json.loads(lb);H0=json.loads(hb);A=json.loads(ab);assert len(A)==12
    report=[];tests=0
    def peer(a,b):
        n=0;hits=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v])
                if np.any(z):hits.append([d,int(z.sum())])
        return n,hits
    for var in (0,1):
        rows=L['templates'][var];full=[mesh(np.asarray(x['vertices'],'f8'),[tuple(f)for f in x['faces']])for x in rows];lo=np.asarray([x['lo']for x in full]);hi=np.asarray([x['hi']for x in full]);g=np.asarray([x['generation']for x in rows]);WV=[];WF=[];owners=[];off=0
        for w in W['templates'][var]:
            v=np.asarray(w['ring_vertices'],'f8');f=faces_for_rings(len(v)//6);WV.extend(v.tolist());WF.extend(tuple(k+off for k in q)for q in f);owners.extend([w['wood_id']]*len(f));off+=len(v)
        wood=mesh(np.asarray(WV),WF);owners=np.asarray(owners)
        for f in (.25,.5,.75):
            candidates={};group=[r for r in A if r['variant']==var and r['actual_fraction']==f];assert len(group)==2
            src=[mesh(partial(x['vertices'],f),x['faces'])for x in full];prior=next(x for x in H0['actual_source_results']if x['variant']==var and x['actual_fraction']==f);assert H(np.concatenate([x['vertices']for x in src]).astype('<f8').tobytes())==prior['actual_candidate_geometry_sha256'];pl=np.asarray([x['lo']for x in src]);ph=np.asarray([x['hi']for x in src])
            for r in group:
                i=r['actual_source_actor_id'];v=twist(src[i]['vertices'],f,r['actual_pair_torsion_amplitude_deg']);assert H(v.astype('<f8').tobytes())==r['actual_source_geometry_sha256']and np.array_equal(v[:12],full[i]['vertices'][:12]);candidates[i]=mesh(v,full[i]['faces'])
            for i,a in candidates.items():
                count0=tests
                for d in (0,1):
                    X=a['Q'][d];Y=wood['Q'][d];u,v=query(X,Y);tests+=len(u);mine=owners[Y['face'][v]]==rows[i]['host_stem'];allowed=np.isin(X['face'][u],list(range(12))+[156]);k=~(mine&allowed);u=u[k];v=v[k];assert not len(u)or not np.any(tri_hits(X['T'][u],Y['T'][v]))
                    u,v=query(X,X);k=u<v;u=u[k];v=v[k];T=X['T'];k=~np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];tests+=len(u);assert not len(u)or not np.any(tri_hits(T[u],T[v]))
                for j in np.flatnonzero((np.abs(g-g[i])<=3)&(np.arange(len(full))!=i)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1)):
                    n,h=peer(a,full[j]);tests+=n;assert not h
                for j in np.flatnonzero((np.abs(g-g[i])<=3)&np.all(ph>=a['lo'],axis=1)&np.all(pl<=a['hi'],axis=1)):
                    if j in candidates:continue
                    n,h=peer(a,src[j]);tests+=n;assert not h
                for j,b in candidates.items():
                    if j<=i:continue
                    n,h=peer(a,b);tests+=n;assert not h
                report.append(dict(variant=var,actual_fraction=f,actual_source_actor=i,actual_written_geometry_sha256=H(a['vertices'].astype('<f8').tobytes()),actual_root_exact=True,actual_narrow_candidates=tests-count0,actual_wood_self_and_peers_zero=True))
            print('variant',var,'fraction',f,'exact written pair clear',flush=True)
    assert len(report)==12;out.mkdir(exist_ok=False);q=dict(scope='Actual independent V7441 written-source readback exact twelve changed partial leaf states on literal fixed root. All full mature donors unchanged; V744 three specific prior holds resolved in sampled local stages (not full external/continuous/native/art). Prior final receipt serializer hold retained, no rerun original posture search.',actual_prior_V7441_written_source_sha256=H(ab),actual_prior_V744_proof_sha256=H(hb),actual_checked_modified_states=len(report),actual_independent_narrow_candidates=tests,all_three_prior_local_sample_holds_resolved=True,actual_reports=report,prior_full_external_V733_held=True)
    (out/'eucalyptus-v7442-exact-written-partial-leaf-readback-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_reports'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('woodsource','leafsource','held','actual','out')];a=p.parse_args();main(a.woodsource,a.leafsource,a.held,a.actual,a.out)
