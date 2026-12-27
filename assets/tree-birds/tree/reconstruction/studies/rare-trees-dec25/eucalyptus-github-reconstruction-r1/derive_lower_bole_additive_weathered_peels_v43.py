"""V43 additional mature lower-bole longitudinal paper cohorts from actual
published E5 source tissue islands. Preserve all original 48 sheets and two
phase atlases. Physical closed double skins with attached inner footprint,
free-margin neutral arc and source clearance on actual V42 mature triangles.
Source geometry only; no native or visual claim."""
import argparse,collections,hashlib,json,math,random,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'))
import bark_field_e5 as BF
from bark_field_e3 import sample_mesh
from physical_peel_on_replayed_e5 import unit,smooth
from verify_combined_mature_roll_root_source import tree
from close_inherited_paper_skin_clearance import screen,triangles
N,W=41,11;M=N*W;TAU=2*math.pi
def H(x):return hashlib.sha256(x).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def seed_structure(R):
    rng=random.Random(61052);old=[]
    for j in range(max(4,int(R[-1]['s']/.66))):
        s=R[-1]['s']*(j+.40)/max(4,int(R[-1]['s']/.66))
        for k in range(5):old.append(dict(s=s+rng.uniform(-.25,.25),theta=(k*TAU/5+j*1.17+rng.uniform(-.55,.55))%TAU,length=rng.uniform(.65,2.65),width=rng.uniform(.23,.60),phase=rng.random()))
    return BF.seed_plan(R[-1]['s'],old)
def topology():
    faces=[]
    for j in range(N-1):
        for k in range(W-1):
            i=j*W+k;q=(i,i+1,i+W+1,i+W);faces.extend((q[::-1],tuple(x+M for x in q)))
    rim=list(range(W))+[j*W+W-1 for j in range(1,N)]+[(N-1)*W+k for k in range(W-2,-1,-1)]+[j*W for j in range(N-2,0,-1)]
    for i,j in zip(rim,rim[1:]+rim[:1]):faces.append((i,j,j+M,i+M))
    e=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(x==2 for x in e.values())
    return faces
F=topology()
def patch(B,V,z):
    R=B['rings'];side=-1 if z['patch_id']%2==0 else 1;pts=np.empty((N,W,3));normal=pts.copy();thin=pts.copy();own=np.zeros((N,W),dtype=np.int32);lip=np.zeros((N,W))
    for j,q in enumerate(np.linspace(0,1,N)):
        s=z['s']+(q-.5)*z['length'];mid,l,r=BF.sheet_border(z,q)
        for k,f in enumerate(np.linspace(-1,1,W)):
            theta=float(mid+f*(l if f<0 else r));p,d,n,i=sample_mesh(R,V,64,s,theta);p,d,n=map(np.array,(p,d,n));clear=.0024+.0011*math.sin(j*.71+z['patch_id'])**2
            pts[j,k]=p+d+n*clear;normal[j,k]=n;thin[j,k]=p+d*.018+n*.0002;own[j,k]=i
        # True free margin on one side; inner 50% follows host exactly.
    sign=side;Q=pts[:,::sign];Qn=normal[:,::sign];curl=Q.copy();Cn=Qn.copy();hinge=5
    for j,q in enumerate(np.linspace(0,1,N)):
        end=float(smooth((q-.045)/.135)*smooth((.98-q)/.16));amp=(2.18+.45*math.sin(z['patch_id']*.71)+.31*math.sin(q*11.+z['patch_id']))*end
        if amp<1e-5:continue
        A=Q[j,hinge];t=unit(Q[min(j+1,N-1),hinge]-Q[max(0,j-1),hinge]);d=unit(Q[j,-1]-A);d=unit(d-(d@t)*t);nr=unit(Qn[j,hinge]-(Qn[j,hinge]@t)*t-(Qn[j,hinge]@d)*d)
        lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[j,hinge:],axis=0),axis=1))];L=lengths[-1]
        if L<.010:continue
        radius=L/amp
        for k,x in enumerate(lengths[1:],hinge+1):
            angle=x/radius;new=A+radius*(d*math.sin(angle)+nr*(1-math.cos(angle)));curl[j,k]=Q[j,k]*(1-end)+new*end;Cn[j,k]=unit(Qn[j,k]*(1-end)+(nr*math.cos(angle)-d*math.sin(angle))*end);lip[j,k if sign==1 else W-1-k]=end*(x/L)**1.5
    curl=curl[:,::sign];Cn=Cn[:,::sign];thick=.00072
    def skin(p,n,m):return np.concatenate(((p-n*.5*m).reshape(M,3),(p+n*.5*m).reshape(M,3)),axis=0)
    full=skin(pts,normal,thick);roll=skin(curl,Cn,thick);early=skin(thin,normal,thick*.018)
    return dict(patch_id=z['patch_id'],phase=z['phase'],full=full.tolist(),thin=early.tolist(),curl=roll.tolist(),faces=F,owner=np.tile(own.reshape(-1),2).tolist(),lip=np.tile(lip.reshape(-1),2).tolist(),actual_island_seed_id=z['source_id'])
def main(cache,adult,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();p=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==p['actual_cache_sha256'];B=json.loads(raw)['blueprint'];a=json.loads((adult/'source-proof.json').read_bytes());rb=(adult/'new-adult-bole-root-target.f32').read_bytes();assert H(rb)==a['actual_new_taper_sha256'] and a['actual_candidate_ready']
    V=np.frombuffer(rb,'<f4').reshape(-1,3).astype('f8');T,n,tr=tree(B,V);seeds,old=seed_structure(B['rings'])
    assert len(old)==48 and [(x['patch_id'],x['phase'])for x in old]==[(x['patch_id'],x['phase'])for x in B['ribbons']]
    c=[s for s in seeds if s['tier']==0 and .65<s['s']<6.2 and s['length']>.32 and s['width']>.145]
    # Actual source atlas island IDs at centers; not camera-specific placement,
    # equal azimuth sectors and lower-bole height bands each obtain candidates.
    labels,phase,_,_,_=BF.classify(np.array([x['s']for x in c]),np.array([x['theta']for x in c]),seeds,old)
    C=[x for x,l,p0 in zip(c,labels,phase)if x['id']==int(l) and abs(x['phase']-float(p0))<1e-12]
    selected=[];held=[];chosen=[]
    def score(x):return (int(sum(1 for y in chosen if int(y['s']/.85)==int(x['s']/.85) and int(y['theta']/(TAU/6))==int(x['theta']/(TAU/6)))),(x['id']*593)%1723)
    # Spread mature patch cohorts locally without overlapping any protected
    # true E5 old sheet footprint, plus conservative angular and axial margin.
    while C and len(selected)<30:
        C.sort(key=score);s=C.pop(0);z=dict(s,source_id=s['id'],patch_id=100000+s['id'],length=min(.82,s['length']*.85),width=min(.30,s['width']*.78),sway=.038+.03*math.sin(s['id']*.19))
        if z['s']-z['length']/2<.58:continue
        for scale in (1.,.82,.66):
            zz=dict(z,width=z['width']*scale)
            if any(BF.overlap(dict(zz,width=zz['width']+.075,length=zz['length']+.06),x)for x in old+chosen):continue
            # The actual smooth phase island must support majority of skin
            # core around source center, not an arbitrary new color region.
            ss,tt=np.meshgrid(np.linspace(zz['s']-.37*zz['length'],zz['s']+.37*zz['length'],9),np.linspace(zz['theta']-.55*zz['width'],zz['theta']+.55*zz['width'],7))
            la,_,_,_,_=BF.classify(ss,tt,seeds,old);coverage=float(np.mean(la==s['id']))
            if coverage<.54:continue
            row=patch(B,V,zz);F0=np.array(row['full']);F1=np.array(row['curl']);tri=triangles(row);d=np.zeros((M,3))
            _,_,w,violations=screen(F0,F1,tri,T,n,tr,d)
            for iteration in range(5):
                push,Nm,w,violations=screen(F0,F1,tri,T,n,tr,d)
                if violations==0:break
                d+=Nm*np.minimum(push[:,None]*1.12,.0018)
                v=np.linalg.norm(d,axis=1);d*=np.minimum(1.,.0038/np.maximum(v,1e-12))[:,None]
            _,_,w,violations=screen(F0,F1,tri,T,n,tr,d)
            dis=float(np.max(np.linalg.norm(F1-F0,axis=1)))
            if violations or dis<.014 or min(x['actual_projected_witness_count']/x['actual_all_sample_count'] for x in w)<.95:
                held.append(dict(source_id=s['id'],witness_violations=violations,max_curl_displacement_m=dis));continue
            dd=np.concatenate((d,d));row['full']=(F0+dd).astype('<f4').tolist();row['curl']=(F1+dd).astype('<f4').tolist();row['thin']=np.array(row['thin']).astype('<f4').tolist();row['source_island_coverage']=coverage
            selected.append(row);chosen.append(zz);print('actual accepted new peel',s['id'],len(selected),dis,flush=True);break
    assert len(selected)>=12
    out.mkdir(mode=0o700);b=J(selected);(out/'new-actual-peel-source.json').write_bytes(b);q=dict(scope='New source-only real attached weathered lower-bole longitudinal peel cohorts, actual E5 phase island and projected V42 mature surface five curl fractions; no native, chronological Hook/optic acceptance. Original 48 geometry, source phase atlas and old source unchanged.',actual_source_cache_sha256=H(raw),actual_adult_bole_source_sha256=H((adult/'source-proof.json').read_bytes()),actual_original_physical_sheet_count=48,actual_new_physical_sheet_count=len(selected),actual_new_geometry_sha256=H(b),actual_new_geometry_bytes=len(b),actual_held_candidates=held,actual_all_new_sample_clearance_zero=True,actual_candidate_ready=True,actual_new_source_sheet_rows=[dict(patch_id=x['patch_id'],source_island_id=x['actual_island_seed_id'],offset_clock_days=x['phase']*365,actual_source_island_coverage=x['source_island_coverage'],actual_max_free_margin_curl_m=float(np.max(np.linalg.norm(np.array(x['curl'])-np.array(x['full']),axis=1))))for x in selected])
    (out/'source-proof.json').write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_held_candidates','actual_new_source_sheet_rows')},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('adult',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.cache,a.adult,a.out)
