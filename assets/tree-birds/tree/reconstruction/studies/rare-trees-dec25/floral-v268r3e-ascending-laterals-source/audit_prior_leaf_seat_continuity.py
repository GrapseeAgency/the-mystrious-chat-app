"""Old R3b source leaf geodesic/radial mount quality after local welded
branch addition, with same graph ID and actual candidate ring ray."""
import argparse,sys,math,json,importlib.util
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.candidate.resolve()))
import plant_graph as pg
from native_anatomy import shape_frames
from vascular_skin_final import Skin
from animation_plan import upper_individual_leaf_rows,scale_rows
import numpy as np
spec=importlib.util.spec_from_file_location('older_continuity_graph',a.previous/'plant_graph.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
c,axes,sites=pg.graph(a.species);co,ao,so=old.graph(a.species)
frames=shape_frames();n=Skin(c,axes,a.species);o=Skin(co,ao,a.species)
nt=pg.source_mounted_tracks(n,axes,sites,a.species,frames);ot=old.source_mounted_tracks(o,ao,so,a.species,frames)
existing=[(i,s)for i,s in enumerate(so)if s.get('individual_upper')]
assert len(existing)==26 and all(sites[i]==s for i,s in existing)
hosts={s['axis']for i,s in existing};roots={x.id for x in axes if x.kind=='root'};n.plans={i:q for i,q in n.plans.items() if i in hosts|roots|{0}};n.descriptors=[x for x in n.descriptors if x[0] in hosts]
ring={}
for j,(i,k,z)in enumerate(n.descriptors):ring.setdefault((i,k),[]).append((z,j))
complete={key:[j for z,j in sorted(v)]for key,v in ring.items()if len(v)==n.plans[key[0]]['n']}
drifts=[];holds=[];samples=0;lob=1e9;hib=-1e9
for f in frames:
 v=n.positions(f)
 for i,s in existing:
  w=float(np.interp(f,*zip(*scale_rows(upper_individual_leaf_rows(s)))))
  if w<.08:continue
  axis=s['axis'];u=s['station'];us=n.plans[axis]['us'];l=max(k for aa,k in complete if aa==axis and us[k]<=u);h=min(k for aa,k in complete if aa==axis and us[k]>=u);t=(u-us[l])/(us[h]-us[l])if h!=l else 0.
  poly=[pg.lerp(v[j],v[k],t)for j,k in zip(complete[(axis,l)],complete[(axis,h)])];cc=tuple(sum(x[z]for x in poly)/len(poly)for z in range(3))
  r=pg.individual_leaf_radial(s);y=pg.unit(pg.cross(pg.unit(s['tangent']),r));sec=[(pg.dot(pg.sub(x,cc),r),pg.dot(pg.sub(x,cc),y)) for x in poly];hits=[]
  for x,z in zip(sec,sec[1:]+sec[:1]):
   if (x[1]<=0<=z[1] or z[1]<=0<=x[1]) and abs(z[1]-x[1])>1e-12:
    k=-x[1]/(z[1]-x[1]);hit=x[0]+(z[0]-x[0])*k
    if hit>0:hits.append(hit)
  if not hits:holds.append([i,f,'missing ray']);continue
  off=dict(nt[i])[f];oldoff=dict(ot[i])[f];drift=math.dist(off,oldoff)
  drifts.append((drift,i,f));depth=min(hits)-pg.dot(pg.sub(pg.add(s['point'],off),cc),r);lob=min(lob,depth);hib=max(hib,depth);samples+=1
  if not -.0002<=depth<=.003:holds.append([i,f,depth])
report=dict(species=a.species,old_individual_site_ids_and_graph_exact=True,existing_visible_actual_source_ring_samples=samples,new_petiole_inset_m=[lob,hib],candidate_changed_ring_owner_max_source_drift_m=max(drifts)[0],worst_site_frame=list(max(drifts)[1:]),candidate_ring_holds=holds,scope='Source-only raw ring continuity after new lateral collar topology; no Blender or rendered pixel check')
a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(report,flush=True);assert not holds
