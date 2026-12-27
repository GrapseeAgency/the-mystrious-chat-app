"""Actual V43 new sheet source independent age and intersheet separation.
Recover exact thin host ring sampling from the existing source layout,
check true mature and age-22+ combined geometry. No old sheet/source changes.
No native Hook or optical acceptance."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'))
import bark_field_e5 as BF
from bark_field_e3 import sample_mesh
from derive_lower_bole_additive_weathered_peels_v43 import seed_structure,patch,N,W,M
from close_inherited_paper_skin_clearance import screen,triangles
from verify_combined_mature_roll_root_source import tree
def H(x):return hashlib.sha256(x).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def check_triangle_edges(P,Q):
    out=np.zeros(len(P),bool);q0,q1,q2=Q[:,0],Q[:,1],Q[:,2];e1=q1-q0;e2=q2-q0
    for k in range(3):
        a=P[:,k];d=P[:,(k+1)%3]-a;h=np.cross(d,e2);det=np.sum(e1*h,axis=1);ok=np.abs(det)>1e-15;inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=a-q0;u=np.sum(s*h,axis=1)*inv;r=np.cross(s,e1);v=np.sum(d*r,axis=1)*inv;t=np.sum(e2*r,axis=1)*inv
        out|=ok&(u>1e-9)&(v>1e-9)&(u+v<1-1e-9)&(t>1e-9)&(t<1-1e-9)
    return out
def crosses(P,Q):
    c=P.mean(1);r=np.linalg.norm(P-c[:,None],axis=2).max(1);d=Q.mean(1);s=np.linalg.norm(Q-d[:,None],axis=2).max(1);tree=cKDTree(d);bb0=P.min(1);bb1=P.max(1);dd0=Q.min(1);dd1=Q.max(1)
    I=[];J=[]
    for i,js in enumerate(tree.query_ball_point(c,r+s.max())):
        for j in js:I.append(i);J.append(j)
    if not I:return 0,0
    I=np.array(I);J=np.array(J);keep=np.linalg.norm(c[I]-d[J],axis=1)<=r[I]+s[J];keep&=np.all(bb1[I]>=dd0[J],axis=1)&np.all(dd1[J]>=bb0[I],axis=1);I=I[keep];J=J[keep]
    p=P[I];q=Q[J]
    return len(I),int((check_triangle_edges(p,q)|check_triangle_edges(q,p)).sum())
def exact_thin(B,zz):
    R=B['rings'];coords=[];normal=[]
    for j,q in enumerate(np.linspace(0,1,N)):
        s=zz['s']+(q-.5)*zz['length'];mid,l,r=BF.sheet_border(zz,q)
        for k,f in enumerate(np.linspace(-1,1,W)):
            theta=float(mid+f*(l if f<0 else r));p,d,n,_=sample_mesh(R,B['thin'],64,s,theta);p,d,n=map(np.array,(p,d,n));coords.append(p+d+n*.00006);normal.append(n)
    p=np.asarray(coords);n=np.asarray(normal);m=.00072*.018
    return np.concatenate((p-n*.5*m,p+n*.5*m)).astype('<f4')
def main(cache,adult,peel,oldclear,addition,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();c=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==c['actual_cache_sha256'];B=json.loads(raw)['blueprint']
    ar=json.loads((adult/'source-proof.json').read_bytes());a=(adult/'new-adult-bole-root-target.f32').read_bytes();assert H(a)==ar['actual_new_taper_sha256'];V=np.frombuffer(a,'<f4').reshape(-1,3).astype('f8');thin=np.asarray(B['thin'],'f8')
    p=json.loads((peel/'source-proof.json').read_bytes());r=(peel/'new-curl-pose.f32').read_bytes();assert H(r)==p['actual_new_pose_sha256'];roll=np.frombuffer(r,'<f4').reshape(48,2*M,3).astype('f8')
    q=json.loads((oldclear/'source-proof.json').read_bytes());d=(oldclear/'paired-host-normal-correction.f32').read_bytes();assert H(d)==q['actual_paired_correction_sha256'];d=np.frombuffer(d,'<f4').reshape(48,M,3).astype('f8');dd=np.concatenate((d,d),axis=1)
    p0=json.loads((addition/'source-proof.json').read_bytes());rr=(addition/'new-actual-peel-source.json').read_bytes();assert H(rr)==p0['actual_new_geometry_sha256'];rows=json.loads(rr);seeds,_=seed_structure(B['rings']);by={x['id']:x for x in seeds}
    old=[(np.asarray(x['full'])+dd[i],roll[i]+dd[i],triangles(x),x['patch_id'])for i,x in enumerate(B['ribbons'])]
    accepted=[];holds=[];proof=[]
    age_trees={}
    for age in (22.,24.75,27.5):
        g=age/27.5*(.60+.40*age/27.5);age_trees[age]=(g,*tree(B,thin+(V-thin)*g))
    for row in rows:
        s=by[row['actual_island_seed_id']];z=dict(s,source_id=s['id'],patch_id=100000+s['id'],length=min(.82,s['length']*.85),width=min(.30,s['width']*.78),sway=.038+.03*math.sin(s['id']*.19))
        f=np.array(row['full'],'f8');k=np.array(row['curl'],'f8');tri=triangles(row)
        guesses=[]
        for scale in (1.,.82,.66):
            zz=dict(z,width=z['width']*scale);bb=patch(B,V,zz);dist=float(np.max(np.linalg.norm(np.asarray(bb['full'])-f,axis=1)));guesses.append((dist,zz))
        delta,zz=min(guesses,key=lambda x:x[0]);assert delta<.00381,(row['patch_id'],delta)
        y=exact_thin(B,zz).astype('f8');verification=[];safe=True
        # Mature-only age cohort: at age22+ root and late adult gains have
        # settled, actual source body = old slim key + radial gain*(adult-slim).
        for age in (22.,24.75,27.5):
            g,T,Nm,tt=age_trees[age];f0=y+(f-y)*g;k0=f0+(k-f)*g;_,_,metrics,violations=screen(f0,k0,tri,T,Nm,tt,np.zeros((M,3)))
            verification.append(dict(age=age,violations=violations,actual_metrics=metrics));safe&=violations==0
        # All possible curl envelopes, old and accepted new. Strict crossing
        # screen on both triangle diagonals at 5x5 physical curl witnesses.
        tests=0;hit=0;near=[];bounds=np.concatenate((f,k));mn=bounds.min(0);mx=bounds.max(0)
        for g,h,F,ID in old+[(np.array(x['full']),np.array(x['curl']),triangles(x),x['patch_id'])for x in accepted]:
            z0=np.concatenate((g,h));lo=z0.min(0);hi=z0.max(0)
            if np.any(mx<lo)or np.any(hi<mn):continue
            near.append(ID)
            for w in (0.,.25,.5,.75,1.):
                X=(f+(k-f)*w)[tri]
                for v in (0.,.25,.5,.75,1.):
                    Y=(g+(h-g)*v)[F];n,vi=crosses(X,Y);tests+=n;hit+=vi
        safe&=hit==0
        rec=dict(patch_id=row['patch_id'],actual_source_layout_recovery_max_shift=delta,actual_age_projection_rows=verification,actual_mature_envelope_neighbor_ids=near,actual_strict_triangle_pairs=tests,actual_strict_triangle_crossings=hit,actual_candidate_ready=bool(safe))
        if safe:
            row=dict(row,thin=y.astype('<f4').tolist(),release_age=22.,source_layout=zz);accepted.append(row)
        else:holds.append(rec)
        proof.append(rec);print('actual age/layer gate',row['patch_id'],safe,[v['violations']for v in verification],hit,flush=True)
    out.mkdir(mode=0o700)
    b=J(accepted);(out/'new-accepted-peel-source.json').write_bytes(b)
    rec=dict(scope='Independent actual V43 additional sheets: exact original slim host sampled on every vertex, mature/new source and age22/24.75/27.5 actual source host projection, intersheet five curl range samples. No native Hook/optic acceptance.',actual_parent_new_source_receipt_sha256=H((addition/'source-proof.json').read_bytes()),actual_new_source_cache_sha256=H(b),actual_new_source_cache_bytes=len(b),actual_tested_candidate_count=len(rows),actual_accepted_sheet_count=len(accepted),actual_held_sheet_count=len(holds),actual_candidate_ready=len(accepted)>=12,actual_source_rows=proof)
    (out/'source-proof.json').write_bytes(J(rec));print(json.dumps({k:v for k,v in rec.items()if k!='actual_source_rows'},indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('adult',type=Path);a.add_argument('peel',type=Path);a.add_argument('oldclear',type=Path);a.add_argument('addition',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.cache,q.adult,q.peel,q.oldclear,q.addition,q.out)
