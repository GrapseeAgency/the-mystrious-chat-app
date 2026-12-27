"""Source-only new lateral actual closed cambium topology, physical ray
support, old graph prefix preservation, and branch clearances."""
import argparse,dataclasses,hashlib,json,math,sys,importlib.util
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--previous',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
E=a.engine.resolve();sys.path.insert(0,str(E))
import plant_graph as pg
from native_anatomy import shape_frames
from vascular_skin_final import Skin
from animation_plan import upper_individual_leaf_rows,scale_rows
import numpy as np
spec=importlib.util.spec_from_file_location('prior_flower_graph',a.previous/'plant_graph.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
c,axes,sites=pg.graph(a.species);oc,oa,os=prior.graph(a.species)
assert c==oc and [dataclasses.asdict(x)for x in axes[:len(oa)]]==[dataclasses.asdict(x)for x in oa] and sites[:len(os)]==os and len(axes)==len(oa)+2 and len(sites)==len(os)+12
skin=Skin(c,axes,a.species);assert skin.proof['fallback_overlapping_collars']==0 and skin.proof['connected_components']==1 and skin.proof['euler_characteristic']==2
new=axes[-2:];newids={x.id for x in new}
# The first attempted source donor at .25 was inside the collar. The new
# real sites must lie beyond the measured first actual branch ring.
assert all(s['station']>skin.start[s['axis']] for s in sites[-12:])
# Actual old stem and branch centerlines: new lateral envelope against all
# other actual axis segments, except its intentional parent trunk attachment.
mins={}
for branch in new:
 pnts=np.asarray(branch.points);rads=np.asarray(branch.radii);rr=max(rads);lo=pnts.min(0)-rr-.02;hi=pnts.max(0)+rr+.02;min_gap=1e6;nearest=None
 for other in axes:
  if other.id in (0,branch.id):continue
  q=np.asarray(other.points);r=np.asarray(other.radii);r0=max(r)
  if np.any(q.max(0)+r0<lo) or np.any(q.min(0)-r0>hi):continue
  q0=q[:-1];d=q[1:]-q0;den=np.sum(d*d,axis=1)
  for point,radius in zip(pnts,rads):
   u=np.clip(np.sum((point-q0)*d,axis=1)/den,0.,1.);v=q0+d*u[:,None]
   gap=np.linalg.norm(point-v,axis=1)-radius-(r[:-1]+u*(r[1:]-r[:-1]));i=int(np.argmin(gap))
   if gap[i]<min_gap:min_gap=float(gap[i]);nearest=other.id
 mins[branch.id]={'minimum_new_sampled_centerline_surface_gap_m':None if nearest is None else min_gap,'nearest_other_axis':nearest}
 assert min_gap>0,'new explicit lateral collides'
frames=shape_frames();tracks=pg.source_mounted_tracks(skin,axes,sites,a.species,frames)
# Exact complete section ray independently recomputed using actual cambial
# ring coordinates on the new ten visible source sites.
roots={x.id for x in axes if x.kind=='root'};skin.plans={i:p for i,p in skin.plans.items() if i in roots|newids|{0}};skin.descriptors=[x for x in skin.descriptors if x[0] in newids]
rings={}
for j,(i,k,z) in enumerate(skin.descriptors):rings.setdefault((i,k),[]).append((z,j))
complete={k:[j for _,j in sorted(v)]for k,v in rings.items() if len(v)==skin.plans[k[0]]['n']}
samples=0;lowest=1e9;highest=-1e9;visible={}
for f in frames:
 v=skin.positions(f);count=0
 for i,s in enumerate(sites[-12:],start=len(sites)-12):
  w=float(np.interp(f,*zip(*scale_rows(upper_individual_leaf_rows(s)))))
  if w<.08:continue
  count+=1;axis=s['axis'];u=s['station'];us=skin.plans[axis]['us'];l=max(k for aa,k in complete if aa==axis and us[k]<=u);h=min(k for aa,k in complete if aa==axis and us[k]>=u);t=(u-us[l])/(us[h]-us[l]) if h!=l else 0.
  poly=[pg.lerp(v[j],v[k],t)for j,k in zip(complete[(axis,l)],complete[(axis,h)])]
  cc=tuple(sum(x[n]for x in poly)/len(poly)for n in range(3));r=pg.individual_leaf_radial(s);y=pg.unit(pg.cross(pg.unit(s['tangent']),r));section=[(pg.dot(pg.sub(x,cc),r),pg.dot(pg.sub(x,cc),y))for x in poly]
  hits=[]
  for x,z in zip(section,section[1:]+section[:1]):
   if (x[1]<=0<=z[1] or z[1]<=0<=x[1]) and abs(z[1]-x[1])>1e-12:
    t=-x[1]/(z[1]-x[1]);hit=x[0]+(z[0]-x[0])*t
    if hit>0:hits.append(hit)
  assert hits
  mounted=pg.add(s['point'],dict(tracks[i])[f]);depth=min(hits)-pg.dot(pg.sub(mounted,cc),r)
  assert -.0002<=depth<=.003
  lowest=min(lowest,depth);highest=max(highest,depth);samples+=1
 visible[f]=count
assert samples>100 and visible[140]>=5
# source graph original ID proof; developmental limits.
cfg_proof=pg.metric_graph_proof(a.species)
report=dict(species=a.species,scope='Source only; explicit new lateral axes and original graph prefix unchanged; native verification and optical approval pending.',topology=skin.proof,old_axes_and_sites_exact=True,new_axis_ids=sorted(newids),new_axis_clearance=mins,new_actual_visible_leaf_ring_samples=samples,new_actual_leaf_inset_m=[lowest,highest],new_leaf_visible_at_dates=visible,metric_graph_proof=cfg_proof)
a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(a.species,report['new_axis_clearance'],samples,report['new_actual_leaf_inset_m'],[(f,visible[f])for f in (115,140,180)],flush=True)
