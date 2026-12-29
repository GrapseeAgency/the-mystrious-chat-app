"""Actual Rhodo larger young crown free internode temporal source.
Reduce earlier overshoot, not original future clocks or visibility. Only
true complete, collar-free physical internodes shorten; original radial
rings and welded collar displacements rigid. Source only, no native."""
import bisect,collections,hashlib,json
from pathlib import Path
import numpy as np
from plant_graph import length_fraction
D=Path(__file__).resolve().parent;PROOF=D/'floral-ap3-rhodo-young-crown-temporal-arcs-v2-dec28-proof.json';PROOF_SHA='9f37a930bc30e1d59b9443f1e6874e5b0d62a3628c43142ae94846fb59bec220'
def plan():
 assert hashlib.sha256(PROOF.read_bytes()).hexdigest()==PROOF_SHA
 p=json.loads(PROOF.read_text());rows={}
 for r in p['actual_axes']:
  m=float('inf');desired={}
  for x in reversed(r['actual_rows']):m=min(m,x['actual_candidate_free_arc_m']);desired[x['frame']]=m
  rows[r['axis']]=dict(protected=r['protected_ring'],original_birth=r['original_birth'],original_end=r['original_end'],old={x['frame']:x for x in r['actual_rows']},desired=desired)
 # Distinct main-axis constrained correction: old f107 reached actual
 # free-segment bound. Preserve physical floor, later restore only some
 # existing V2 shortening bounded by original source geometry.
 hold=D/'floral-ap3-rhodo-young-crown-monotonic-envelope-dec28-proof.json';assert hashlib.sha256(hold.read_bytes()).hexdigest()=='078caaa771939a210e82f07d41ce007251952aa01f90c80d07227664d56a48af'
 old=next(x for x in json.loads(hold.read_text())['actual_axes']if x['axis']==0);floor=0.
 for x in old['actual_rows']:
  f=x['frame'];floor=max(floor,x['actual_new_arc_m'] if not x['pass_free_arc'] else 0.);rows[0]['desired'][f]=max(rows[0]['desired'][f],floor)
 return rows

def apply(skin,points,frame,original_raw):
 assert skin.slug=='rhododendron-arboreum';P=np.asarray(points);raw=np.asarray(original_raw);Q=P.copy();rows=plan();idx=collections.defaultdict(list)
 for j,(a,k,col)in enumerate(skin.descriptors):idx[a,k].append(j)
 DD={};meta=[]
 for a,r in rows.items():
  if a not in skin.plans:continue
  us=skin.plans[a]['us'];n=skin.plans[a]['n'];C=np.asarray([P[idx[a,k]].mean(0)for k in range(len(us))]);cap=next(k for k,u in enumerate(us)if u>=length_fraction(skin.axes[a],frame));start=r['protected'];assert frame in r['desired'] and cap==r['old'][frame]['actual_cap_ring'];d=np.zeros_like(C);arc=float(np.linalg.norm(np.diff(C[start:cap+1],axis=0),axis=1).sum())if cap>start else 0.;assert abs(arc-r['old'][frame]['actual_candidate_free_arc_m'])<1e-11
  desired=r['desired'][frame];weights=[];lengths=[];eligible=[];rawcenters=np.asarray([raw[idx[a,k]].mean(0)for k in range(len(us))]);restore=[];holes=skin.plans[a]['holes'];s=0.
  for k in range(start+1,cap+1):
   length=float(np.linalg.norm(C[k]-C[k-1]));s+=length;crossing=any(min(us[k],h['hi'])>max(us[k-1],h['lo'])+1e-12 for h in holes);ok=not crossing and len(idx[a,k])==len(idx[a,k-1])==n
   t=min(1.,s/.018);w=t*t*(3.-2.*t)if ok else 0.;weights.append(w);lengths.append(length)
   restore.append(max(0.,float(np.linalg.norm(rawcenters[k]-rawcenters[k-1]))-length) if ok else 0.)
   if ok:eligible.append(k)
  denom=sum(w*l for w,l in zip(weights,lengths));need=max(0.,arc-desired);factor=min(.80,need/max(1e-18,denom))if need>1e-10 else 0.
  restoring=max(0.,desired-arc);restore_denom=sum(restore);restore_factor=min(1.,restoring/max(restore_denom,1e-18))if restoring>1e-10 else 0.
  if restoring>1e-10:assert a==0 and desired<=r['old'][frame]['actual_original_free_arc_m']+1e-12
  for k in range(start+1,cap+1):
   j=k-start-1;v=C[k]-C[k-1];d[k]=d[k-1]-v*factor*weights[j]+v*(restore_factor*restore[j]/max(lengths[j],1e-18))
  d[cap+1:]=d[cap];new=float(np.linalg.norm(np.diff((C+d)[start:cap+1],axis=0),axis=1).sum())if cap>start else 0.
  collar=[]
  for h in holes:
   kk=[k for k,u in enumerate(us)if h['lo']-1e-10<=u<=h['hi']+1e-10];assert kk;err=float(np.max(np.linalg.norm(d[kk]-d[kk[0]],axis=1)));collar.append(dict(child=h['child'],error_m=err));assert err<1e-10
  DD[a]=d;meta.append(dict(axis=a,frame=frame,actual_original_birth=r['original_birth'],actual_original_end=r['original_end'],actual_original_cap=cap,actual_protected_ring=start,actual_eligible_segments=eligible,actual_old_arc_m=arc,actual_desired_arc_m=desired,actual_new_arc_m=new,actual_dose=arc-new,actual_factor=factor,actual_restoration_factor=restore_factor,actual_restored_existing_dose_m=restoring,actual_collar_rigid_errors=collar,actual_dormant_error_m=float(np.max(np.linalg.norm(d[cap:]-d[cap],axis=1))),pass_free_arc=abs(new-desired)<1e-8))
 inherited={0:np.zeros(3)}
 def at(a,u):
  if a not in DD:return np.zeros(3)
  us=skin.plans[a]['us'];k=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1));t=np.clip((u-us[k])/(us[k+1]-us[k]),0.,1.);return (1-t)*DD[a][k]+t*DD[a][k+1]
 for a in skin.axes[1:]:
  if a.id not in skin.plans:continue
  inherited[a.id]=inherited[a.parent]+at(a.parent,a.station)
 for (a,k),j in idx.items():Q[j]+=inherited[a]+(DD[a][k]if a in DD else 0.)
 def station(a,u):return inherited[a]+at(a,u)
 return Q,station,meta
