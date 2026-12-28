"""Actual original Cam live lateral source under native linear key
interpolation. Compare original scene shape date roster to clocks
augmented with exact source births/ends and temporal overshoot source;
no native execution or full scene claim."""
import hashlib,json,sys,copy,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
held=D/'floral-ap3-camellia-compact-shoot-temporal-dec28-proof.json';assert sha(held)=='4ce2e48e9e2547eec4ca7c2e559eccdea6c992a1e718da2b47833afd9e4b9364'
p=D/'floral-ap3-camellia-temporal-shoot-arc-correction-dec28-proof.json';assert sha(p)=='8384d968438f9a8d2bf3fe2d473592911604aab48fa4a0cefba3c734df363007' and json.loads(p.read_text())['pass_temporal']
sys.path.insert(0,str(E));from plant_graph import graph,length_fraction
from vascular_skin_final import Skin
from native_anatomy import shape_frames
from floral_ap3_camellia_temporal_shoot_arc_correction_dec28 import source,envelope,TARGETS
cfg,axes,sites=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');m=copy.copy(s);m.plans={i:s.plans[i]for i in {0}|set(TARGETS)};m.descriptors=[t for t in s.descriptors if t[0]in TARGETS]
I=collections.defaultdict(list)
for j,(a,k,c)in enumerate(m.descriptors):I[a,k].append(j)
table=envelope(json.loads(held.read_text())['actual_rows'])
orig=sorted(f for f in shape_frames()if f<=280)
exact=sorted(set(orig)|{axes[i].birth-1 for i in TARGETS}|{axes[i].birth for i in TARGETS}|{axes[i].end for i in TARGETS}|{axes[i].end+1 for i in TARGETS})
oldkeys={};newkeys={}
# Both exact original geometry and corrected source at same real shape
# dates. Preserve the original shape key dates; only add actual source
# birth/end boundaries to the source proposed roster.
for f in exact:
 P=np.asarray(m.positions(f));Q,_,_=source(m,P,f,table)
 for i in TARGETS:
  a=np.array([P[I[i,k]].mean(0)for k in range(len(m.plans[i]['us']))]);b=np.array([Q[I[i,k]].mean(0)for k in range(len(m.plans[i]['us']))])
  if f in orig:oldkeys[i,f]=a
  newkeys[i,f]=b
 print('key',f,flush=True)
def interp(rows,keys,i,f):
 j=np.searchsorted(keys,f,side='right');a=keys[max(0,j-1)];b=keys[min(len(keys)-1,j)]
 t=(f-a)/(b-a)if b>a else 0.;return rows[i,a]*(1-t)+rows[i,b]*t
def measure(rows,keys,i,f):
 P=interp(rows,keys,i,f);u=length_fraction(axes[i],f);cap=next(k for k,x in enumerate(m.plans[i]['us'])if x>=u)
 return float(np.linalg.norm(np.diff(P[:cap+1],axis=0),axis=1).sum()),float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()),float(np.max(np.linalg.norm(P[cap:]-P[cap],axis=1)))
result=[]
for i in TARGETS:
 a=axes[i];rows=[]
 for f in np.arange(max(1,a.birth-8),280.01,.5):
  old=measure(oldkeys,orig,i,float(f));new=measure(newkeys,exact,i,float(f));rows.append(dict(frame=float(f),original_front=length_fraction(a,float(f)),actual_original_active_arc=old[0],actual_original_total_arc=old[1],actual_original_beyond_cap=old[2],corrected_active_arc=new[0],corrected_total_arc=new[1],corrected_beyond_cap=new[2]))
 # Actual native linear interpolation can still lose length between keys,
 # even with monotone sampled source values. Keep genuine negatives.
 oldsh=[(x['frame'],y['frame'],x['actual_original_active_arc']-y['actual_original_active_arc'])for x,y in zip(rows,rows[1:])if y['actual_original_active_arc']+1e-7<x['actual_original_active_arc']]
 newsh=[(x['frame'],y['frame'],x['corrected_active_arc']-y['corrected_active_arc'])for x,y in zip(rows,rows[1:])if y['corrected_active_arc']+1e-7<x['corrected_active_arc']]
 before=[r for r in rows if r['frame']<a.birth];result.append(dict(axis=i,original_birth=a.birth,original_end=a.end,old_shrink_intervals=oldsh,new_shrink_intervals=newsh,original_max_prebirth_total_arc_m=max(r['actual_original_total_arc']for r in before),corrected_max_prebirth_total_arc_m=max(r['corrected_total_arc']for r in before),actual_original_max_beyond_cap_m=max(r['actual_original_beyond_cap']for r in rows),corrected_max_beyond_cap_m=max(r['corrected_beyond_cap']for r in rows),rows=rows,pass_temporal=not newsh))
 print(i,len(oldsh),len(newsh),result[-1]['original_max_prebirth_total_arc_m'],result[-1]['corrected_max_prebirth_total_arc_m'],flush=True)
out=dict(scope='Actual original Cam lateral native linear interpolation source simulation, original shape dates vs added real birth/end boundaries and previous compact temporal correction. No native/full scene or moving contact claim.',prior_sha256=sha(p),audit_sha256=sha(Path(__file__)),actual_original_key_dates=orig,actual_candidate_key_dates=exact,actual_axis_rows=result,pass_temporal=all(x['pass_temporal']for x in result),native_acceptance=False)
o=D/'floral-ap3-camellia-temporal-native-key-interp-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['pass_temporal'],flush=True)
