#!/usr/bin/env python3
"""Actual R9B first-cycle native source stored Bezier clock and exact native
original donor mesh geometry. For both actual current native root and proved
R10C tapered root, conservatively clear EVERY age interval in leaf's first
settled persistence using source-linear swept root faces + true original wind
envelope and exact entire donor triangle/terrain Lipschitz source bound.
Stable nursery/juvenile original host and row identity unchanged. No native."""
from pathlib import Path
import sys,json,math
from types import SimpleNamespace
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;FIRST=B/'paired-native-r10C-first-cycle-actual-clock-source-study';W=B/'paired-native-r7-direct-original-root-fork-source-study';Q=B/'paired-native-r8L-live-petiole-composed-source-study';C=B/'paired-native-r8L-root-cross-section-source-study';O=B/'paired-native-r8L-stratified-live-bark-source-study/r9B-distinct-actual-bark-same-original-rays-source';J=B/'first-cycle-juvenile-r6-current-lineage-source-v2-clear-ground-study';F=B/'paired-native-r6-mature-litter-physical-seat-source-study';sys.path[:0]=[str(FIRST),str(P),str(J),str(F),str(Q),str(W),str(C),str(B/'paired-native-r7-curved-true-root-surface-source-study'),str(B/'paired-petiole-living-seats-variable-source-study'),str(B/'paired-r5-rounded-buttress-source-study'),str(B/'paired-r6-real-rounded-root-grade-source-study'),str(B/'grounded-cambial-pair-v52-v41-source')]
sys.path.insert(0,str(B/'paired-primary-collar-birth-seat-c1-source-study'))
import paired_primary_collar_stock_zstd as stock_native_read_only_zstd
sys.modules['zstandard']=stock_native_read_only_zstd
from read_actual_r8L_direct_root_native_keys import actual
from actual_petiole_lifetime_frame_source import read_inputs,AGES,rot
from grounded_root_relief import source_arrays,grade
from r6_living_side_root_body_v2 import soil_grid,soil_floor_bounds
from r6_actual_mature_donor_ground_contact_source_v2 import floor_lipschitz,donor_diameter
from first_cycle_native_true_ground_contact_clear import cell_bound
from juvenile_organ_plan import key_pos
from native_actual_scene_clock_evaluate import clock
from direct_original_root_fork_geometry_v4 import layout
from exact_local_crossing import local_face_triangles
from actual_r6_mature_litter_donor_floor_census import digest,sha,sm

def union_sweeps(keys,tri,spec,u,grid):
 out=[]
 for i in range(1,len(AGES)):
  a,b=AGES[i-1],AGES[i];q=keys[i-1][tri].astype(float);r=keys[i][tri].astype(float);p=np.concatenate((q,r),axis=1);top=p[:,:,2].max(1);z=np.maximum(top,0.);wf=1.09*(.28*np.clip(z/spec['height'],0.,1.)**1.72+.046*sm(.08,1.65,z)*(1.-sm(.23,.53,a)));lo=p[:,:,:2].min(1)-wf[:,None]-.002;hi=p[:,:,:2].max(1)+wf[:,None]+.002;low=cell_bound(u,grid,lo,hi,'min');ok=top>low-.0003;out.append((a,b,lo[ok],hi[ok],top[ok]))
 return out

def settle(row,adult_keys,source_sweep,age,spec,u,grid,L,coords,faces):
 ph=float(np.float32(row['phase']));scale=float(np.float32(row['scale']));drop=spec['fall_base']+ph*spec['fall_spread'];duration=spec['fall_time']*(.76+.24*ph);start=age(drop+duration);fade=age(1.32);begin=age(drop);need=float(row['birth_age'])+.042
 assert row['source_kind']=='nursery-existing' or begin>=need,'actual original first-cycle donor fully grown before its natural fall and same settled original scale';v=(coords.astype(float)@rot(np.asarray([[.14*np.sin(ph),.12*np.sin(ph*13.),math.tau*ph]]))[0].T)*scale;D=donor_diameter(coords,faces);xy=np.asarray(row['land'][:2],float);host=key_pos(adult_keys,start,np.asarray([row['host'],row['opposite']],np.int32));travel=xy-host[0,:2]
 if np.linalg.norm(travel)<1e-8:travel=host[0,:2]-host[1,:2]
 travel/=max(np.linalg.norm(travel),1e-12);relevant=[q for q in source_sweep if q[0]<=fade+1e-5 and q[1]>=start-1e-5 and len(q[2])];assert relevant;mn=np.min(np.stack([q[2].min(0)for q in relevant]),axis=0)-.003;mx=np.max(np.stack([q[3].max(0)for q in relevant]),axis=0)+.003
 def check(site):
  z=np.asarray(site,np.float32).astype(float);C=v[:,:2]+z;lo=C.min(0)-.00025;hi=C.max(0)+.00025;floor=float(cell_bound(u,grid,np.asarray([lo]),np.asarray([hi]),'max')[0]);tops=[]
  for t0,t1,L0,H0,top in relevant:
   ok=np.all((lo<=H0)&(hi>=L0),axis=1)
   if np.any(ok):tops.append(float(top[ok].max()))
  maxroot=max(tops,default=-1.);_,physical_floor=soil_floor_bounds(C[:,0],C[:,1]);physical_height=float(np.float32(np.max(physical_floor-v[:,2])+L*D*scale+.00035));true_min=float(v[:,2].min()+physical_height);return maxroot<=true_min-.00010,z,C,maxroot,floor
 safe=False;why='existing first-cycle intended true source fall drift';
 for step in (0.,.025,.05,.075,.10,.125,.15,.20,.25):
  ok,cc,C,top,floor=check(xy+step*travel)
  if ok:safe=True;break
 if not safe:
  why='nearest locally clear true swept root body deflection';out=xy-(mn+mx)*.5;out/=max(np.linalg.norm(out),1e-12);out=out if np.linalg.norm(out)>.5 else travel;dirs=[]
  for a in (0.,.55,-.55,1.05,-1.05,1.55,-1.55,math.pi):
   cs,sn=math.cos(a),math.sin(a);dirs.append(np.asarray((cs*out[0]-sn*out[1],sn*out[0]+cs*out[1])))
  for step in (.08,.13,.19,.26,.34,.43,.55,.68,.82):
   for d in dirs:
    ok,cc,C,top,floor=check(xy+step*d)
    if ok:safe=True;break
   if safe:break
 if not safe:
  why='minimum conservative full root-sweep bounding exit';l=v[:,:2].min(0);h=v[:,:2].max(0);options=[np.asarray([mn[0]-(xy[0]+h[0])-.012,0.]),np.asarray([mx[0]-(xy[0]+l[0])+.012,0.]),np.asarray([0.,mn[1]-(xy[1]+h[1])-.012]),np.asarray([0.,mx[1]-(xy[1]+l[1])+.012])];delta=min(options,key=lambda v:np.linalg.norm(v));ok,cc,C,top,floor=check(xy+delta);safe=ok
 shift=float(np.linalg.norm(cc-xy));assert safe and shift<=1.25,'actual continuous old/new root-sweep nearby clear real soil source, no arbitrary far seat'
 _,F=soil_floor_bounds(C[:,0],C[:,1]);need=float(np.max(F-v[:,2])+L*D*scale+.00035);seat=np.asarray([cc[0],cc[1],need],np.float32);C0=v[:,:2]+seat[:2].astype(float);_,F0=soil_floor_bounds(C0[:,0],C0[:,1]);gap=float(np.min(v[:,2]+float(seat[2])-F0));assert gap>=L*D*scale+.00034 and check(seat[:2])[0],'actual original full physical donor triangles and entire root-sweep union clear, native f32 source seat';oldxy=v+np.asarray(row['land'],float);_,ff=soil_floor_bounds(oldxy[:,0],oldxy[:,1]);oldgap=float(np.min(oldxy[:,2]-ff));return {'stable_id':row['index'],'source_kind':row['source_kind'],'variant':row['variant'],'original_source_host':row['host'],'actual_original_native_donor_scale':scale,'actual_old_current_native_clock_source_landing_estimate':row['land'],'actual_new_exact_native_f32_physical_seat_m':seat.astype(float).tolist(),'actual_same_original_fall_release_begin_age':begin,'actual_source_full_settle_age':start,'actual_first_winter_carry_fade_age':fade,'actual_root_sweep_interval_count':len(relevant),'actual_nearby_relevant_wood_deflection_m':shift,'actual_real_root_sweep_clear_reason':why,'actual_new_root_sweep_conservative_top_m':top,'actual_unchanged_soil_floor_bound_m':floor,'actual_previous_formula_vertex_floor_gap_m':oldgap,'actual_new_source_physical_floor_gap_m':gap,'actual_true_full_donor_triangle_bound_required_m':L*D*scale+.00034,'actual_true_lowest_whole_donor_m':float(v[:,2].min()+float(seat[2])),'actual_true_lowest_whole_donor_vs_conservative_root_clearance_m':float(v[:,2].min()+float(seat[2])-top),'actual_swept_old_and_new_root_wind_union_clear':True}

def run(k):
 assert np.__version__=='2.2.4'
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 key,raw=actual(k,list(range(20)));x=key[19];nv=len(x)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,v=layout(roots,x[:nv],off,flat,roles);tri,_=local_face_triangles(v,O0,F0,np.r_[rids,np.arange(nv,v,dtype=np.int32)],trunk[:10][trunk[:10]>=0]);newkeys=[];certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());saved={z['index']:z for z in cert['actual_all39_source_keys']if z['kind']=='saved'};assert not cert['failures']
 for i,a in enumerate(AGES):
  y,_=reshape(key[i],roots,params,a);assert digest(y)==saved[i]['actual_new_candidate_source_key_or_midpoint_sha256'];newkeys.append(y)
 cfg=json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes());rb=json.loads((B/cfg['input_files']['stock']['path']).read_bytes());clockfile=FIRST/f'{k}-Actual-R9B-Native-Scene-Growth-Season-FCurves.json';age,ww=clock(json.loads(clockfile.read_bytes()),rb);planfile=FIRST/f'{k}-Actual-Current-R9B-And-Proved-R10C-First-Cycle-Actual-Clock-Host-Rebind-Source.json';plan=json.loads(planfile.read_bytes());assert plan['actual_true_native_scene_clock_sdna_source_sha256']==sha(clockfile)and plan['actual_R10C_root_cap_full39_source_sha256']==sha(certfile);donfile=FIRST/f'{k}-Actual-R9B-Native-First-Cycle-Donor-Geometry-Source.json';don=json.loads(donfile.read_bytes());assert don['actual_native_master_sha256']==rb['master_sha256'];u=soil_grid();grid=grade(u[None,:],u[:,None]);L=floor_lipschitz(u,grid);sweep=union_sweeps([key[i]for i in range(20)],tri,spec,u,grid)+union_sweeps(newkeys,tri,spec,u,grid);original=plan['actual_current_and_proposed_same_native_clock_source_plan'];rows=original['corrected_original_nursery']+original['new_juvenile_rows'];out=[]
 for row in rows:
  i=row['variant'];shallow=bool(k=='sweetgum'and row['early_leaf_shape']);v,F,M=lamina(k,i,nursery=shallow)if k=='sweetgum'else lamina(k,i);v=np.asarray(v,np.float32);name=f'OBNursery-only fewer shallow lobes | {i}'if shallow else f'OBTrue {k} leaf {i} | lamina and veins';d=don['actual_exact_original_native_donor_variants'][name];assert digest(v)==d['actual_native_position_sha256'];out.append(settle(row,[key[i]for i in range(20)],sweep,age,spec,u,grid,L,v,F))
 assert len(out)==len(rows)and len({z['stable_id']for z in out})==len(out);d={'schema':'anuxeve.rare-tree.actual-R9B-proved-R10C-first-cycle-native-donor-clock-direct-root-clear-ground-continuity-source.v2','species':k,'actual_current_native_R9B_master_sha256':rb['master_sha256'],'actual_current_native_R9B_stock_sha256':cfg['input_files']['stock']['pin']['sha256'],'actual_current_exact_root_R8L_source':raw,'actual_proved_new_R10C_root_source_full39_sha256':sha(certfile),'actual_native_clock_source_sha256':sha(clockfile),'actual_original_same_stable_first_cycle_plan_sha256':sha(planfile),'actual_native_original_donor_mesh_source_sha256':sha(donfile),'actual_both_root_source_swept_age_intervals':len(sweep),'actual_first_cycle_original_stable_grounded_rows':len(out),'actual_first_cycle_nursery_and_juvenile_physical_landing_rows':out,'actual_source_current_and_proposed_root_sweep_clear_all_rows':True,'actual_max_nearby_wood_deflection_m':max(x['actual_nearby_relevant_wood_deflection_m']for x in out),'actual_max_new_whole_donor_vertex_gap_m':max(x['actual_new_source_physical_floor_gap_m']for x in out),'scope':'Exact current original native donor mesh and stored true source Bezier clocks, same original first-cycle nursery and new true juvenile source leaf IDs. Full source-linear swept root triangles/wind envelopes of current and separate verified proposed root shapes through complete first winter settled persistence; strict root top is below the actual entire true donor minimum seated height by >=0.1mm, physically clear nearby source ground and full true donor triangle Lipschitz floor bound. In-flight collision/actual Blender GN and optics remain separate.'};q=P/f'{k}-Actual-R9B-R10C-First-Cycle-Direct-Donor-Root-Contact-Source-Proof.json';q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,sha(q),len(out),d['actual_max_nearby_wood_deflection_m'],d['actual_max_new_whole_donor_vertex_gap_m'],flush=True)
if __name__=='__main__':run(sys.argv[1])
