#!/usr/bin/env python3
"""Read actual current native + source-derived R10C same living root
topology and evaluate exposed physical shoulder folds and local source
curvature in the exact observed original f506 optical ROI. New candidate
not authored or rendered. Screens coarse non-manifold/role boundaries."""
import json,sys,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;J=B/'paired-native-r10C-first-year-true-donor-root-clear-source-study';sys.path.insert(0,str(J))
from actual_first_cycle_native_clock_donor_direct_root_clear import *
from r5_root_section_support import physical_frame
from root_crest_true_exposed_taper import section
P=Path(__file__).resolve().parent
def unit(x):return x/np.linalg.norm(x)
def run(k):
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);rawbank,native=actual(k,[19]);v0=rawbank[19];oldnv=len(v0)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,nv=layout(roots,v0[:oldnv],off,flat,roles);v,_=reshape(v0,roots,params,1.);certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());assert digest(v)==cert['actual_all39_source_keys'][-1]['actual_new_candidate_source_key_or_midpoint_sha256'];P0=B/'paired-native-r10C-decisive-root-bark-same-rays-source';p=P0/f'{k}-R10C-Decisive-Root-Crest-Bark-Original-Ray-Plan.json';roi=json.loads(p.read_bytes());assert roi['actual_proved_R10C_new_source_key_sha256']==digest(v);cam=roi['old_native_camera'];shot=json.loads((B/json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes())['input_files']['plan']['path']).read_bytes())['species'][k]['shots']['adult-root-front'];eye=np.asarray(cam['location']);f=unit(np.asarray(shot['target'])-eye);u=unit(np.cross(f,[0.,0.,1.]));z=unit(np.cross(u,f));lens=cam['lens_mm'];crop=np.asarray(roi['new_roi_integer_bottom_origin_exclusive'])
 def project(q):
  d=q-eye;dp=d@f;return np.column_stack((.5+(d@u)/(dp*(24/lens)*768/512),.5+(d@z)/(dp*(24/lens))))*np.asarray([768,512])
 owner={};sections=[]
 for typ,q in [('original',r)for r in roots]+[('true_lateral',p)for p in params]:
  ids=np.asarray(q['rings']if typ=='original'else q['new_ring_ids'],np.int32);x=v[ids].astype(float);old=v0[ids].astype(float);cen,st,d,s,L,H=physical_frame(x);line=[]
  for j in range(len(ids)):
   item=section(x[j],cen[j],s[j])[0];line.append({'station':j,'centre_m':cen[j].tolist(),'cross_section':item,'source_ring_vertex_count':len(ids[j]),'source_root_ids':ids[j].tolist()})
   for n in ids[j]:owner[int(n)]=(typ,int(q['axis']),j)
  sections.append({'kind':typ,'axis':int(q['axis']),'stations':line})
 tv=trunk.ravel();tv=tv[tv>=0];forbidden=set(int(x)for x in hosts);basal=tv[v[tv,2]<.85];mask=np.zeros(nv,bool);mask[np.r_[rids,np.arange(oldnv,nv),basal]]=True;selected=np.flatnonzero(np.add.reduceat(mask[F0].astype(np.int8),O0[:-1])>=2);edges={};normal={}
 def polygon_normal(q):
  c=q.mean(0);n=np.sum(np.cross(q-c,np.roll(q,-1,axis=0)-c),axis=0);return unit(n)if np.linalg.norm(n)>1e-14 else np.zeros(3)
 for i in selected:
  ids=F0[O0[i]:O0[i+1]];q=v[ids].astype(float);normal[int(i)]=polygon_normal(q)
  for a,b in zip(ids,np.roll(ids,-1)):edges.setdefault(tuple(sorted((int(a),int(b)))),[]).append(int(i))
 rows=[]
 for (a,b),ff in edges.items():
  if len(ff)!=2 or not (mask[a]and mask[b]):continue
  xyz=v[[a,b]].astype(float);mid=xyz.mean(0);ground=float(grade(mid[0],mid[1]));length=float(np.linalg.norm(xyz[0]-xyz[1]));ex=float(mid[2]-ground);N=np.asarray([normal[x]for x in ff]);n=N.mean(0);F=eye-mid
  if ex<=.0005 or length<.002 or np.linalg.norm(n)<1e-10:continue
  angle=float(np.degrees(np.arccos(np.clip(N[0]@N[1],-1.,1.))));pr=project(xyz);within=np.all(pr.min(0)>=crop[:2]-1.)and np.all(pr.max(0)<=crop[2:]+1.);view=float(n@F/(np.linalg.norm(n)*np.linalg.norm(F)));owner0=owner.get(a,('trunk',-1,-1));owner1=owner.get(b,('trunk',-1,-1));rows.append({'edge':[a,b],'face_ids':ff,'angle_between_native_polygon_normals_degrees':angle,'edge_length_m':length,'actual_midpoint_above_grade_m':ex,'old_current_source_position_midpoint_m':mid.tolist(),'projected_exact_original_ray_midpoint_px':pr.mean(0).tolist(),'same_actual_crop_source_region':bool(within),'potential_camera_facing':view,'original_actual_root_ring_owners':[owner0,owner1],'old_plant_host_address_on_edge':bool(a in forbidden or b in forbidden)})
 cand=[r for r in rows if r['same_actual_crop_source_region']and r['potential_camera_facing']>.02];cand.sort(key=lambda q:q['angle_between_native_polygon_normals_degrees'],reverse=True);angles=np.asarray([q['angle_between_native_polygon_normals_degrees']for q in cand]);summary={'actual_potential_visible_source_edges':len(cand),'median_degrees':float(np.median(angles)),'p90_degrees':float(np.quantile(angles,.9)),'actual_gt50_degrees':int(np.sum(angles>50.)),'actual_gt70_degrees':int(np.sum(angles>70.))}
 d={'species':k,'actual_verified_R10C_adult_source_sha256':digest(v),'actual_R10C_same_root_tri_source_proof_sha256':sha(certfile),'actual_R10C_same_optical_target_source_plan_sha256':sha(p),'actual_root_topology_faces':len(selected),'actual_source_original_root_and_new_lateral_ring_sections':sections,'actual_potential_original_camera_exposed_source_angular_seams':summary,'actual_root_crop_sorted_high_angle_edge_witnesses':cand[:80],'scope':'Source geometric angular fold census of same actual R10C rooted same individual with projected possible f506 camera-facing native polygon normals (not pixel visibility). Existing root geometry/grade/old actual crop unchanged. A later physically smoother local source geometry must preserve root physical depth, original root collars and host/clock.'};q=P/f'{k}-Actual-R10C-Root-Collar-Angular-Source-Surface-Census.json';q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,sha(q),summary,[(r['edge'],round(r['angle_between_native_polygon_normals_degrees'],2),r['original_actual_root_ring_owners'])for r in cand[:8]],flush=True)
if __name__=='__main__':run(sys.argv[1])
