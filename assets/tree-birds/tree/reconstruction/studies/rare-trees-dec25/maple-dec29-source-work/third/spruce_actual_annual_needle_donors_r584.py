"""R584 physical new annual Picea needles at R583 true living root nodes.
Rigid actual same-stem R579 original four-angled donor shape/length/radius,
no scaled ellipsoid/old node reuse. Local actual wood, old first concurrent
needles, and possible concurrent new cohorts checked. Wider/native/art held.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def rotation(a,b,x):
    a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
    if s<1e-12:assert c>0;return x.copy()
    u=v/s;return x*c+np.cross(u,x)*s+u*(x@u)[:,None]*(1-c)

def main(old,renew,proof,out):
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent));from spruce_actual_linked_needle_surface_r577 import tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query,overlap
    b=old.read_bytes();r=renew.read_bytes();p=json.loads(proof.read_bytes());assert H(b)=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b'and H(r)==p['actual_source_sha256']=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef';assert all(not x['actual_root_orientation_holds']and not x['actual_new_wood_cross_holds']and not x['actual_new_wood_self_holds']for x in p['templates']);D=json.loads(b);R=json.loads(r);templates=[];proofs=[]
    for var in (0,1):
        oldrows=D['templates'][var]['donors'];newrows=R['templates'][var];oldmesh=[mesh(np.asarray(x['vertices'],'f8'),[tuple(f)for f in x['faces']])for x in oldrows];oldlo=np.asarray([x['lo']for x in oldmesh]);oldhi=np.asarray([x['hi']for x in oldmesh]);W=[];F=[];owners=[];off=0
        for h in newrows:
            v=np.asarray(h['wood_vertices'],'f8');f=faces_for_rings(len(v)//6);W.extend(v.tolist());F.extend(tuple(k+off for k in q)for q in f);owners.extend([h['wood_id']]*len(f));off+=len(v)
        wood=mesh(np.asarray(W),F);owners=np.asarray(owners);rows=[];cand=[];tests=0;wh=[];oph=[];ph=[];maxerr=0.
        for h in newrows:
            v=np.asarray(h['wood_vertices'],'f8').reshape(-1,6,3)
            for z in h['new_needle_roots']:
                i=z['original_same_stem_needle_donor_id'];o=oldrows[i];assert o['host']==h['wood_id'];p0=np.asarray(o['vertices'],'f8');center=p0.reshape(4,4,3).mean(1);assert len(p0)==16;axis=unit(center[1]-center[0]);root=np.asarray(z['seat']);n=np.asarray(z['normal']);d=np.asarray(z['direction']);j=z['root_ring'];f=z['edge_fraction'];rr=v[j]*(1-f)+v[j+1]*f;rc=rr.mean(0);radius=np.linalg.norm(root-rc);seat=root-n*min(.000035,.06*radius);V=seat+rotation(axis,d,p0-center[0]);F=[tuple(x)for x in o['faces']];M=mesh(V,F);err=float(np.max(np.abs(np.linalg.norm(p0[:,None,:]-p0[None,:,:],axis=2)-np.linalg.norm(V[:,None,:]-V[None,:,:],axis=2))));assert err<1e-12;maxerr=max(maxerr,err);idx=len(rows);rows.append(dict(id=idx,host_stem=h['wood_id'],generation=z['generation'],node_serial=z['node_serial'],original_donor=i,root_edge=z['seat'],physical_needle_root=seat.tolist(),original_length=o['length'],original_radius=o['radius'],vertices=V.tolist(),faces=F));cand.append(M)
                rr=[]
                for diag in (0,1):
                    X=M['Q'][diag];Y=wood['Q'][diag];a,b=query(X,Y);tests+=len(a);my=owners[Y['face'][b]]==h['wood_id'];allowed=np.isin(X['face'][a],[0,1,2,3,13]);go=~(my&allowed);a=a[go];b=b[go]
                    if len(a):
                        hit=tri_hits(X['T'][a],Y['T'][b]);
                        if np.any(hit):rr.append([diag,int(hit.sum())])
                if rr:wh.append([idx,rr])
                # Old original needle cohorts may still be physically present
                # up to8.1 y in the established model. Conservative gen0..8.
                if z['generation']<=8:
                    ids=np.flatnonzero(np.all(oldhi>=M['lo'],axis=1)&np.all(oldlo<=M['hi'],axis=1))
                    for i0 in ids:
                        Q=oldmesh[i0];rr=[]
                        for diag in (0,1):
                            X=M['Q'][diag];Y=Q['Q'][diag];a,b=query(X,Y);tests+=len(a)
                            if len(a):
                                hit=tri_hits(X['T'][a],Y['T'][b]);
                                if np.any(hit):rr.append([diag,int(hit.sum())])
                        if rr:oph.append([idx,int(i0),rr])
        lo=np.asarray([x['lo']for x in cand]);hi=np.asarray([x['hi']for x in cand]);g=np.asarray([x['generation']for x in rows]);ids0=np.arange(len(cand))
        for i,a in enumerate(cand):
            ids=np.flatnonzero((ids0>i)&(np.abs(g-g[i])<=9)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1))
            for j in ids:
                q=cand[j];rr=[]
                for diag in (0,1):
                    X=a['Q'][diag];Y=q['Q'][diag];u,v=query(X,Y);tests+=len(u)
                    if len(u):
                        hit=tri_hits(X['T'][u],Y['T'][v]);
                        if np.any(hit):rr.append([diag,int(hit.sum())])
                if rr:ph.append([i,int(j),rr])
        templates.append(rows);proofs.append(dict(variant=var,actual_new_needles=len(rows),actual_max_rigid_donor_shape_error_m=maxerr,actual_wood_hold_rows=wh,actual_old_concurrent_peer_hold_rows=oph,actual_new_possible_concurrent_peer_hold_rows=ph,actual_narrow_triangle_candidates=tests,actual_new_geometry_sha256=H(np.concatenate([x['vertices']for x in cand]).astype('<f8').tobytes())));print('variant',var,'new needles',len(rows),'wood holds',len(wh),'old peer',len(oph),'new peer',len(ph),flush=True)
    b=raw(dict(scope='actual new annual needle body source, new local contact holds separately',prior_R583_source_sha256=H(r),templates=templates));out.mkdir(exist_ok=False);(out/'spruce-actual-annual-needle-donors-r584-source.json').write_bytes(b);q=dict(scope='actual R583 annual new source needle bodies from actual R579 rigid same-stem closed donor, all actual local wood and potential concurrent original/new contacts checked; external/native/artist still held.',actual_prior_R583_source_sha256=H(r),actual_new_source_sha256=H(b),actual_new_source_bytes=len(b),templates=proofs,old_R579_and_R580_prior_scope_unchanged=True);(out/'spruce-actual-annual-needle-donors-r584-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='templates'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('old','renew','proof','out')];a=p.parse_args();main(a.old,a.renew,a.proof,a.out)
