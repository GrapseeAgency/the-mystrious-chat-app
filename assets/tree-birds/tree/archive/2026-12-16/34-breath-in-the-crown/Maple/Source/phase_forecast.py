"""Compare native proximity phase cues, not motion pixels or real wind measurements."""
import json,math,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
p,output=map(Path,sys.argv[1:3])
R=json.loads(p.read_text())
def smooth(t,a,b):
    x=np.clip((t-a)/(b-a),0.,1.)
    return x*x*(3.-2*x)
def gate(f):
    q=(f+51)%180
    return smooth(f,5.,23.)*smooth(q,8.,28.)*(1.-smooth(q,81.,101.))
def field(a,s,f):
    q=a@[4.18,-3.11,1.73]+.65+.26*np.sin(a@[1.22,0.74,-.57])
    w=gate(f)*(.61-.12*smooth(a[:,2],.44,3.30))
    return s+((q-s+math.pi)%(2*math.pi)-math.pi)*w
def read(k):
    q=np.load(p.parent/R['actors'][k]['file'])
    return (q['co'],*(q[a].ravel() for a in ('sway','first_flush','last_flush')))
def metric(a,s,t):
    d,x=cKDTree(a).query(a,k=min(8,len(a)))
    j=(d>=.004)&(d<=.18)
    pairs=np.count_nonzero(j)
    if not pairs:return None
    old=np.cos(s[:,None]-s[x])[j];new=np.cos(t[:,None]-t[x])[j]
    gen=np.random.default_rng(824)
    h0=gen.integers(len(s),size=min(4000,15*len(s)))
    h1=gen.integers(len(s),size=len(h0))
    far=np.linalg.norm(a[h0]-a[h1],axis=1)>=.55
    farcorr=float(np.cos(t[h0[far]]-t[h1[far]]).mean())if far.any()else None
    return dict(near_distinct_pairs=int(pairs),near_old_phase_agreement=float(old.mean()),near_candidate_phase_agreement=float(new.mean()),
                near_old_opposing_share=float(np.count_nonzero(old<0)/pairs),near_candidate_opposing_share=float(np.count_nonzero(new<0)/pairs),
                far_pair_agreement=farcorr,far_pair_count=int(far.sum()))
roles=['Acer | young leaf pairs · original node stations','Acer | sheltered lateral fans','Acer | cohort stations 4']
dates=(1,19,24,35,218,400,725,760,1087,1588,1920,2039,2411,2699,2705,2790,2930,2980,3004,3080)
rec={}
for k in roles:
    a,s,lo,hi=read(k);v=[]
    for f in dates:
        j=(lo<f-1800)&(hi>f-1800)
        if np.count_nonzero(j)<9:continue
        new=field(a[j],s[j],f)if k!=roles[2]else s[j]
        n=metric(a[j],s[j],new)
        if n:v.append(dict(frame=f,active_count=int(j.sum()),season_gate=float(gate(f))if k!=roles[2]else 0.,**n))
    rec[k]=v
q=dict(reference='Candidate versus same stored leaf phase attributes, by active native leaf bank. Neighbor distance 4–180 mm in the source station model; opposite share is cosine <0, not extracted image pixels. Broad mature cohort untouched and used as reference only.',roles=rec,
    original_survey_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
output.write_text(json.dumps(q,indent=2,ensure_ascii=False))
for k,v in rec.items():
    key=[n for n in v if n['season_gate']>.7 and n['near_distinct_pairs']>=30]
    print(k,[(i['frame'],round(i['near_old_phase_agreement'],2),round(i['near_candidate_phase_agreement'],2),round(i['far_pair_agreement'],2)if i['far_pair_agreement']is not None else None)for i in key],flush=True)
