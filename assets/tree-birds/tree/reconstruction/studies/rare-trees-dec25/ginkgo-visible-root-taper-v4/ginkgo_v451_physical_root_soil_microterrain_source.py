"""True physical fine soil topography around the current root grade crossings.
The previous V44 pigment is not a geometry substitute. This separate source
retains original soil grid stations and coarse meadow, adds fine near-bole
stations, and grows shallow asymmetric crumb-bank material with real roots.
No native author or leaf-ground clearance acceptance is implied.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform,ground,digest,sha,need
AUDIT='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
def gradegrid(u):
 X,Y=np.meshgrid(u,u);g=.008*np.cos(.71*X+.48*Y)-.008+.026*np.sin(.14*X)*np.sin(.12*Y)-.016*(1-np.exp(-.22*(X*X+Y*Y)))
 return X,Y,g
def orig():
 return np.asarray([-220,-150,-98,-65,-43,-29,-19,-12,-9,-7,*np.linspace(-5.5,5.5,96),7,9,12,19,29,43,65,98,150,220],np.float32).astype(float)
def makegrid():
 u=orig();v=[]
 for a,b in zip(u[:-1],u[1:]):
  v.append(a)
  if a>=-1.8 and b<=1.8:v.extend(np.linspace(a,b,7)[1:-1])
 v.append(u[-1])
 return np.asarray(v,np.float32).astype(float)
def basis(u,roots,rings,V,age):
 X,Y,z=gradegrid(u);h=np.zeros_like(z);rows=[]
 for r in roots:
  idx=rings[r['id']];q=V[idx].astype(float);rel=q[:,:,2]-ground(q);crest=rel.max(1);c=q.mean(1)
  vis=np.flatnonzero(crest>.002)
  if not len(vis):continue
  k=int(vis[-1]);n=min(k+1,len(c)-1)
  if n==k:continue
  # True surface grade crossing along actual upper root ring segment.
  f=np.clip(crest[k]/max(crest[k]-crest[n],1e-8),0,1);p=(1-f)*c[k,:2]+f*c[n,:2]
  d=c[n,:2]-c[k,:2];d/=np.linalg.norm(d);perp=np.array([-d[1],d[0]])
  mature=np.clip((age-.34)/.45,0,1);mature=mature*mature*(3-2*mature)
  radius=np.linalg.norm(q[k]-c[k],axis=1).max()
  amp=min(.008,max(.0021,radius*.26))*mature
  # Two unequal shoulder banks, neither a raised straight ring nor burial
  # cover over the whole root. Native soil receives actual relief only.
  sideamp=[.74+.20*math.sin(r['phase']),.59+.26*math.cos(r['phase'])]
  for side,sa in zip((-1,1),sideamp):
   center=p-d*.011+side*perp*(radius*.59+.011);dx=X-center[0];dy=Y-center[1];U=dx*d[0]+dy*d[1];W=dx*perp[0]+dy*perp[1]
   rr=(U/(.055+radius*.5))**2+(W/(.026+radius*.22))**2
   blob=np.maximum(0,1-rr/5.0)**3
   irregular=.87+.13*np.sin(96*U+37*W+r['phase'])*np.sin(73*W-r['phase'])
   h=np.maximum(h,amp*sa*blob*irregular)
  rows.append({'root':r['id'],'actual_adjacent_ring_ids':[k,n],'true_toe_grade_xy_m':p.tolist(),'root_actual_radius_m':float(radius),'maximum_local_bank_amplitude_m':float(amp)})
 return h,rows
def bounds(u,G,P):
 x=P[...,0];y=P[...,1];i=np.clip(np.searchsorted(u,x,side='right')-1,0,len(u)-2);j=np.clip(np.searchsorted(u,y,side='right')-1,0,len(u)-2);a=(x-u[i])/(u[i+1]-u[i]);b=(y-u[j])/(u[j+1]-u[j])
 g00=G[j,i];g10=G[j,i+1];g01=G[j+1,i];g11=G[j+1,i+1]
 d1=np.where(a>=b,(1-a)*g00+(a-b)*g10+b*g11,(1-b)*g00+(b-a)*g01+a*g11)
 d2=np.where(a+b<=1,(1-a-b)*g00+a*g10+b*g01,(1-b)*g10+(a+b-1)*g11+(1-a)*g01)
 return np.minimum(d1,d2),np.maximum(d1,d2)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(sha(a.audit)==AUDIT and not a.out.exists(),'fresh exact root geometry source')
 proof=json.loads(a.audit.read_text());roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);need(roots==proof['root_plan'],'actual root plan')
 u=makegrid();old=orig();ids=np.searchsorted(u,old);need(np.array_equal(u[ids],old),'all original terrain grid stations exact')
 X,Y,z=gradegrid(u);xyz0=np.stack((X,Y,z),-1).astype(np.float32);out=[];prior=None;held=[]
 for i,age in enumerate(ages):
  V=transform(keys[i],age,roots);need(digest(V)==proof['changed_rows'][i]['new_full_sha256'],'actual V41 coordinates')
  h,rows=basis(u,roots,rings,V[used],age);xyz=xyz0.copy();xyz[:,:,2]=(z+h).astype(np.float32);actual=xyz[:,:,2].astype(float)
  checks=[]
  for rid,ri in rings.items():
   root=V[used][ri].astype(float);lo,hi=bounds(u,actual,root);clear=root[:,:,2]-hi;cover=root[:,:,2]-lo
   # Seed collapsed ring is at grade by design; require actual original
   # native geometry non-worsening, and physical terminal burial only once
   # the source baseline has an established distal positive diameter.
   d=2*np.max(np.linalg.norm(root[-1]-root[-1].mean(0),axis=1))
   old_tip=float((root[-1,:,2]-ground(root[-1])).max())
   buried=float(-cover[-1].max())
   if age>=.18:need(buried>.002,'actual developed terminal fully buried under either triangulation')
   else:need(buried>=-max(.00015,old_tip+.00015),'actual collapsed juvenile root original grade non-worsening')

   checks.append({'root':rid,'actual_terminal_min_burial_m':buried,'actual_original_analytic_tip_grade_m':old_tip,'actual_terminal_diameter_m':float(d),'visible_ring_count':int(np.count_nonzero(clear.max(1)>.002)),'last_visible_ring':int(np.flatnonzero(clear.max(1)>.002)[-1])if np.any(clear.max(1)>.002)else None})
  need(float(h.max())<=.008 and np.count_nonzero(h)>0 if age>.6 else float(h.max())<=.008,'small real shallow soil relief')
  if prior is not None:
   pa,pv,pg=prior;mid=.5*(pv+V[used]);terrain_mid=.5*(pg+actual);m=(age+pa)/2
   for rid,ri in rings.items():
    root=mid[ri].astype(float);lo,hi=bounds(u,terrain_mid,root);tip=float((root[-1,:,2]-lo[-1]).max());old_tip=float((root[-1,:,2]-ground(root[-1])).max())
    if (m>=.18 and tip>-.002)or(m<.18 and tip>max(.00015,old_tip+.00015)):held.append({'age':m,'axis':rid,'tip_m':tip,'original_analytic_tip_m':old_tip})
  prior=(age,V[used],actual)
  out.append({'age':age,'actual_new_root_shape_sha256':digest(V),'soil_xyz_sha256':digest(xyz),'actual_bank_source':rows,'actual_burial_checks_both_triangulations':checks,'max_actual_added_soil_height_m':float(h.max()),'raised_grid_vertices':int(np.count_nonzero(h>1e-6))})
 j={'schema':'anuxeve.ginkgo.v451.actual-root-contact-fine-physical-soil-source','source_v41_root_proof_sha256':AUDIT,'source_original_grid_station_count':len(old),'refined_grid_station_count':len(u),'original_stations_exact_xy':True,'outside_near_grid_retained':True,'new_near_grid_spacing_m':float(max(np.diff(u[(u>=-1.7)&(u<=1.7)]))),'rows':out,'actual_midpoint_holds':held,'scope':'Source coordinate and both actual alternate triangle grade tests. Age-specific physically shallow asymmetric root shoulder banks; not a texture trick. Native author, interpolated deformation/leaf ground reseating and visual stock pending.'}
 a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(u),max(x['max_actual_added_soil_height_m']for x in out),len(held));need(not held,'actual 19 midpoint physical soil burial unchanged')
if __name__=='__main__':main()
