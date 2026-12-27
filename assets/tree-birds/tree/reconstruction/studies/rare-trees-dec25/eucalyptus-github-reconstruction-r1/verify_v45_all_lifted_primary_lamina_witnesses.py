"""Independent V45 lifted paper source witness proof. Original conservative
projection excluded far-out curled tips; explicitly check every actual
point via closest real triangle/edge geometry (no camera-targeting, no native).
Keep only candidates with all source witness signed clearance >=−0.2mm."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_v45_broad_primary_weathered_laminae import sample,tris,M
from verify_combined_mature_roll_root_source import tree
def H(x):return hashlib.sha256(x).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def closest(p,T,N,tr):
    # Nearest actual source triangle centroids; exact candidate closest
    # points use plane projection when inside and clamped triangle edges
    # otherwise, so a far lifted margin never disappears from the audit.
    _,ix=tr.query(p,k=40);Q=T[ix];n=N[ix];a,b,c=Q[:,:,0],Q[:,:,1],Q[:,:,2];v=p[:,None,:]-a;d=np.sum(v*n,axis=-1);proj=p[:,None,:]-d[:,:,None]*n
    u=b-a;w=c-a;f=proj-a;uu=np.sum(u*u,axis=-1);uw=np.sum(u*w,axis=-1);ww=np.sum(w*w,axis=-1);fu=np.sum(f*u,axis=-1);fw=np.sum(f*w,axis=-1);den=uu*ww-uw*uw
    x=(ww*fu-uw*fw)/np.maximum(1e-18,den);y=(uu*fw-uw*fu)/np.maximum(1e-18,den);inside=(x>=0)&(y>=0)&(x+y<=1)&(den>1e-18)
    best=np.where(inside,np.abs(d),np.inf);P=proj.copy()
    for aa,bb in ((a,b),(b,c),(c,a)):
        e=bb-aa;f=p[:,None,:]-aa;t=np.clip(np.sum(f*e,axis=-1)/np.maximum(1e-18,np.sum(e*e,axis=-1)),0,1);pp=aa+t[:,:,None]*e;dd=np.linalg.norm(p[:,None,:]-pp,axis=-1);take=dd<best;P=np.where(take[:,:,None],pp,P);best=np.where(take,dd,best)
    sd=np.sum((p[:,None,:]-P)*n,axis=-1);m=best.min(1);near=best<=m[:,None]+.0007;s=np.min(np.where(near,sd,np.inf),axis=1);assert np.isfinite(s).all() and len(s)==len(p);return s,m
def main(cache,adult,new,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();q=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==q['actual_cache_sha256'];B=json.loads(raw)['blueprint'];a=(adult/'new-adult-bole-root-target.f32').read_bytes();p=json.loads((adult/'source-proof.json').read_bytes());assert H(a)==p['actual_new_taper_sha256'];V=np.frombuffer(a,'<f4').reshape(-1,3).astype('f8');thin=np.array(B['thin'])
    p=json.loads((new/'source-proof.json').read_bytes());b=(new/'new-broad-primary-lamina-source.json').read_bytes();assert p['actual_candidate_ready'] and H(b)==p['actual_geometry_sha256'];rows=json.loads(b);age_trees={}
    for age in (22.,24.75,27.5):
        g=age/27.5*(.60+.40*age/27.5);age_trees[age]=(g,*tree(B,thin+(V-thin)*g))
    proof=[];passed=[];held=[]
    for r in rows:
        F=tris(r['faces']);a=np.array(r['full']);b=np.array(r['curl']);y=np.array(r['thin']);w=[];bad=0
        for age,(g,T,n,tr)in age_trees.items():
            A=y+(a-y)*g;C=A+(b-a)*g
            for t in (0.,.25,.5,.75,1.):
                x,_=sample(A+(C-A)*t,F,M);sign,dist=closest(x,T,n,tr);viol=int(np.sum((sign<-.00020)|(dist<.00010)));bad+=viol
                w.append(dict(age=age,curl_fraction=t,actual_all_source_witness_count=len(x),actual_signed_min_clearance=float(sign.min()),actual_min_nearest_source_surface_distance=float(dist.min()),actual_violations=viol))
        record=dict(patch_id=r['patch_id'],actual_source_rows=w,actual_candidate_ready=bad==0)
        proof.append(record)
        if bad:held.append(record)
        else:passed.append(r)
        print('V45 full real triangle witness',r['patch_id'],bad,flush=True)
    out.mkdir(mode=0o700);b=J(passed);(out/'new-accepted-broad-primary-lamina-source.json').write_bytes(b);q=dict(scope='Independent actual all lifted source surface witnesses on actual source triangle/edge closest geometry, 3 ages × 5 curl fractions/each candidate; prior age/interlayer source proof pinned. Native Hook/visual still pending.',actual_prior_source_receipt_sha256=H((new/'source-proof.json').read_bytes()),actual_tested_count=len(rows),actual_accepted_sheet_count=len(passed),actual_held_count=len(held),actual_accepted_geometry_sha256=H(b),actual_accepted_geometry_bytes=len(b),actual_candidate_ready=len(passed)>=12,actual_source_witness_rows=proof)
    (out/'source-proof.json').write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_source_witness_rows'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('cache','adult','new','out')];a=p.parse_args();main(a.cache,a.adult,a.new,a.out)
