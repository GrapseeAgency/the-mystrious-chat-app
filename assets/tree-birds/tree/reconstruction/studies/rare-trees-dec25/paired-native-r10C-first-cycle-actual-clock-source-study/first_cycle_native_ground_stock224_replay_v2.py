#!/usr/bin/env python3
"""Independent stock-NumPy replay of the exact source-defined ground seats.
No original proof/source is written. Full input, native originals and source
certifications are recomputed; new native F32 seat arrays must match byte-for-byte. The independently
recomputed full-precision physical inequalities must pass unchanged. Any
float64 diagnostic difference is reported explicitly."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paired-primary-collar-birth-seat-c1-source-study'))
import paired_primary_collar_stock_zstd as stock_native_read_only_zstd
sys.modules['zstandard']=stock_native_read_only_zstd
from actual_first_cycle_native_clock_donor_ground_continuity import *
def run(k):
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 key,raw=actual(k,list(range(20)));x=key[19];nv=len(x)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,v=layout(roots,x[:nv],off,flat,roles);tri,_=local_face_triangles(v,O0,F0,np.r_[rids,np.arange(nv,v,dtype=np.int32)],trunk[:10][trunk[:10]>=0]);newkeys=[];certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());saved={z['index']:z for z in cert['actual_all39_source_keys']if z['kind']=='saved'};assert not cert['failures']
 for i,a in enumerate(AGES):
  y,_=reshape(key[i],roots,params,a);assert digest(y)==saved[i]['actual_new_candidate_source_key_or_midpoint_sha256'];newkeys.append(y)
 cfg=json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes());rb=json.loads((B/cfg['input_files']['stock']['path']).read_bytes());clockfile=P/f'{k}-Actual-R9B-Native-Scene-Growth-Season-FCurves.json';age,ww=clock(json.loads(clockfile.read_bytes()),rb);planfile=P/f'{k}-Actual-Current-R9B-And-Proved-R10C-First-Cycle-Actual-Clock-Host-Rebind-Source.json';plan=json.loads(planfile.read_bytes());assert plan['actual_true_native_scene_clock_sdna_source_sha256']==sha(clockfile)and plan['actual_R10C_root_cap_full39_source_sha256']==sha(certfile);donfile=P/f'{k}-Actual-R9B-Native-First-Cycle-Donor-Geometry-Source.json';don=json.loads(donfile.read_bytes());assert don['actual_native_master_sha256']==rb['master_sha256'];u=soil_grid();grid=grade(u[None,:],u[:,None]);L=floor_lipschitz(u,grid);sweep=union_sweeps([key[i]for i in range(20)],tri,spec,u,grid)+union_sweeps(newkeys,tri,spec,u,grid);original=plan['actual_current_and_proposed_same_native_clock_source_plan'];rows=original['corrected_original_nursery']+original['new_juvenile_rows'];out=[]
 for row in rows:
  i=row['variant'];shallow=bool(k=='sweetgum'and row['early_leaf_shape']);v,F,M=lamina(k,i,nursery=shallow)if k=='sweetgum'else lamina(k,i);v=np.asarray(v,np.float32);name=f'OBNursery-only fewer shallow lobes | {i}'if shallow else f'OBTrue {k} leaf {i} | lamina and veins';d=don['actual_exact_original_native_donor_variants'][name];assert digest(v)==d['actual_native_position_sha256'];out.append(settle(row,[key[i]for i in range(20)],sweep,age,spec,u,grid,L,v,F))
 assert len(out)==len(rows)and len({z['stable_id']for z in out})==len(out);d={'schema':'anuxeve.rare-tree.actual-R9B-proved-R10C-first-cycle-native-donor-clock-root-swept-ground-continuity-source.v1','species':k,'actual_current_native_R9B_master_sha256':rb['master_sha256'],'actual_current_native_R9B_stock_sha256':cfg['input_files']['stock']['pin']['sha256'],'actual_current_exact_root_R8L_source':raw,'actual_proved_new_R10C_root_source_full39_sha256':sha(certfile),'actual_native_clock_source_sha256':sha(clockfile),'actual_original_same_stable_first_cycle_plan_sha256':sha(planfile),'actual_native_original_donor_mesh_source_sha256':sha(donfile),'actual_both_root_source_swept_age_intervals':len(sweep),'actual_first_cycle_original_stable_grounded_rows':len(out),'actual_first_cycle_nursery_and_juvenile_physical_landing_rows':out,'actual_source_current_and_proposed_root_sweep_clear_all_rows':True,'actual_max_nearby_wood_deflection_m':max(x['actual_nearby_relevant_wood_deflection_m']for x in out),'actual_max_new_whole_donor_vertex_gap_m':max(x['actual_new_source_physical_floor_gap_m']for x in out),'scope':'Exact current original native donor mesh and stored true source Bezier clocks, same original first-cycle nursery and new true juvenile source leaf IDs. Full source-linear swept root triangles/wind envelopes of current and separate verified proposed root shapes through complete first winter settled persistence, physically clear nearby source ground and full true donor triangle Lipschitz floor bound. In-flight collision/actual Blender GN and optics remain separate.'};q=P/f'{k}-Actual-R9B-And-Proved-R10C-First-Cycle-Ground-Sweep-Continuity-Source-Proof.json';recomputed=(json.dumps(d,sort_keys=True,indent=2)+'\n').encode();original=q.read_bytes();reference=json.loads(original);assert np.__version__=='2.2.4';rk='actual_first_cycle_nursery_and_juvenile_physical_landing_rows'
 exact_fields=[x for x in d if x not in (rk,'actual_max_nearby_wood_deflection_m','actual_max_new_whole_donor_vertex_gap_m')];assert all(d[x]==reference[x] for x in exact_fields)
 ref=reference[rk];assert len(ref)==len(out);fields=['actual_new_exact_native_f32_physical_seat_m','actual_old_current_native_clock_source_landing_estimate'];f32={};diff={}
 for name in fields:
  a=np.asarray([x[name]for x in ref],np.float32);b=np.asarray([x[name]for x in out],np.float32);assert np.array_equal(a,b),(name,float(np.max(np.abs(a-b))));f32[name]={'hash':digest(a),'all_exact':True}
 for x,y in zip(ref,out):
  assert set(x)==set(y)
  for key,v in x.items():
   w=y[key]
   if key in fields:continue
   if isinstance(v,float):
    assert math.isfinite(v)and math.isfinite(w);delta=abs(v-w)
    if delta>0:diff[key]=max(diff.get(key,0.),delta)
    assert delta<1e-11,(key,v,w)
   else:assert v==w,(key,v,w)
  assert y['actual_swept_old_and_new_root_wind_union_clear'] and y['actual_new_source_physical_floor_gap_m']>=y['actual_true_full_donor_triangle_bound_required_m']
 assert reference['actual_max_nearby_wood_deflection_m']==d['actual_max_nearby_wood_deflection_m'] or abs(reference['actual_max_nearby_wood_deflection_m']-d['actual_max_nearby_wood_deflection_m'])<1e-11
 verify=P/f'{k}-Actual-First-Cycle-Ground-Sweep-Stock224-Exact-Native-Fields-Replay.json';z=dict(schema='anuxeve.rare-tree.first-cycle-ground-sweep-stock224-exact-native-fields-replay.v2',species=k,actual_stock_numpy=np.__version__,original_canonical_source_proof_bytes=len(original),original_canonical_source_proof_sha256=sha(q),recomputed_full_precision_canonical_sha256=__import__('hashlib').sha256(recomputed).hexdigest(),full_precision_canonical_json_byte_equal=original==recomputed,actual_all_source_identity_keys_exact=True,actual_native_F32_field_replays=f32,all_same_physical_inequalities_and_source_sweep_proven=True,actual_diagnostic_nonzero_float64_delta_max_by_field=diff,actual_stable_rows=len(out));verify.open('x').write(json.dumps(z,sort_keys=True,indent=2)+'\n');print(k,sha(verify),len(out),diff,flush=True)
if __name__=='__main__':run(sys.argv[1])
