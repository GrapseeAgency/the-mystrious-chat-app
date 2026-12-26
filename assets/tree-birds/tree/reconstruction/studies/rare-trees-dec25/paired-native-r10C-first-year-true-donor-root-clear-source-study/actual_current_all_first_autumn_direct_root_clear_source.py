#!/usr/bin/env python3
"""Full first-year real original mature-organ cohort release fields for the
same current R9B / separately proved R10C source. Original native stored
clock and all stable rows. Physically possible first-year rows alone
release, with frozen source origin/scale and full root interval plus true
donor triangle floor envelope. Ineligible future leaf IDs never become
historical litter. Native actual GN/reopen and optics separate."""
import json,sys,math,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; B=P.parent; J=B/'paired-native-r10C-first-cycle-actual-clock-source-study'; A=B/'paired-native-r6-actual-first-autumn-adult-seat-v2-clear-ground-study';sys.path[:0]=[str(J),str(A)]
import actual_first_cycle_native_clock_donor_direct_root_clear as jc
from actual_first_cycle_native_clock_donor_direct_root_clear import *
from actual_petiole_lifetime_frame_source import R3
from first_autumn_actual_native_release_fields import wind,keypos
from actual_stored_bezier_vectorized import clock_vectors
# Source proof folder is P, not the imported first-cycle study P.
P=Path(__file__).resolve().parent; J=B/'paired-native-r10C-first-cycle-actual-clock-source-study'

def settle_first(row_id,phase,scale,origin,land,arrival,fade,sweep,u,grid,L,V,F):
 R=rot(np.asarray([[.14*np.sin(phase),.12*np.sin(phase*13.),math.tau*phase]]))[0];v=(V.astype(float)@R.T)*scale;D=donor_diameter(V,F);xy=np.asarray(land[:2],float);direction=xy-origin[:2];direction/=max(1e-12,float(np.linalg.norm(direction)))
 rs=[q for q in sweep if q[0]<=fade+1e-5 and q[1]>=arrival-1e-5 and len(q[2])];assert rs
 mn=np.min(np.stack([q[2].min(0)for q in rs]),axis=0)-.003;mx=np.max(np.stack([q[3].max(0)for q in rs]),axis=0)+.003
 def check(xy):
  site=np.asarray(xy,np.float32).astype(float);C=v[:,:2]+site;lo=C.min(0)-.00025;hi=C.max(0)+.00025;floor=float(cell_bound(u,grid,np.asarray([lo]),np.asarray([hi]),'max')[0]);tops=[]
  if not (np.any(hi<mn)or np.any(lo>mx)):
   for t0,t1,l,h,top in rs:
    sel=np.all((lo<=h)&(hi>=l),axis=1)
    if np.any(sel):tops.append(float(top[sel].max()))
  m=max(tops,default=-1.);_,physical_floor=soil_floor_bounds(C[:,0],C[:,1]);physical_height=float(np.float32(np.max(physical_floor-v[:,2])+L*D*scale+.00035));true_min=float(v[:,2].min()+physical_height);return m<=true_min-.00010,site,C,m,floor
 found=False
 for step in (0.,.025,.05,.075,.10,.125,.15,.20,.25):
  ok,s,C,top,floor=check(xy+step*direction)
  if ok:found=True;break
 if not found:
  normal=xy-(mn+mx)*.5;normal/=max(1e-12,float(np.linalg.norm(normal)));normal=normal if np.linalg.norm(normal)>.5 else direction;directions=[]
  for a in (0.,.55,-.55,1.05,-1.05,1.55,-1.55,math.pi):
   cs,sn=math.cos(a),math.sin(a);directions.append(np.asarray([cs*normal[0]-sn*normal[1],sn*normal[0]+cs*normal[1]]))
  for step in (.06,.09,.13,.19,.25,.33,.42,.53,.66,.82):
   for dr in directions:
    ok,s,C,top,floor=check(xy+step*dr)
    if ok:found=True;break
   if found:break
 if not found:
  l=v[:,:2].min(0);h=v[:,:2].max(0);opts=[np.asarray([mn[0]-(xy[0]+h[0])-.012,0.]),np.asarray([mx[0]-(xy[0]+l[0])+.012,0.]),np.asarray([0.,mn[1]-(xy[1]+h[1])-.012]),np.asarray([0.,mx[1]-(xy[1]+l[1])+.012])];ok,s,C,top,floor=check(xy+min(opts,key=lambda a:np.linalg.norm(a)));found=ok
 shift=float(np.linalg.norm(s-xy));assert found and shift<=1.25,('physically nearby swept real ground seat',row_id,shift)
 _,F0=soil_floor_bounds(C[:,0],C[:,1]);height=float(np.max(F0-v[:,2])+L*D*scale+.00035);f32=np.asarray([s[0],s[1],height],np.float32);C=v[:,:2]+f32[:2].astype(float);_,F0=soil_floor_bounds(C[:,0],C[:,1]);gap=float(np.min(v[:,2]+float(f32[2])-F0));assert gap>=L*D*scale+.00034 and check(f32[:2])[0]
 return f32,{'stable_id':row_id,'root_clear_nearby_deflection_m':shift,'actual_root_sweep_intervals':len(rs),'actual_conservative_root_top_m':top,'actual_original_soil_upper_bound_m':floor,'actual_true_donor_triangle_min_vertex_gap_m':gap,'actual_whole_triangle_floor_bound_m':L*D*scale+.00034,'actual_lowest_entire_donor_world_height_m':float(v[:,2].min()+float(f32[2])),'actual_whole_donor_vs_conservative_root_min_clearance_m':float(v[:,2].min()+float(f32[2])-top)}

def run(k):
 assert np.__version__=='2.2.4'
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 bank,raw=actual(k,list(range(20)));keys=[bank[i]for i in range(20)];adult=keys[-1];nv=len(adult)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,v=layout(roots,adult[:nv],off,flat,roles);tri,_=local_face_triangles(v,O0,F0,np.r_[rids,np.arange(nv,v,dtype=np.int32)],trunk[:10][trunk[:10]>=0]);certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());saved={z['index']:z for z in cert['actual_all39_source_keys']if z['kind']=='saved'};assert not cert['failures'];new=[]
 for i,a in enumerate(AGES):
  y,_=reshape(keys[i],roots,params,a);assert digest(y)==saved[i]['actual_new_candidate_source_key_or_midpoint_sha256'];new.append(y)
 config=json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes());rb=json.loads((B/config['input_files']['stock']['path']).read_bytes());clockfile=J/f'{k}-Actual-R9B-Native-Scene-Growth-Season-FCurves.json';native_clock=json.loads(clockfile.read_bytes());scalar,_=clock(native_clock,rb);inverse,cl=clock_vectors(native_clock,rb,scalar);donfile=J/f'{k}-Actual-R9B-Native-First-Cycle-Donor-Geometry-Source.json';don=json.loads(donfile.read_bytes());assert don['actual_native_master_sha256']==rb['master_sha256']
 u=soil_grid();grid=grade(u[None,:],u[:,None]);L=floor_lipschitz(u,grid);sweep=jc.union_sweeps(keys,tri,spec,u,grid)+jc.union_sweeps(new,tri,spec,u,grid);_,fade=inverse(np.asarray([1.32]));fade=float(fade[0])
 cache=B/R3[k]['cache']/'Original-Organ-Rows.json';allrows=[q for q in json.loads(cache.read_bytes())[0]if q['spur']!=-1];proof=[];total=0;earlier=0
 for i in range(4):
  rows=[q for q in allrows if q['variant']==i];ids=np.asarray([q['index']for q in rows],np.int32);host=np.asarray([q['host']for q in rows],np.int32);birth=np.asarray([q['age']for q in rows],np.float32).astype(float);size=np.asarray([q['scale']for q in rows],np.float32);phase=np.asarray([q['phase']for q in rows],np.float32).astype(float);drop=spec['fall_base']+phase*spec['fall_spread'];dt=spec['fall_time']*(.76+.24*phase);f,a=inverse(drop);_,arrival=inverse(drop+dt);oldseat=keypos(keys,a,host);candseat=keypos(new,a,host);assert np.array_equal(oldseat,candseat),'all actual source original adult leaf hosts unchanged through root taper';origin=wind(oldseat,a,f/24.,spec['height']);enable=(sm(birth,birth+.071,a)*sm(.055,.175,origin[:,2])).astype(np.float32);scale=(size*enable).astype(np.float32);active=np.flatnonzero(scale>.018);nominal=np.column_stack((origin[:,0]+.87+.68*np.sin(17.2*phase)+.25*origin[:,2],origin[:,1]+.56*np.cos(16.3*phase),np.zeros(len(rows))));nominal[:,2]=grade(nominal[:,0],nominal[:,1])+.001;land=nominal.astype(np.float32)
  V,F0,_=lamina(k,i);V=np.asarray(V,np.float32);name=f'OBTrue {k} leaf {i} | lamina and veins';assert digest(V)==don['actual_exact_original_native_donor_variants'][name]['actual_native_position_sha256'];active_rows=[]
  for q in active:
   j=int(q);out,rec=settle_first(int(ids[j]),phase[j],float(scale[j]),origin[j],nominal[j],arrival[j],fade,sweep,u,grid,L,V,F0);land[j]=out;active_rows.append({**rec,'actual_native_row':j,'actual_same_source_original_host':int(host[j]),'actual_first_year_source_release_frame':float(f[j]),'actual_first_year_source_release_age':float(a[j]),'actual_original_f32_release_origin_m':origin[j].astype(np.float32).astype(float).tolist(),'actual_original_frozen_enable':float(enable[j]),'actual_original_frozen_scale':float(scale[j]),'actual_new_f32_ground_m':out.astype(float).tolist()})
  assert len(active_rows)==len(active)and np.all(np.isfinite(land)) and np.all((birth[active]<a[active]))
  # No pre-birth year-zero mature leaf can later masquerade as old litter.
  assert not np.any((birth>=a)&(scale>.018));total+=len(active);earlier+=int(np.count_nonzero((ids%4==0)&~(scale>.018)))
  f0=origin.astype(np.float32);rec={'species':k,'variant':i,'source_row_count':len(ids),'actual_same_stable_id_order_sha256':digest(ids),'actual_same_original_row_host_sha256':digest(host),'actual_source_f32_birth_sha256':digest(birth.astype(np.float32)),'actual_source_f32_phase_sha256':digest(phase.astype(np.float32)),'actual_source_f32_scale_sha256':digest(size),'actual_true_native_stored_clock_f32_release_origin_sha256':digest(f0),'actual_true_native_stored_clock_f32_release_enable_sha256':digest(enable),'actual_true_source_physical_f32_all_ground_sha256':digest(land),'actual_true_source_f32_frozen_release_scale_sha256':digest(scale),'actual_physical_first_year_released_rows':len(active_rows),'actual_partially_aged_or_future_ineligible_rows':len(ids)-len(active_rows),'actual_active_full_ground_source_rows':active_rows}
  q=P/f'{k}-Actual-Current-Native-First-Autumn-Actor{i}-Direct-Root-Clear-Ground-Fields.json';q.open('x').write(json.dumps(rec,sort_keys=True,indent=2)+'\n');proof.append({'file':q.name,'sha256':sha(q),'bytes':q.stat().st_size,'actual_first_year_rows':len(active),'actual_max_local_ground_shift_m':max((r['root_clear_nearby_deflection_m']for r in active_rows),default=0.),'actual_max_true_donor_floor_gap_m':max((r['actual_true_donor_triangle_min_vertex_gap_m']for r in active_rows),default=0.)});print(k,i,len(active),proof[-1]['actual_max_local_ground_shift_m'],sha(q),flush=True)
 assert total>100 and total<3500
 d={'schema':'anuxeve.rare-tree.actual-current-R9B-proved-R10C-all-original-first-autumn-native-clock-direct-root-clear-ground-source.v3','species':k,'actual_R9B_native_master_sha256':rb['master_sha256'],'actual_R9B_native_readback_sha256':config['input_files']['stock']['pin']['sha256'],'actual_proved_R10C_current_root_source_sha256':sha(certfile),'actual_current_original_native_R8L_key_source':raw,'actual_native_clock_source_sha256':sha(clockfile),'actual_native_original_donor_mesh_source_sha256':sha(donfile),'actual_original_unmodified_organ_cache_sha256':sha(cache),'actual_independent_native_clock_source_numeric_witness':cl,'actual_current_and_proposed_full_root_sweep_intervals':len(sweep),'actual_same_original_first_year_visible_mature_releases':total,'actual_future_or_ineligible_source_rows_no_historical_litter':earlier,'actual_original_actor_fields':proof,'scope':'Actual stored native clock and original leaf row fields/donor geometry, physical root-swept all first-year original mature-release rows. Source after release remains same frozen original enable/scale/ID, no prebirth phantom previous litter. Exact native author/reopen and flight visual proof not yet performed.'};q=P/f'{k}-Actual-Current-Native-All-First-Autumn-Direct-Root-Clear-Ground-Fields-Source.json';q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,sha(q),total,flush=True)
if __name__=='__main__':run(sys.argv[1])
