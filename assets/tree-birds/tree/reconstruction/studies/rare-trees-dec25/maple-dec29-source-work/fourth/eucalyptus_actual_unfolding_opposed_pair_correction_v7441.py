"""Distinct physical partial leaf posture correction on exact V744 three
held stage pairs. Root-ring exact, full mature donor exact; paired natural
petiole torsion only during unfolding. Recheck changed pairs vs full wood,
all possible concurrent full/partial donors and each other. Prior held
witnesses preserved, no full source rerun or new native claim.
"""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def twist(v,f,amplitude):
    q=v.reshape(14,12,3).copy();root=q[0].mean(0);axis=unit(q[1].mean(0)-root);angle=math.radians(amplitude)*math.sin(math.pi*f)**2
    for i,w in enumerate((0.,.35,.75,*([1.]*11))):
        if i==0:continue
        t=angle*w;x=q[i]-root;q[i]=root+x*math.cos(t)+np.cross(axis,x)*math.sin(t)+axis*(x@axis)[:,None]*(1-math.cos(t))
    assert np.array_equal(q[0],v[:12]);return q.reshape(-1,3)
def main(woodsource,leafsource,holding,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third'),str(Path(__file__).resolve().parent)]
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from eucalyptus_actual_successor_unfolding_v744 import partial
    wb=woodsource.read_bytes();lb=leafsource.read_bytes();h=holding.read_bytes();assert H(wb)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e'and H(lb)=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94'and H(h)=='4cbad1daf6b03334a6deb87b4904d4fce3caabc6ded4002c0072689cbdbe023b';W=json.loads(wb);L=json.loads(lb);P=json.loads(h);assert sum(len(r['actual_contacts'])for r in P['actual_source_results'])==3
    out.mkdir(exist_ok=False);results=[];data=[]
    for var in (0,1):
        ww=W['templates'][var];rows=L['templates'][var];VV=[];FF=[];owners=[];off=0
        for r in ww:
            v=np.asarray(r['ring_vertices'],'f8');f=faces_for_rings(len(v)//6);VV.extend(v.tolist());FF.extend(tuple(i+off for i in z)for z in f);owners.extend([r['wood_id']]*len(f));off+=len(v)
        wood=mesh(np.asarray(VV),FF);owners=np.asarray(owners);full=[mesh(np.asarray(x['vertices'],'f8'),[tuple(f)for f in x['faces']])for x in rows];g=np.asarray([x['generation']for x in rows]);lo=np.asarray([r['lo']for r in full]);hi=np.asarray([r['hi']for r in full]);P0={}
        for f in (.25,.5,.75):
            q=[mesh(partial(r['vertices'],f),r['faces'])for r in full];old=next(x for x in P['actual_source_results']if x['variant']==var and x['actual_fraction']==f);assert H(np.concatenate([x['vertices']for x in q]).astype('<f8').tobytes())==old['actual_candidate_geometry_sha256'];P0[f]=(q,np.asarray([x['lo']for x in q]),np.asarray([x['hi']for x in q]))
        tests=0;attempts=[];winner=None
        def peer(a,b):
            n=0;rr=[]
            for d in (0,1):
                X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
                if len(u):
                    z=tri_hits(X['T'][u],Y['T'][v])
                    if np.any(z):rr.append([d,int(z.sum())])
            return n,rr
        def check(a,i,f,skip):
            nonlocal tests
            for d in (0,1):
                X=a['Q'][d];Y=wood['Q'][d];u,v=query(X,Y);tests+=len(u);mine=owners[Y['face'][v]]==rows[i]['host_stem'];allowed=np.isin(X['face'][u],list(range(12))+[156]);k=~(mine&allowed);u=u[k];v=v[k]
                if len(u)and np.any(tri_hits(X['T'][u],Y['T'][v])):return ['wood',d]
                u,v=query(X,X);k=u<v;u=u[k];v=v[k];T=X['T'];k=~np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];tests+=len(u)
                if len(u)and np.any(tri_hits(T[u],T[v])):return ['self',d]
            ids=np.flatnonzero((np.abs(g-g[i])<=3)&(np.arange(len(full))!=i)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1))
            for j in ids:
                n,h=peer(a,full[j]);tests+=n
                if h:return ['full',int(j),h]
            cand,l,h=P0[f];ids=np.flatnonzero((np.abs(g-g[i])<=3)&np.all(h>=a['lo'],axis=1)&np.all(l<=a['hi'],axis=1))
            for j in ids:
                if j in skip:continue
                n,z=peer(a,cand[j]);tests+=n
                if z:return ['partial',int(j),z]
            return []
        for pair in ((620,621),(816,817))if var==0 else ((820,821),):
            assert rows[pair[0]]['host_stem']==rows[pair[1]]['host_stem'] and rows[pair[0]]['node']==rows[pair[1]]['node'] and rows[pair[0]]['generation']==rows[pair[1]]['generation']
            for amp in (8.,-8.,16.,-16.,24.,-24.,32.,-32.):
                fail=[];q0=[]
                for f in (.25,.5,.75):
                    q=[]
                    for i in pair:
                        v=twist(P0[f][0][i]['vertices'],f,amp);a=mesh(v,full[i]['faces']);assert np.array_equal(v[:12],full[i]['vertices'][:12]);h=check(a,i,f,set(pair))
                        if h:fail=[f,i,h];break
                        q.append(a)
                    if len(q)!=2:break
                    n,h=peer(q[0],q[1]);tests+=n
                    if h:fail=[f,'opposite',h];break
                    q0.append(q)
                if not fail and len(q0)==3:winner=(pair,amp,q0);break
                attempts.append(dict(pair=list(pair),amplitude=amp,hold=fail))
            if winner:break
        if winner:
            pair,amp,q=winner
            for f,ms in zip((.25,.5,.75),q):
                for i,a in zip(pair,ms):data.append(dict(variant=var,actual_fraction=f,actual_source_actor_id=i,actual_pair_torsion_amplitude_deg=amp,actual_source_geometry_sha256=H(a['vertices'].astype('<f8').tobytes()),actual_basal_ring_exact=True))
            result=dict(variant=var,actual_pair=list(pair),actual_amplitude=amp,all_three_modified_stage_clear=True,actual_narrow_candidates=tests,prior_held_rows_preserved=True,attempts=attempts)
        else:result=dict(variant=var,all_three_modified_stage_clear=False,actual_narrow_candidates=tests,prior_held_rows_preserved=True,attempts=attempts)
        results.append(result);print(result,flush=True)
    b=raw(data);(out/'eucalyptus-actual-unfolding-opposed-pair-v7441-source.json').write_bytes(b);q=dict(scope='Actual V744 three local stage holds corrected by paired interim petiole torsion if admitted. Same original basal rings and full donors untouched, changed body exact strict local wood/self/full partial peers sampled. No external/wind/full lifecycle/native/optical acceptance.',actual_prior_V744_proof_sha256=H(h),actual_source_sha256=H(b),actual_results=results,all_prior_stage_hold_targets_clear=all(x['all_three_modified_stage_clear']for x in results),prior_full_donors_exact=True,prior_V733_external_held=True)
    (out/'eucalyptus-actual-unfolding-opposed-pair-v7441-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('woodsource','leafsource','holding','out')];a=p.parse_args();main(a.woodsource,a.leafsource,a.holding,a.out)
