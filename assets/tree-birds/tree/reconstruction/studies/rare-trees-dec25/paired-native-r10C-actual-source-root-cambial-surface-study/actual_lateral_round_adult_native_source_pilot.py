#!/usr/bin/env python3
"""Adult source pilot: same original R10C two physically joined lateral root
bodies, actual geometric rounded interpolation of six angular facets and
axial shoulders. All exact existing source IDs and prior topology retained
as unchanged original prefix, local/global triangle and physical section
gates for new candidate. No native/render."""
from pathlib import Path
import json,sys,math
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;J=B/'paired-native-r10C-first-year-true-donor-root-clear-source-study';sys.path.insert(0,str(J))
from actual_first_cycle_native_clock_donor_direct_root_clear import *
from actual_r7_root_strip_source_pilot import fan_triangles,screen_with_prepared,screen,face_topology
from actual_lateral_cambial_round_surface import topology,points,edges,need
from r5_root_section_support import physical_frame
from root_crest_true_exposed_taper import section
P=Path(__file__).resolve().parent

def normals(x,O,F,ids):
 out={};E={}
 for a in ids:
  f=F[O[a]:O[a+1]].tolist();q=x[f].astype(float);c=q.mean(0);n=np.sum(np.cross(q-c,np.roll(q-c,-1,axis=0)),axis=0);L=np.linalg.norm(n)
  if L<1e-13:continue
  out[int(a)]=n/L
  for e in edges(f):E.setdefault(e,[]).append(int(a))
 return out,E
def angle(n,e,a):
 q=e.get(a,[])
 if len(q)!=2:return None
 return float(np.degrees(np.arccos(np.clip(n[q[0]]@n[q[1]],-1.,1.))))
def metrics(old,new,O,F,top,target):
 fo=np.asarray(top['original_root_faces'],np.int32);n0,E0=normals(old,O,F,np.unique(top['old_face_id'][top['new_changed_faces']]))
 n1,E1=normals(new,top['O'],top['F'],top['new_changed_faces']);rows=[];target_edges={tuple(x['edge']):x for x in target['actual_root_crop_sorted_high_angle_edge_witnesses'] if tuple(x['edge'])in top['edge_to_index']}
 for e,m in top['edge_to_index'].items():
  if e not in E0:continue
  p=old[list(e)].astype(float);q=p.mean(0);l=np.linalg.norm(p[0]-p[1])
  if q[2]-grade(q[0],q[1])<=.0005 or l<.002:continue
  a=angle(n0,E0,e);b=angle(n1,E1,tuple(sorted((e[0],m))));c=angle(n1,E1,tuple(sorted((e[1],m))))
  if a is None or b is None or c is None:continue
  rows.append({'actual_old_source_edge':list(e),'old_polygon_dihedral_deg':a,'new_two_source_subedge_dihedrals_deg':[b,c],'new_worst_deg':max(b,c),'actual_old_R10C_exposed_edge_midpoint':q.tolist(),'same_actual_crop_source_edge':e in target_edges})
 sel=[r for r in rows if r['same_actual_crop_source_edge']and r['old_polygon_dihedral_deg']>40.];allhigh=[r for r in rows if r['old_polygon_dihedral_deg']>40];need(len(sel)>0 and len(allhigh)>0,'real actual measured exposed severe polygon geometry edges')
 after=[r['new_worst_deg']for r in sel];before=[r['old_polygon_dihedral_deg']for r in sel];a2=[r['old_polygon_dihedral_deg']for r in allhigh];b2=[r['new_worst_deg']for r in allhigh];allnew=[]
 for e,ii in E1.items():
  if len(ii)!=2:continue
  pts=new[list(e)].astype(float);q=pts.mean(0)
  if q[2]-grade(q[0],q[1])>.0005 and np.linalg.norm(pts[0]-pts[1])>=.002:allnew.append(angle(n1,E1,e))
 return {'actual_same_old_roi_high_crease_edges':sel,'actual_old_all_exposed_high_edges':allhigh,'actual_all_old_exposed_source_edge_witnesses':rows,'actual_old_roi_high_max_deg':max(before),'actual_new_roi_high_max_deg':max(after),'actual_old_roi_high_mean_deg':float(np.mean(before)),'actual_new_roi_high_mean_deg':float(np.mean(after)),'actual_old_full_high_p90_deg':float(np.quantile(a2,.9)),'actual_new_full_high_p90_deg':float(np.quantile(b2,.9)),'actual_new_all_exposed_source_edges_p90_deg':float(np.quantile(allnew,.9)),'actual_new_all_exposed_source_edges_max_deg':max(allnew)}
def physical(old,new,params,top):
 rows=[];valid=True
 for p,rr in zip(params,top['root_rings12']):
  oldids=np.asarray([p['boundary'],*p['new_ring_ids']],np.int32);newids=np.asarray(rr,np.int32);v=old[oldids].astype(float);q=new[newids].astype(float);cen,st,d,s,L,H=physical_frame(v)
  for j in range(len(v)):
   a=section(v[j],cen[j],s[j])[0];b=section(q[j],cen[j],s[j])[0];ok=abs(a['crest']-b['crest'])<=.0021 and b['bottom']<=a['bottom']+.0012 and b['body_height']>=a['body_height']-.0014 and b['body_width']>=a['body_width']-.0014 and b['body_width']<=a['body_width']*1.18+.0015 and b['width']<=a['width']*1.22+.0025 and b['width']>=a['width']-.0025 and (b['crossings']==a['crossings']or abs(a['crest'])<.0015);valid=bool(valid and ok);rows.append({'actual_original_parent_axis':p['axis'],'actual_root_station':j-1,'old_original_six_sides':a,'new_physical_twelve_side_surface':b,'actual_root_grade_and_body_gate':bool(ok)})
 return rows,valid

def run(k):
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);r0,raw=actual(k,[19]);old0=r0[19];oldnv=len(old0)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,nv=layout(roots,old0[:oldnv],off,flat,roles);old,_=reshape(old0,roots,params,1.);certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());assert digest(old)==cert['actual_all39_source_keys'][-1]['actual_new_candidate_source_key_or_midpoint_sha256'];cens=P/f'{k}-Actual-R10C-Root-Collar-Angular-Source-Surface-Census.json';t=json.loads(cens.read_bytes());assert t['actual_verified_R10C_adult_source_sha256']==digest(old)
 top=topology(O0,F0,M0,aff,params,nv);ft=face_topology(top['O'],top['F']);need(ft['nonmanifold_edges']==ft['winding_bad']==0 and ft['vertices']==top['newnv'],'actual local conforming native root welded topology; no open seam');alltri,allf=fan_triangles(top['O'],top['F']);ch=np.arange(nv,top['newnv'],dtype=np.int32);lt,lf=local_face_triangles(top['newnv'],top['O'],top['F'],np.r_[rids,np.arange(oldnv,top['newnv'])],trunk[:10][trunk[:10]>=0]);tests=[];passing=[]
 for force in (.42,.62,.82,1.):
  new,pr=points(old,params,top,1.,force);need(np.array_equal(new[:nv],old)and np.array_equal(old[hosts],new[hosts]),'actual exact every original root, crown, source leaf host and old geometry preserved')
  m=metrics(old,new,O0,F0,top,t);physical_rows,ok=physical(old,new,params,top);print(k,force,m['actual_old_roi_high_max_deg'],m['actual_new_roi_high_max_deg'],m['actual_old_full_high_p90_deg'],m['actual_new_full_high_p90_deg'],ok,flush=True)
  promising=ok and m['actual_new_roi_high_max_deg']<m['actual_old_roi_high_max_deg']*.90 and m['actual_new_full_high_p90_deg']<m['actual_old_full_high_p90_deg']*.95
  row={'actual_rounded_surface_strength':force,'actual_new_adult_candidate_sha256':digest(new),'actual_source_new_curved_vertex_placement':pr,'actual_geometric_normal_measurements':m,'actual_native_root_grade_body_physical_sections':physical_rows,'actual_physical_gate':ok,'actual_optically_relevant_geometry_gate':promising}
  if promising:
   lc=screen(new,lt,lf);gg=screen_with_prepared(new,alltri,allf,ch)if lc['strict_nonadjacent_cross_pairs']==0 else None;row['actual_local_raw_strict']=lc;row['actual_global_changed_new_source_raw_strict']=gg
   if gg and gg['strict_cross_pairs']==0:passing.append(row)
  tests.append(row)
 selected=min(passing,key=lambda q:(q['actual_geometric_normal_measurements']['actual_new_roi_high_max_deg'],q['actual_geometric_normal_measurements']['actual_new_full_high_p90_deg']))if passing else None
 d={'schema':'anuxeve.rare-tree.actual-R10C-lateral-root-real-curved-conforming-source-pilot.v1','species':k,'actual_R10C_source_adult_sha256':digest(old),'actual_R10C_source_taper_gate_sha256':sha(certfile),'actual_angular_source_census_sha256':sha(cens),'actual_original_topology_sha256':{'offset':digest(O0),'indices':digest(F0),'roles':digest(M0)},'actual_new_conforming_topology_sha256':{'offset':digest(top['O']),'indices':digest(top['F']),'roles':digest(top['M'])},'actual_new_topology_native_manifold_winding':ft,'actual_new_local_mid_source_vertices':len(ch),'actual_original_geometry_prefix_vertices':nv,'actual_existing_socket_edges_split_geometrically_straight':top['original_parent_boundary_edges'],'actual_new_real_root_tube_12_sides':top['root_rings12'],'actual_geometric_candidate_strengths':tests,'actual_selected_candidate_strength':None if not selected else selected['actual_rounded_surface_strength'],'actual_selected_adult_candidate_sha256':None if not selected else selected['actual_new_adult_candidate_sha256'],'accepted_for_independent_all39_source_gate':bool(selected),'scope':'Actual same two real lateral-root welds, old source positions and original centerline/burial preserved, genuine inserted curved root surface points instead of six-sided polygon flats. Source only, actual stock/close optics and native new all-age physical field work remain.'};q=P/f'{k}-Actual-R10C-Lateral-Root-Real-Curved-Conforming-Surface-Adult-Pilot.json';q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,sha(q),bool(selected),d['actual_selected_candidate_strength'],flush=True)
if __name__=='__main__':run(sys.argv[1])
