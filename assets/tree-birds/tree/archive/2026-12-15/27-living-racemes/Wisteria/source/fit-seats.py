"""Draft a small local collar from the measured old wood, not a new flower axis.
A set of tangent planes chooses a candidate only; the native reader checks it."""
import json,sys,numpy as np
from pathlib import Path
a=json.loads(Path(sys.argv[1]).read_text())
def norm(p):
    return p/max(1e-15,float(np.linalg.norm(p)))
def get_patch(name,v):
    P=np.array(v['base'],dtype='d').reshape(4,5,3);C=P.mean(1);sample=v['seen']
    if len(sample)<4:return None,'short visibility'
    eligible=[]
    for h in v['hosts']:
        obs=[(t,t['hosts'][h])for t in sample if h in t['hosts'] and t['hosts'][h][0]is not None]
        if len(obs)<max(4,len(sample)*.67):continue
        primary=[(t,q)for t,q in obs if t['scale']>=.36]
        if len(primary)<4:continue
        ns=np.asarray([q[0]['normal_times_scale']for t,q in primary])
        es=np.asarray([q[0]['out_mm']for t,q in primary])
        radii=[q[0]['estimated_tube_radius_mm']/max(.36,t['scale']) for t,q in primary if q[0]['estimated_tube_radius_mm']is not None]
        if not radii:continue
        rough=float(np.median(radii))
        near=np.asarray([q[0]['nearest_dist_mm']for t,q in primary])
        if np.quantile(near,.75)>5.6:continue
        fins=[norm(-n)for n in ns]
        med=norm(np.median(fins,axis=0));avg=norm(np.mean(fins,axis=0))
        directions=[med,avg]+[v for j,v in enumerate(fins)if j%max(1,len(fins)//5)==0]
        estimate=min(.58,max(.22,rough*.60))
        scored=[]
        for s in directions:
            if np.linalg.norm(s)<.99:continue
            for k in np.arange(0.,4.21,.15):
                w=s*k*.001
                d=es+(ns@w)*1e3
                uncovered=np.maximum(0.,d+estimate)
                merit=.26*float(np.max(uncovered))+.78*float(np.mean(uncovered))+.18*k
                scored.append((merit,k,w,d))
        if not scored:continue
        gain,k,w,d=min(scored,key=lambda c:(c[0],c[1],tuple(c[2])))
        outside=float(max(d))
        if outside>1.0:continue
        # Weak preference for the same actual axil, but never choose a more
        # distant decorative branch to force the declared contact.
        score=(gain+.40*float(np.median(near))+.08*max(0,1.4-rough)
            +(.05 if h.startswith('Whip')else -.04 if h.startswith('Axil')else 0.))
        eligible.append((score,h,w,k,d,rough,obs))
    if not eligible:return None,'no conservative seat'
    _,host,w,k,d,radius,obs=min(eligible,key=lambda b:(b[0],b[1]))
    R=np.mean(np.linalg.norm(P[2]-C[2],axis=1))*1e3
    line=norm(C[3]-C[2])
    ring1=P[1]-C[1];ring2=P[2]-C[2]
    # Reconcile the two existing collars in a common ring. Keep both loops'
    # winding and their original control ordering; the inner rim is inserted
    # a fraction into the outer lip so two coincident cap planes cannot flash.
    rad=ring2-(ring2@line)[:,None]*line
    radial=rad/np.maximum(1e-14,np.linalg.norm(rad,axis=1)[:,None])
    s0=ring1-(ring1@line)[:,None]*line
    s0=s0/np.maximum(1e-14,np.linalg.norm(s0,axis=1)[:,None])
    styles=[np.roll(np.arange(5)[::j],k)for j in (1,-1)for k in range(5)]
    order=min(styles,key=lambda r:float(((radial[r]-s0)**2).sum()))
    root_mm=min(R*.63,max(.32,min(1.31,radius*.87)))
    rim_mm=min(R*.735,max(.44,root_mm*1.19))
    # A deliberately tiny variation in the rolled edge, not a hard regular
    # mechanical socket. The radial axes are derived from this raceme.
    twist=np.sin(np.arange(5)*2*np.pi/5+.45)
    wav=.986+.039*twist
    pivot=C[2]+w*.72+line*.00032
    c0=C[0]+w
    d0=P[0]-C[0]
    ca=norm(pivot-c0)
    if float(ca@line)<.35:ca=norm(line*.72+ca*.28)
    d0=d0-(d0@ca)[:,None]*ca
    d0=d0/np.maximum(1e-14,np.linalg.norm(d0,axis=1)[:,None])
    R0=c0+d0*np.roll(wav,1)[:,None]*root_mm*.001
    R1=pivot+line*.00014+radial[order]*wav[order,None]*rim_mm*.001
    R2=pivot-line*.00016+radial*wav[:,None]*rim_mm*.965*.001
    fix=np.concatenate((R0-P[0],R1-P[1],R2-P[2]))
    peak=float(np.linalg.norm(fix,axis=1).max())
    if peak>.0062:return None,'rim motion too large'
    return dict(host=host,site=v['tag'],arr=fix.tolist(),root_diameter_mm=root_mm*2,
        join_diameter_mm=rim_mm*2,chosen_out_mm=float(max(d)),largest_move_mm=peak*1e3,estimated_host_radius_mm=radius,
        max_root_centre_move_mm=k,swells=v['sweeps'],read_dates=[int(t['frame'])for t,q in obs]),None
fit={};miss={}
for name,p in sorted(a.items()):
    patch,reason=get_patch(name,p)
    if patch is None:miss[name]=reason
    else:fit[name]=patch
hero='A · arm2.side2.shoot1__n6__raceme__9'
print('SELECTED',len(fit),'LEFT INTACT',len(miss),{k:list(miss.values()).count(k)for k in set(miss.values())},flush=True)
x=fit.get(hero,miss.get(hero));print('HERO', {k:w for k,w in x.items()if k!='arr'}if isinstance(x,dict)else x,flush=True)
assert hero in fit and len(fit)>65
o=dict(parent_sha256='53346a2e9086add610a6493340f6eb020f14b1bbcaab4e668bbebd8ee18ace92',chosen=fit,left_intact=miss,
   scope='Measured support candidates and conservatively fitted original collar vertices, no change outside the first fifteen stored points. Candidate model only; the native evaluator is separate.')
Path(sys.argv[2]).write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
