"""V50 physical retained outer cortex: broad irregular adherent old sheets
with genuine lengthwise free paper edges at actual source phase islands.
All 109 old sheet geometries and exact V49 dynamic bole kept. No camera
bias. Candidate source witnesses only, independent full stock follows."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'))
import bark_field_e5 as BF
from bark_field_e3 import sample_mesh
from derive_lower_bole_additive_weathered_peels_v43 import seed_structure
from derive_v45_broad_primary_weathered_laminae import N,W,M,F,T,tris,hostcheck,crosses,tree
from physical_peel_on_replayed_e5 import unit,smooth
TAU=math.tau
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def geometry(B,V,z):
    R=B['rings'];side=1 if z['patch_id']%2 else -1;p=np.empty((N,W,3));n=p.copy();thin=p.copy();tn=p.copy();owner=np.empty((N,W),dtype='i4');lip=np.zeros((N,W))
    for j,q in enumerate(np.linspace(0,1,N)):
        s=z['s']+(q-.5)*z['length'];mid,l,r=BF.sheet_border(z,q);ramp=float(smooth(q/.10)*smooth((1-q)/.12))
        for k,f in enumerate(np.linspace(-1,1,W)):
            # Real irregular free cut edge in actual mesh, not shader stripe:
            # jagged lengthwise margin with shallow separately torn notches.
            edge=max(0.,side*f)**3*ramp;tear=(.007*math.sin(q*61+z['patch_id'])+.003*math.sin(q*133-z['patch_id']))*edge
            theta=float(mid+f*(l if f<0 else r)+tear);x,d,v,oid=sample_mesh(R,V,64,s,theta);x,d,v=map(np.array,(x,d,v));x0,d0,n0,_=sample_mesh(R,B['thin'],64,s,theta)
            h=.00265+.00045*math.sin(q*17+z['patch_id'])**2+.0022*edge
            p[j,k]=x+d+v*h;n[j,k]=v;thin[j,k]=np.asarray(x0)+np.asarray(d0)+np.asarray(n0)*.00005;tn[j,k]=n0;owner[j,k]=oid;lip[j,k]=edge
    P=p[:,::side];NN=n[:,::side];C=P.copy();CN=NN.copy();hinge=4
    for j,q in enumerate(np.linspace(0,1,N)):
        ramp=float(smooth((q-.025)/.11)*smooth((.985-q)/.14));ang=(1.55+.39*math.sin(z['patch_id']*.79)+.28*math.sin(q*9+z['patch_id']))*ramp
        if ang<1e-5:continue
        a=P[j,hinge];t=unit(P[min(j+1,N-1),hinge]-P[max(j-1,0),hinge]);d=unit(P[j,-1]-a);d=unit(d-t*(t@d));nor=unit(NN[j,hinge]-t*(t@NN[j,hinge])-d*(d@NN[j,hinge]));length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[j,hinge:],axis=0),axis=1))];L=length[-1]
        if L<.007:continue
        radius=L/ang
        for k,x in enumerate(length[1:],hinge+1):
            u=x/radius;v=a+radius*(d*math.sin(u)+nor*(1-math.cos(u)));C[j,k]=P[j,k]*(1-ramp)+v*ramp;CN[j,k]=unit(NN[j,k]*(1-ramp)+(nor*math.cos(u)-d*math.sin(u))*ramp)
    C=C[:,::side];CN=CN[:,::side]
    def skin(x,n,h):return np.concatenate(((x-n*.5*h).reshape(M,3),(x+n*.5*h).reshape(M,3)))
    return skin(thin,tn,.00048*.018),skin(p,n,.00048),skin(C,CN,.00048),np.tile(owner.reshape(-1),2),np.tile(lip.reshape(-1),2)
def gain(a):u=min(1,max(0,a/27.5));return u*(.6+.4*u)
def load(cache,chart,adult,flank,relief,peel,clear,add,secondary,broad):
    raw=(cache/'source-expectations.json').read_bytes();Q=json.loads(raw);B=Q['blueprint'];Y=np.asarray(B['thin']);G=np.asarray(B['full']);O=np.asarray(B['root_full']);C=np.frombuffer((chart/'new-root-full.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');A=np.frombuffer((adult/'new-adult-bole-root-target.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');V=np.frombuffer((flank/'new-root-tube-crest-target.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');D=np.frombuffer((relief/'new-cortex-day-relief-poses.f32').read_bytes(),'<f4').reshape(9,-1,3).astype('f8')
    assert H((relief/'new-cortex-day-relief-poses.f32').read_bytes())=='3c3698277120ea2181ff2dcd128c0b8a68e468399da0df96915674805045ab45'
    P=np.frombuffer((peel/'new-curl-pose.f32').read_bytes(),'<f4').reshape(48,902,3);cc=np.frombuffer((clear/'paired-host-normal-correction.f32').read_bytes(),'<f4').reshape(48,451,3);cc=np.concatenate((cc,cc),axis=1)
    old=[(np.asarray(r['thin']),np.asarray(r['full'])+cc[i],P[i]+cc[i],tris(r['faces']),r['patch_id'])for i,r in enumerate(B['ribbons'])];layouts=[]
    for directory,nm,count in ((add,'new-accepted-peel-source.json',14),(secondary,'new-accepted-secondary-flake-source.json',35),(broad,'new-accepted-broad-primary-lamina-source.json',12)):
        r=json.loads((directory/nm).read_bytes());assert len(r)==count;old.extend((np.asarray(x['thin']),np.asarray(x['full']),np.asarray(x['curl']),tris(x['faces']),x['patch_id'])for x in r);layouts.extend(x['source_layout']for x in r)
    assert len(old)==109
    def wood(a,di):
        g=gain(a);return Y+(G-Y)*g+(O-G)*g*smooth((a-.8)/3.6)+(C-O)*g*smooth((a-1.65)/1.15)+(A-C)*g*smooth((a-12)/5.5)+(V-A)*g*smooth((a-12)/6.)+(D[di]-V)*g*smooth((a-12)/5.)
    return raw,B,V,old,layouts,wood
def main(cache,chart,adult,flank,relief,peel,clear,add,secondary,broad,out):
    assert not out.exists();raw,B,V,old,layouts,wood=load(cache,chart,adult,flank,relief,peel,clear,add,secondary,broad);seeds,original=seed_structure(B['rings']);used={x.get('source_id',x['id'])for x in layouts};old_layouts=original+layouts
    c=[x for x in seeds if x['tier']==0 and 1.1<x['s']<6.45 and x['length']>.5 and x['width']>.17 and x['id']not in used];labels,ph,_,_,_=BF.classify(np.array([x['s']for x in c]),np.array([x['theta']for x in c]),seeds,original);c=[x for x,y,z in zip(c,labels,ph)if x['id']==int(y)and abs(x['phase']-float(z))<1e-12]
    # Genuine old age tissue islands throughout circumference, not selected
    # from the f423 camera. At least two local cortex age bins represented.
    def choose(x):return (sum(int(y['s']/.8)==int(x['s']/.8) and int(y['theta']/(TAU/8))==int(x['theta']/(TAU/8))for y in chosen),sum(int(y['phase']*5)==int(x['phase']*5)for y in chosen),-x['length']*x['width'],(x['id']*613)%7919)
    pools={(a,d):tree(B,wood(a,d))for a,d in ((27.5,0),(27.5,2),(27.5,4),(27.5,6),(22.,0),(24.75,0))}
    chosen=[];rows=[];obs=[];attempt=0
    while c and len(rows)<24:
        c.sort(key=choose);x=c.pop(0);attempt+=1;z=dict(x,source_id=x['id'],patch_id=500000+x['id'],length=min(1.22,x['length']*.96),width=min(.44,x['width']*.94),sway=.025+.025*math.sin(x['id']*.61))
        if z['s']-z['length']*.5<1.03:continue
        l,_,_,_,_=BF.classify(*np.meshgrid(np.linspace(z['s']-.35*z['length'],z['s']+.35*z['length'],7),np.linspace(z['theta']-.53*z['width'],z['theta']+.53*z['width'],5)),seeds,original);coverage=float(np.mean(l==x['id']))
        if coverage<.54:continue
        overlap=[y['patch_id']for y in old_layouts+chosen if BF.overlap(z,y)]
        if len(overlap)>3:continue
        Y,A,C,own,lip=geometry(B,V,z);delta=np.zeros((M,3))
        # Correct actual host witness violations at four distinct mature
        # day relief endpoints; cap physical normal displacement.
        safe=False
        for j in range(4):
            bad=0;push=np.zeros(M);normal=np.zeros((M,3))
            for d in (0,2,4,6):
                t,n,tr=pools[27.5,d];k,pv,nv,_=hostcheck(A,C,T,M,t,n,tr,delta);bad+=k;m=pv>push;push[m]=pv[m];normal[m]=nv[m]
            if not bad:safe=True;break
            delta+=normal*np.minimum(push[:,None]*1.1,.0015);mag=np.linalg.norm(delta,axis=1);delta*=np.minimum(1.,.0035/np.maximum(mag,1e-12))[:,None]
        if not safe:continue
        dd=np.concatenate((delta,delta));A=(A+dd).astype('<f4').astype('f8');C=(C+dd).astype('<f4').astype('f8');Y=Y.astype('<f4').astype('f8')
        disp=float(np.max(np.linalg.norm(A-C,axis=1)));span=float(np.linalg.norm(A[:W].mean(0)-A[M-W:M].mean(0)))
        if disp<.012 or span<.28:continue
        wr=[];safe=True
        for (a,d),(t,n,tr) in pools.items():
            g=gain(a);Aq=Y+(A-Y)*g;Cq=Aq+(C-A)*g;k,_,_,w=hostcheck(Aq,Cq,T,M,t,n,tr,np.zeros((M,3)));wr.append(dict(age=a,day_key=d,actual_violations=k,actual_witness_rows=w));safe&=k==0
        if not safe:continue
        # No old physical layer changed or overlapped in three dimensions.
        # Candidate and all old source sheet curl endpoints exact.
        box=np.concatenate((A,C));lo=box.min(0);hi=box.max(0);contacts=narrow=0;near=[]
        for yy,ff,gg,G,i in old+[(np.asarray(y['thin']),np.asarray(y['full']),np.asarray(y['curl']),T,y['patch_id'])for y in rows]:
            b=np.concatenate((ff,gg))
            if np.any(hi<b.min(0)) or np.any(b.max(0)<lo):continue
            near.append(i)
            for u in (0.,.25,.5,.75,1.):
                aa=(A+(C-A)*u)[T]
                for v in (0.,.25,.5,.75,1.):
                    nr,co=crosses(aa,(ff+(gg-ff)*v)[G]);narrow+=nr;contacts+=co
            if contacts:break
        if contacts:continue
        # Real per-cohort release clock around local phase age wrap.
        start=.48+.08*(.5+.5*math.sin(x['id']*.51));end=.94+.035*(.5+.5*math.cos(x['id']*.71));curl=.66+.08*(.5+.5*math.sin(x['id']*.31))
        r=dict(patch_id=z['patch_id'],actual_island_seed_id=x['id'],phase=x['phase'],source_layout=z,source_island_coverage=coverage,thin=Y.tolist(),full=A.tolist(),curl=C.tolist(),owner=own.tolist(),lip=lip.tolist(),faces=F,actual_local_cohort_start_fraction=start,actual_local_cohort_end_fraction=end,actual_local_cohort_curl_start_fraction=curl,actual_release_age=22.)
        rows.append(r);chosen.append(z);obs.append(dict(patch_id=z['patch_id'],actual_source_length_m=span,actual_source_lifted_margin_displacement_m=disp,actual_source_core_coverage=coverage,actual_old_layer_near_ids=near,actual_strict_interlayer_pair_checks=narrow,actual_strict_crossings=contacts,actual_signed_host_witness_rows=wr));print('actual V50 retained broad adherent lamina',len(rows),x['id'],span,disp,flush=True)
    out.mkdir(mode=0o700);data=J(rows);(out/'new-adherent-cortex-lamina-source.json').write_bytes(data);vis=[r for r in rows if r['actual_local_cohort_start_fraction']<(r['phase']+203/365)%1<r['actual_local_cohort_end_fraction']]
    p=dict(scope='V50 actual broad old retained physical cortex candidate; distinct real old phase island cores, physically irregular torn free long edges, true local cohort release; exact source geometry and current V49 body not changed. Initial actual age/day host and exact mature interlayer checks. Independent full age/day proof pending.',actual_parent_source_cache_sha256=H(raw),actual_candidate_attempts=attempt,actual_new_source_layer_count=len(rows),actual_new_local_day_203_visible_count=len(vis),actual_geometry_sha256=H(data),actual_geometry_bytes=len(data),actual_candidate_ready=len(rows)>=10 and len(vis)>=4,actual_source_rows=obs)
    (out/'source-proof.json').write_bytes(J(p));print(json.dumps({k:v for k,v in p.items()if k!='actual_source_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','adult','flank','relief','peel','clear','add','secondary','broad','out')];q=a.parse_args();main(q.cache,q.chart,q.adult,q.flank,q.relief,q.peel,q.clear,q.add,q.secondary,q.broad,q.out)
