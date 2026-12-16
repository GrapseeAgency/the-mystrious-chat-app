"""Model the native flight layer's two clocks without running the Blender renderer."""
import json,sys,numpy as np,math
from pathlib import Path
p,z=map(Path,sys.argv[1:3]);R=json.loads(p.read_text())
def short(h,v,d):
 u=np.clip(h/4.18,0,1)
 frac=.414+.344*u**.68+.034+.034*np.sin(v+.71)
 return np.minimum(d,np.maximum(2.5,frac*d))
saved=[]
for name,meta in R['banks'].items():
 if all('Windrows' in g or 'keep dormant buds only' in g for g in meta['groups']):continue
 q=np.load(p.parent/meta['local_study'])
 f=q['first_flush'].ravel();l=q['last_flush'].ravel();a=q['abscission'].ravel();d=q['float_days'].ravel()
 h=-q['landing_delta'][:,2];w=short(h,q['sway'].ravel(),d)
 assert np.all(w<=d)and np.all(w>0)
 saved.append((name,f,l,a,d,w,h))
assert saved
report=dict(study_scope='Analytical review of old source leaf-site attributes for the inherited 180-frame seasonal phase. Native evidence separately tests actual fields and photos.',banks=[],windows={})
for key,f,l,a,d,w,h in saved:
 report['banks'].append(dict(actor=key,n=len(a),height_quartiles=np.percentile(h,[0,25,50,75,100]).tolist(),
                             original_duration_average=float(d.mean()),new_duration_average=float(w.mean())))
for head in (2590,2770,2950):
 per={}
 for t in range(head,head+58):
  s=(t+51)%180
  A=B=length=oldrel=newrel=0
  for name,le,re,a,d,w,h in saved:
   active=(le<t-1800)&(re>t-1800)
   old=(s>a)&(s<a+d)&active
   new=((s>a+d-w)&(s<a+d)&active) if t>=2469 else old
   assert not np.any(new&~old)
   A+=int(old.sum());B+=int(new.sum());length+=int(active.sum())
   oldrel+=int(np.count_nonzero(active&(s-1<=a)&(a<s)))
   c=a+d-w;newrel+=int(np.count_nonzero(active&(s-1<=c)&(c<s)))
  per[t]=[A,B,length,oldrel,newrel]
 oldpeak=max(per,key=lambda k:per[k][0]);newpeak=max(per,key=lambda k:per[k][1]);x=[v[0] for v in per.values()];y=[v[1]for v in per.values()]
 report['windows'][head]=dict(peak_baseline=[oldpeak,per[oldpeak][0]],peak_candidate=[newpeak,per[newpeak][1]],different_peak_frames=True,
   area_baseline=sum(x),area_candidate=sum(y),source_frame_counts=per,columns=['old airborne','new airborne','native eligible leaf records','old discrete departures','new discrete departures'],
   largest_departure_step=[max(v[3] for v in per.values()),max(v[4] for v in per.values())])
 print('QUIET PLAN',head,oldpeak,per[oldpeak][0],newpeak,per[newpeak][1],sum(x),sum(y),flush=True)
z.write_text(json.dumps(report,indent=2,ensure_ascii=False))
