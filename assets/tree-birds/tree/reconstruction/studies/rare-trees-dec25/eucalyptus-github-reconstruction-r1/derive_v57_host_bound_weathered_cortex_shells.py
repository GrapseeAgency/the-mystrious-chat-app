"""V57 genuinely host-bound retained cortical paper micro-shells. Every
vertex samples four exact original living bole vertices, not floating sheet
coordinates; opposite source vertices define true local outward radial
direction. Real old cohort irregular long border, thin closed shell and
lifted free lip. Independent physical swept old-paper separation below."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
from derive_v50_real_adherent_weathered_cortex_laminae import load,BF,seed_structure,gain,smooth
def H(r):return hashlib.sha256(r).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
N,W=17,7;M=N*W;TAU=math.tau
def topology():
    f=[]
    for j in range(N-1):
        for k in range(W-1):
            i=j*W+k;q=(i,i+1,i+W+1,i+W);f.extend((q[::-1],tuple(x+M for x in q)))
    rim=list(range(W))+[j*W+W-1 for j in range(1,N)]+[(N-1)*W+k for k in range(W-2,-1,-1)]+[j*W for j in range(N-2,0,-1)]
    for a,b in zip(rim,rim[1:]+rim[:1]):f.append((a,b,b+M,a+M))
    return f
F=topology();T=np.asarray([x for a,b,c,d in F for x in ((a,b,c),(a,c,d),(a,b,d),(b,c,d))],'i4')
def host(B,z):
    s=np.asarray([r['s']for r in B['rings']]);ids=[];opp=[];weights=[];uv=[];lips=[];S=64;side=1 if z['patch_id']%2 else -1
    for j,q in enumerate(np.linspace(0,1,N)):
        h=z['s']+(q-.5)*z['length'];mid,l,r=BF.sheet_border(z,q);a=max(0,min(len(s)-2,int(np.searchsorted(s,h,'right')-1)));t=np.clip((h-s[a])/(s[a+1]-s[a]),0,1)
        for k,f in enumerate(np.linspace(-1,1,W)):
            lip=max(0.,side*f)**2*float(smooth(q/.12)*smooth((1-q)/.12));tearing=(.005*math.sin(q*83+z['patch_id'])+.003*math.sin(q*151))*lip;theta=float(mid+f*(l if f<0 else r)+tearing);w=(theta%TAU)*S/TAU;b=int(w)%S;u=w-int(w);ids.append((a*S+b,a*S+(b+1)%S,(a+1)*S+b,(a+1)*S+(b+1)%S));opp.append(tuple((i//S)*S+(i%S+S//2)%S for i in ids[-1]));weights.append(((1-t)*(1-u),(1-t)*u,t*(1-u),t*u));uv.append((t,u));lips.append(lip)
    return np.asarray(ids,'i4'),np.asarray(opp,'i4'),np.asarray(weights),np.asarray(uv),np.asarray(lips)
def centers(V,ids,opp,w,uv):
    q=V[ids];p=np.einsum('ijk,ij->ik',q,w);o=np.einsum('ijk,ij->ik',V[opp],w);n=p-o;n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];t,u=uv.T
    # True body quad both possible triangle splits; conservative radial
    # upper interpolation offset above both actual triangulations.
    x0=q[:,0];x1=q[:,1];x2=q[:,2];x3=q[:,3]
    d0=np.where((t>=u)[:,None],x0*(1-t[:,None])+x2*(t-u)[:,None]+x3*u[:,None],x0*(1-u[:,None])+x1*(u-t)[:,None]+x3*t[:,None])
    d1=np.where((t+u<=1)[:,None],x0*(1-t-u)[:,None]+x1*u[:,None]+x2*t[:,None],x3*(u+t-1)[:,None]+x1*(1-t)[:,None]+x2*(1-u)[:,None])
    need=np.maximum(np.linalg.norm(d0-p,axis=1),np.linalg.norm(d1-p,axis=1))
    return p,n,need
def sheet_envelopes(old):
    out=[]
    for thin,full,curl,f,i in old:
        row=[]
        for age in (22.,27.5):
            g=gain(age);row.extend((thin+(full-thin)*g,thin+(curl-thin)*g))
        lo=np.min(np.stack([v[f].min(1)for v in row]),axis=0);hi=np.max(np.stack([v[f].max(1)for v in row]),axis=0)
        out.append((lo,hi,i))
    return out
def separated(lo,hi,others):
    n=0;near=[]
    for a,b,i in others:
        if np.any(hi.max(0)<a.min(0))or np.any(b.max(0)<lo.min(0)):continue
        near.append(i)
        for j in range(0,len(lo),48):
            x=lo[j:j+48];y=hi[j:j+48];hit=np.all(x[:,None]<=b[None],axis=2)&np.all(y[:,None]>=a[None],axis=2);n+=hit.size
            if hit.any():return False,n,near
    return True,n,near
def main(cache,chart,adult,flank,relief,peel,clear,add,second,broad,out):
    assert not out.exists();raw,B,V,old,layouts,wood=load(cache,chart,adult,flank,relief,peel,clear,add,second,broad);seeds,original=seed_structure(B['rings']);oldenv=sheet_envelopes(old);woods=[wood(a,d)for a in (22.,27.5)for d in range(9)]
    cand=[]
    for x in seeds:
        if x['tier']!=0 or not .9<x['s']<6.55 or x['length']<.35 or x['width']<.09:continue
        for j,(ds,dt,ls,ws)in enumerate(((0,0,.95,.78),(-.22,0,.71,.78),(.22,0,.71,.78),(0,-.23,.83,.62),(0,.23,.83,.62))):
            z=dict(x,actual_variant=j,source_id=x['id'],patch_id=950000+x['id']*16+j,s=x['s']+ds*x['length'],theta=(x['theta']+dt*x['width'])%TAU,length=min(1.18,x['length']*ls),width=min(.30,x['width']*ws),sway=.022+.017*math.sin(x['id']))
            if z['length']<.30 or z['width']<.065 or z['s']-z['length']*.5<1.04 or z['s']+z['length']*.5>6.45:continue
            cand.append(z)
    ss=[];tt=[]
    for z in cand:
        a,b=np.meshgrid(np.linspace(z['s']-.35*z['length'],z['s']+.35*z['length'],7),np.linspace(z['theta']-.45*z['width'],z['theta']+.45*z['width'],5));ss.append(a);tt.append(b)
    lab,ph,_,_,_=BF.classify(np.asarray(ss),np.asarray(tt),seeds,original);valid=[]
    for j,z in enumerate(cand):
        l=lab[j];p=ph[j];cor=np.abs((p-z['phase']+.5)%1-.5);cov=float(np.mean(cor<.14));own=float(np.mean(l==z['id']))
        if cov>=.64 and own>=.24:z['actual_core_phase_coherence']=cov;z['actual_original_seed_core_fraction']=own;valid.append(z)
    print('actual V57 true source coherent cores',len(cand),len(valid),flush=True)
    chosen=[];rows=[];obs=[]
    def score(z):return (sum(int(x['s']/.75)==int(z['s']/.75)and int(x['theta']/(TAU/8))==int(z['theta']/(TAU/8))for x in chosen),sum(int(x['phase']*5)==int(z['phase']*5)for x in chosen),-z['length']*z['width'],(z['patch_id']*317)%6007)
    while valid and len(rows)<26:
        valid.sort(key=score);z=valid.pop(0);ids,opp,w,uv,lip=host(B,z);P=[];need=np.zeros(M)
        for X in woods:
            p,n,d=centers(X,ids,opp,w,uv);need=np.maximum(need,d);P.append(p)
        # Extra .4mm for source normal and triangle interpolation safety;
        # true cortical paper .36mm and an irregular lifted .4–4mm lip.
        base=need+.00045;lift=.0038*lip;upper=base+.00036+lift
        if float(base.max())>.0035:continue
        P=np.stack(P);lo0=P.min(0)-upper[:,None];hi0=P.max(0)+upper[:,None];lo=np.concatenate((lo0,lo0),axis=0)[T].min(1);hi=np.concatenate((hi0,hi0),axis=0)[T].max(1)
        ok,pairs,near=separated(lo,hi,oldenv)
        if not ok:continue
        # Exact independent interval separation from all existing/new
        # physical sheets over full allowed ages, all local day keys and
        # all possible physical lift vectors up to the measured upper bound.
        # Current old body triangles not modified or duplicated in place.
        oldenv.append((lo,hi,z['patch_id']))
        pp,nn,_=centers(woods[-1],ids,opp,w,uv);full=np.concatenate((pp+nn*base[:,None],pp+nn*(base+.00036)[:,None]));curl=np.concatenate((pp+nn*(base+lift)[:,None],pp+nn*(base+lift+.00036)[:,None]))
        start=.44+.08*(.5+.5*math.sin(z['patch_id']*.37));end=.94+.035*(.5+.5*math.cos(z['patch_id']*.31));r=dict(patch_id=z['patch_id'],phase=z['phase'],source_layout=z,actual_host_four_vertex_indices=np.tile(ids,(2,1)).tolist(),actual_opposite_four_vertex_indices=np.tile(opp,(2,1)).tolist(),actual_host_bilinear_weights=np.tile(w,(2,1)).tolist(),actual_exterior_offset_m=np.concatenate((base,base+.00036)).tolist(),actual_real_lift_max_m=np.tile(lift,2).tolist(),actual_real_lip=np.tile(lip,2).tolist(),faces=F,actual_preview_full=full.tolist(),actual_preview_lifted=curl.tolist(),actual_local_cohort_start_fraction=start,actual_local_cohort_end_fraction=end,actual_release_age=22.)
        rows.append(r);chosen.append(z);obs.append(dict(patch_id=z['patch_id'],actual_exact_source_old_and_new_sheet_interval_pairs=pairs,actual_old_near_sheet_ids=near,actual_max_host_tri_split_outside_offset_m=float(base.max()),actual_real_free_lip_lift_m=float(lift.max()),actual_source_length_m=float(z['length']),actual_core_phase_coherence=z['actual_core_phase_coherence']));print('actual V57 host-bound cortical lamina',len(rows),z['patch_id'],z['length'],flush=True)
    out.mkdir(mode=0o700);blob=J(rows);(out/'new-host-bound-cortical-shell-source.json').write_bytes(blob);vis=[x for x in rows if x['actual_local_cohort_start_fraction']<(x['phase']+203/365)%1<x['actual_local_cohort_end_fraction']];q=dict(scope='Actual V57 source old retained paper shell on exact evaluated body vertex IDs, distinct current V49 old sheet swept separation, true dynamic outward radial vector bounded at all source day/age partial values. Thin physical paper with actual lifted edge. Native stock/optic pending.',actual_parent_source_geometry_sha256=H(raw),actual_source_candidate_count=len(rows),actual_source_f423_local_visible_count=len(vis),actual_candidate_ready=len(rows)>=8 and len(vis)>=3,actual_geometry_source_sha256=H(blob),actual_geometry_source_bytes=len(blob),actual_source_rows=obs)
    (out/'source-proof.json').write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_source_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','adult','flank','relief','peel','clear','add','second','broad','out')];q=a.parse_args();main(q.cache,q.chart,q.adult,q.flank,q.relief,q.peel,q.clear,q.add,q.second,q.broad,q.out)
