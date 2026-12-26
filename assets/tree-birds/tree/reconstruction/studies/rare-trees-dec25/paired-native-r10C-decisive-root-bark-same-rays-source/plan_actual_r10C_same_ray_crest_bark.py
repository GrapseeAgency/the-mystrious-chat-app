#!/usr/bin/env python3
"""One marked root-crest + trunk material ROI, actual original optical rays,
same prior scene/camera and pinned root cap source. No native operation."""
import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;J=B/'paired-native-r10C-first-year-true-donor-root-clear-source-study';sys.path.insert(0,str(J))
from actual_first_cycle_native_clock_donor_direct_root_clear import *
P=Path(__file__).resolve().parent
def unit(x):return x/np.linalg.norm(x)
def run(k):
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);bank,raw=actual(k,[19]);old=bank[19];nv=len(old)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,_,_,_,_,_=layout(roots,old[:nv],off,flat,roles);new,detail=reshape(old,roots,params,1.);certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());assert not cert['failures']and digest(new)==cert['actual_all39_source_keys'][-1]['actual_new_candidate_source_key_or_midpoint_sha256']
 cfg=json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes());oldplan=json.loads((B/cfg['input_files']['projection']['path']).read_bytes());p=json.loads((B/cfg['input_files']['plan']['path']).read_bytes())['species'][k]['shots']['adult-root-front'];prev=json.loads((B/cfg['input_files']['previous_receipt']['path']).read_bytes());original=oldplan['actual_original_R8L_geometry_diagnostic_crop'];base=np.asarray(original);oldpixels=prev['width']*prev['height']*prev['samples'];full=np.asarray([768,512]);cam=prev['camera'];eye=np.asarray(cam['location']);f=unit(np.asarray(p['target'])-eye);u=unit(np.cross(f,[0.,0.,1.]));z=unit(np.cross(u,f));lens=cam['lens_mm']
 def project(q):
  d=q-eye;depth=d@f;return np.column_stack((.5+(d@u)/(depth*(24/lens)*768/512),.5+(d@z)/(depth*(24/lens))))*full,depth
 def bounds(ids):
  pts=np.concatenate((old[ids],new[ids])).astype(float);pix,dep=project(pts);return pix.min(0),pix.max(0),float(dep.mean())
 rootb=[]
 for kind,record in [('original',x)for x in roots]+[('new_direct_side',x)for x in params]:
  axis=record['axis'];r=np.asarray(record['rings']if kind=='original'else record['new_ring_ids'],np.int32);ix=r.ravel();q=old[ix];p0=new[ix];above=(np.maximum(q[:,2]-grade(q[:,0],q[:,1]),p0[:,2]-grade(p0[:,0],p0[:,1]))>.0008);changed=np.any(q!=p0,axis=1);sel=ix[above&changed];allsec=[]
  for j,i0 in enumerate(r):
   if np.any(np.isin(i0,sel)):allsec.extend(i0.tolist())
  if len(sel)<3:continue
  # Include all actually changed and potentially exposed crest vertices
  # and unchanged nearby crown points of these actual physical sections,
  # excluding deep buried vertices from the optical target.
  ix=np.unique(allsec);q=old[ix];p0=new[ix];vis=np.maximum(q[:,2]-grade(q[:,0],q[:,1]),p0[:,2]-grade(p0[:,0],p0[:,1]))>.0008;ix=ix[vis];mn,mx,de=bounds(ix);rootb.append({'kind':kind,'axis':axis,'visible_candidate_target_ids':ix.tolist(),'exposed_changed_target_ids':sel.tolist(),'projected_old_and_new_min_px':mn.tolist(),'projected_old_and_new_max_px':mx.tolist(),'mean_physical_depth_m':de})
 trunkids=trunk.ravel();trunkids=trunkids[trunkids>=0];trunkb=[]
 for lo,hi in ((.30,.49),(.26,.49),(.25,.55),(.34,.52),(.30,.58)):
  ids=trunkids[(old[trunkids,2]>=lo)&(old[trunkids,2]<hi)];mn,mx,de=bounds(ids);trunkb.append({'height_m':[lo,hi],'target_ids':ids.tolist(),'old_and_new_min_px':mn.tolist(),'old_and_new_max_px':mx.tolist()})
 # Candidate physical composition: include two complete changed exposed
 # root sections (one original, one real independent lateral if possible)
 # and original lower bark body. No root visibility inference from projection.
 scored=[]
 for r in rootb:
  if r['kind']!='original':continue
  for l in rootb:
   if l['kind']!='new_direct_side':continue
   for t in trunkb:
    mn=np.min(np.asarray([r['projected_old_and_new_min_px'],l['projected_old_and_new_min_px'],t['old_and_new_min_px']]),axis=0);mx=np.max(np.asarray([r['projected_old_and_new_max_px'],l['projected_old_and_new_max_px'],t['old_and_new_max_px']]),axis=0);crop=np.r_[np.floor(mn-9),np.ceil(mx+9)].astype(int);size=crop[2:]-crop[:2];inside=np.all(crop[:2]>=base[:2])and np.all(crop[2:]<=base[2:]);frac=np.prod(size)*16/oldpixels
    if inside and frac<=.83 and len(t['target_ids'])>=8:
     # Closest actual original front source plus closest available true
     # lateral, more changed source crest targets; no camera optimizations.
     scored.append((r['mean_physical_depth_m']+.45*l['mean_physical_depth_m']-.001*(len(r['exposed_changed_target_ids'])+len(l['exposed_changed_target_ids'])),float(frac),r,l,t,crop,size))
 if not scored:print(k,'no bounded complete two-target crop',[(q['axis'],q['kind'],q['projected_old_and_new_min_px'],q['projected_old_and_new_max_px'],q['mean_physical_depth_m'])for q in rootb],[(t['height_m'],t['old_and_new_min_px'],t['old_and_new_max_px'],len(t['target_ids']))for t in trunkb],flush=True);return
 _,frac,r,l,t,crop,size=min(scored,key=lambda x:(x[0],x[1]));targets=np.unique(np.asarray(r['visible_candidate_target_ids']+l['visible_candidate_target_ids']+t['target_ids'],np.int32));s={'old_native_camera':cam,'old_full_integer_ray_lattice':[768,512],'old_broad_root_geometry_crop':original,'new_roi_integer_bottom_origin_exclusive':crop.tolist(),'new_roi_pixels':size.tolist(),'samples':16,'sample_ray_proxy_fraction_of_earlier_8spp_broad_native':frac,'actual_original_root_target':r,'actual_direct_lateral_root_target':l,'actual_original_lower_trunk_target':t,'native_target_vertex_ids':targets.tolist(),'native_target_margin_px':9,'actual_R8L_old_source_key_sha256':digest(old),'actual_proved_R10C_new_source_key_sha256':digest(new),'actual_R10C_source_gate_sha256':sha(certfile),'actual_previous_broad_native_receipt_sha256':sha(B/cfg['input_files']['previous_receipt']['path']),'actual_old_bark_band_plan_sha256':sha(B/cfg['input_files']['projection']['path']),'scope':'Same physical f506 original lens and existing original pixel-ray lattice; new target crop includes an actual front original changing cap, independent changing lateral root body and lower trunk bark. Potential exposed source vertices, no inferred raster occlusion. Sixteen samples, bounded work proxy; OIDN border context differs and old broad source8spp. No new native capture or art signoff.'};q=P/f'{k}-R10C-Decisive-Root-Crest-Bark-Original-Ray-Plan.json';q.open('x').write(json.dumps(s,sort_keys=True,indent=2)+'\n');print(k,sha(q),r['axis'],l['axis'],crop.tolist(),size.tolist(),frac,flush=True)
if __name__=='__main__':run(sys.argv[1])
