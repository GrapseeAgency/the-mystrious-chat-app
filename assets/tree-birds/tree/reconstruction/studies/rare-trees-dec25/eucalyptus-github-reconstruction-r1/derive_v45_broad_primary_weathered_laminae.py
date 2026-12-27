"""V45 broad coherent older primary cortex laminae. Irregular elongated
closed two-layer papery skins on true existing phase islands; real free edge
arc, attached core, some genuine footprint overlaps with old/new sheet edges
only if actual mature curl inter-sheet triangles stay distinct. All original
48+14 paper identities and source phase atlas unchanged. Source only."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'))
import bark_field_e5 as BF
from bark_field_e3 import sample_mesh
from derive_lower_bole_additive_weathered_peels_v43 import seed_structure
from physical_peel_on_replayed_e5 import unit,smooth
from close_inherited_paper_skin_clearance import signed_normal
from verify_combined_mature_roll_root_source import tree
from verify_v43_new_peel_age_and_cross_layer_source import crosses
N,W=23,9;M=N*W;TAU=math.tau
def H(x):return hashlib.sha256(x).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def faces():
    F=[]
    for j in range(N-1):
        for k in range(W-1):
            i=j*W+k;q=(i,i+1,i+W+1,i+W);F.extend((q[::-1],tuple(x+M for x in q)))
    rim=list(range(W))+[j*W+W-1 for j in range(1,N)]+[(N-1)*W+k for k in range(W-2,-1,-1)]+[j*W for j in range(N-2,0,-1)]
    for a,b in zip(rim,rim[1:]+rim[:1]):F.append((a,b,b+M,a+M))
    es=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));assert all(x==2 for x in es.values())
    return F
def tris(F):
    return np.array([x for a,b,c,d in F for x in ((a,b,c),(a,c,d),(a,b,d),(b,c,d))],dtype=np.int32)
F=faces();T=tris(F)
def sample(V,F,m):
    zz=V[F];x=np.concatenate((V,zz.mean(1),.5*(zz[:,0]+zz[:,1]),.5*(zz[:,1]+zz[:,2]),.5*(zz[:,2]+zz[:,0])),axis=0)
    idx=np.concatenate((np.repeat(np.arange(len(V),dtype=np.int32)[:,None],3,axis=1),F,F[:,[0,1,0]],F[:,[1,2,1]],F[:,[2,0,2]]),axis=0)%m;return x,idx
def hostcheck(F0,F1,F,m,TT,nn,tr,delta):
    dist=np.zeros(m);vec=np.zeros((m,3));rows=[];violations=0
    for alpha in (0.,.25,.5,.75,1.):
        p=F0+(F1-F0)*alpha+np.concatenate((delta,delta));x,ix=sample(p,F,m);v,n,active=signed_normal(x,TT,nn,tr)
        bad=active&(v<-.00020);violations+=int(bad.sum());rows.append(dict(curl_fraction=alpha,actual_witness_count=len(x),actual_projected_count=int(active.sum()),actual_min_clearance=float(v[active].min()),actual_violations=int(bad.sum())))
        for j,amt,d in zip(ix[bad],.00012-v[bad],n[bad]):
            for k in set(j):
                if amt>dist[k]:dist[k]=amt;vec[k]=d
    return violations,dist,vec,rows
def geometry(B,V,z,overlap):
    R=B['rings'];side=1 if z['patch_id']%2 else -1;p=np.empty((N,W,3));n=p.copy();thin=p.copy();tn=p.copy();owner=np.empty((N,W),dtype=np.int32);lip=np.zeros((N,W))
    for j,q in enumerate(np.linspace(0,1,N)):
        s=z['s']+(q-.5)*z['length'];mid,l,r=BF.sheet_border(z,q)
        for k,f in enumerate(np.linspace(-1,1,W)):
            theta=float(mid+f*(l if f<0 else r));x,d,v,oid=sample_mesh(R,V,64,s,theta);x,d,v=map(np.array,(x,d,v));x0,d0,n0,_=sample_mesh(R,B['thin'],64,s,theta)
            free=max(0.,side*f)**2*float(smooth(q/.16)*smooth((1-q)/.16));h=.0017+.0005*math.sin(13*q+z['patch_id'])**2+(.0018 if overlap else .0007)*free
            p[j,k]=x+d+v*h;n[j,k]=v;thin[j,k]=np.asarray(x0)+np.asarray(d0)+np.asarray(n0)*.00006;tn[j,k]=n0;owner[j,k]=oid;lip[j,k]=free
    P=p[:,::side];Nn=n[:,::side];roll=P.copy();rn=Nn.copy();hinge=3
    for j,q in enumerate(np.linspace(0,1,N)):
        ramp=float(smooth((q-.035)/.15)*smooth((.97-q)/.18));ang=(2.5+.65*math.sin(z['patch_id']*.83)+.30*math.sin(q*8+z['patch_id']))*ramp
        if ang<1e-5:continue
        anchor=P[j,hinge];axis=unit(P[min(j+1,N-1),hinge]-P[max(j-1,0),hinge]);d=unit(P[j,-1]-anchor);d=unit(d-axis*(axis@d));norm=unit(Nn[j,hinge]-axis*(axis@Nn[j,hinge])-d*(d@Nn[j,hinge]));length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[j,hinge:],axis=0),axis=1))];L=length[-1]
        if L<.006:continue
        rad=L/ang
        for k,x in enumerate(length[1:],hinge+1):
            u=x/rad;z0=anchor+rad*(d*math.sin(u)+norm*(1-math.cos(u)));roll[j,k]=P[j,k]*(1-ramp)+z0*ramp;rn[j,k]=unit(Nn[j,k]*(1-ramp)+(norm*math.cos(u)-d*math.sin(u))*ramp)
    roll=roll[:,::side];rn=rn[:,::side]
    def skin(p,n,w):return np.concatenate(((p-n*.5*w).reshape(M,3),(p+n*.5*w).reshape(M,3)),axis=0)
    return skin(thin,tn,.00056*.018),skin(p,n,.00056),skin(roll,rn,.00056),np.tile(owner.reshape(-1),2),np.tile(lip.reshape(-1),2)
def main(cache,adult,peel,oldclear,prior,secondary,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();c=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==c['actual_cache_sha256'];B=json.loads(raw)['blueprint'];a=(adult/'new-adult-bole-root-target.f32').read_bytes();q=json.loads((adult/'source-proof.json').read_bytes());assert H(a)==q['actual_new_taper_sha256'];V=np.frombuffer(a,'<f4').reshape(-1,3).astype('f8');thin=np.array(B['thin'],'f8')
    p=json.loads((peel/'source-proof.json').read_bytes());b=(peel/'new-curl-pose.f32').read_bytes();assert H(b)==p['actual_new_pose_sha256'];oldcurl=np.frombuffer(b,'<f4').reshape(48,902,3).astype('f8');cc=json.loads((oldclear/'source-proof.json').read_bytes());b=(oldclear/'paired-host-normal-correction.f32').read_bytes();assert H(b)==cc['actual_paired_correction_sha256'];d=np.frombuffer(b,'<f4').reshape(48,451,3).astype('f8');dd=np.concatenate((d,d),axis=1)
    pr=json.loads((prior/'source-proof.json').read_bytes());b=(prior/'new-accepted-peel-source.json').read_bytes();assert H(b)==pr['actual_new_source_cache_sha256'] and pr['actual_accepted_sheet_count']==14;earlier=json.loads(b)
    sc=json.loads((secondary/'source-proof.json').read_bytes());sb=(secondary/'new-accepted-secondary-flake-source.json').read_bytes();assert H(sb)==sc['actual_accepted_geometry_sha256'] and sc['actual_accepted_sheet_count']==35;secondary_rows=json.loads(sb)
    seeds,layouts=seed_structure(B['rings']);layouts+= [x['source_layout']for x in earlier+secondary_rows]
    old=[(np.asarray(x['full'])+dd[i],oldcurl[i]+dd[i],tris(x['faces']),x['patch_id'])for i,x in enumerate(B['ribbons'])]+[(np.array(x['full']),np.array(x['curl']),tris(x['faces']),x['patch_id'])for x in earlier+secondary_rows]
    # Actual source primary/secondary tissue islands, independent angular,
    # height and age-band distribution. No camera-facing source bias.
    c=[x for x in seeds if x['tier']==0 and .65<x['s']<6.5 and x['length']>.40 and x['width']>.16]
    l,ph,_,_,_=BF.classify(np.array([x['s']for x in c]),np.array([x['theta']for x in c]),seeds,layouts[:48]);c=[x for x,y,z in zip(c,l,ph)if int(y)==x['id']and abs(float(z)-x['phase'])<1e-12]
    chosen=[];rows=[];obs=[];T0,n0,tr0=tree(B,V);age_tree={}
    for age in (22.,24.75):
        g=age/27.5*(.60+.40*age/27.5);age_tree[age]=(g,*tree(B,thin+(V-thin)*g))
    def score(x):
        area=(int(x['s']/.75),int(x['theta']/(TAU/8)));phase=int(x['phase']*5)
        return (sum(int((int(y['s']/.75),int(y['theta']/(TAU/8)))==area) for y in chosen),sum(int(y['phase']*5)==phase for y in chosen),-x['length']*x['width'],(x['id']*461)%3631)
    while c and len(rows)<28:
        c.sort(key=score);x=c.pop(0);z=dict(x,source_id=x['id'],patch_id=300000+x['id'],length=min(.98,x['length']*.91),width=x['width']*.90,sway=.027+.020*math.sin(x['id']*.39))
        if z['s']-z['length']/2<.47:continue
        # Actual chosen tissue core; check it is a genuine small phase island.
        ss,tt=np.meshgrid(np.linspace(z['s']-.35*z['length'],z['s']+.35*z['length'],7),np.linspace(z['theta']-.53*z['width'],z['theta']+.53*z['width'],5));ll,_,_,_,_=BF.classify(ss,tt,seeds,layouts[:48]);coverage=float(np.mean(ll==x['id']))
        if coverage<.52:continue
        overlap=[y['patch_id']for y in layouts+chosen if BF.overlap(z,y)]
        # Permit physically layered margins, not large duplicate sheets
        # stacked same core. All eventual triangle contacts tested below.
        if len(overlap)>3:continue
        Y,A,C,owners,lip=geometry(B,V,z,bool(overlap));delta=np.zeros((M,3))
        for j in range(4):
            v,push,normal,w=hostcheck(A,C,T,M,T0,n0,tr0,delta)
            if not v:break
            delta+=normal*np.minimum(push[:,None]*1.15,.0016);mag=np.linalg.norm(delta,axis=1);delta*=np.minimum(1.,.004/np.maximum(mag,1e-12))[:,None]
        dd=np.concatenate((delta,delta));A=(A+dd).astype('<f4').astype('f8');C=(C+dd).astype('<f4').astype('f8');Y=Y.astype('<f4').astype('f8')
        v,_,_,w=hostcheck(A,C,T,M,T0,n0,tr0,np.zeros((M,3)));dif=float(np.max(np.linalg.norm(A-C,axis=1)))
        if v or dif<.018:continue
        ageobs=[];safe=True
        for age,(g,T1,n1,tr1)in age_tree.items():
            Aq=Y+(A-Y)*g;Cq=Aq+(C-A)*g;v1,_,_,o1=hostcheck(Aq,Cq,T,M,T1,n1,tr1,np.zeros((M,3)));ageobs.append(dict(age=age,actual_violations=v1));safe&=v1==0
        if not safe:continue
        bb=np.concatenate((A,C));lo=bb.min(0);hi=bb.max(0);contacts=0;narrow=0;near=[]
        for f,g,G,i in old+[(np.array(y['full']),np.array(y['curl']),T,y['patch_id'])for y in rows]:
            box=np.concatenate((f,g))
            if np.any(hi<box.min(0)) or np.any(box.max(0)<lo):continue
            near.append(i)
            for u in (0.,.25,.5,.75,1.):
                aa=(A+(C-A)*u)[T]
                for v0 in (0.,.25,.5,.75,1.):
                    bb=(f+(g-f)*v0)[G];m,n=crosses(aa,bb);narrow+=m;contacts+=n
            if contacts:break
        if contacts:continue
        # Dry weathered secondary rind stays on naturally older tissue for
        # varying, staggered lifetime (not a universal last 66-day stripe).
        start=166.+54.*(.5+.5*math.sin(x['id']*.671));end=358.+5.*(.5+.5*math.cos(x['id']*.411))
        row=dict(patch_id=z['patch_id'],actual_island_seed_id=x['id'],phase=x['phase'],source_layout=z,source_island_coverage=coverage,thin=Y.tolist(),full=A.tolist(),curl=C.tolist(),owner=owners.tolist(),lip=lip.tolist(),faces=F,actual_mature_paper_start_local_day=start,actual_mature_paper_end_local_day=end,actual_release_age=22.)
        rows.append(row);chosen.append(z);obs.append(dict(patch_id=z['patch_id'],actual_free_margin_displacement_m=dif,actual_source_island_coverage=coverage,actual_footprint_overlap_ids=overlap,actual_mature_host_rows=w,actual_age_host_rows=ageobs,actual_interlayer_near_ids=near,actual_interlayer_strict_pairs=narrow,actual_interlayer_strict_crossings=contacts));print('actual V45 broad older lamina',len(rows),x['id'],dif,overlap,flush=True)
    out.mkdir(mode=0o700);data=J(rows);q=dict(scope='Actual V45 older primary bark source: broad coherent actual phase-island closed paper laminae from existing exact phase islands, some footprint-overlapping real older margins only if strict interlayer triangles separate across five actual curl fractions. Actual age22/24.75/27.5 host source clearance checked. No native or visual claim.',actual_source_parent_cache_sha256=H(raw),actual_prior_v43_source_receipt_sha256=H((prior/'source-proof.json').read_bytes()),actual_prior_v44_source_receipt_sha256=H((secondary/'source-proof.json').read_bytes()),actual_new_sheet_count=len(rows),actual_new_sheet_footprint_overlap_count=sum(bool(x['actual_footprint_overlap_ids'])for x in obs),actual_geometry_sha256=H(data),actual_geometry_bytes=len(data),actual_candidate_ready=len(rows)>=12,actual_all_actual_source_rows=obs)
    (out/'new-broad-primary-lamina-source.json').write_bytes(data);(out/'source-proof.json').write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_all_actual_source_rows'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('cache','adult','peel','oldclear','prior','secondary','out')];a=p.parse_args();main(a.cache,a.adult,a.peel,a.oldclear,a.prior,a.secondary,a.out)
