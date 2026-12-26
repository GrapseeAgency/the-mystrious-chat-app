"""Exact reconstructible source from visible first-year stable leaf rows,
actual original stored native scene Bezier clock and original root-bound
soil/donor proofs. No Blender import, no file write. Native GN installation
must be guarded against actual master/reopen separately."""
import numpy as np
from actual_stored_bezier_vectorized import clock_vectors
from native_actual_scene_clock_evaluate import clock
from first_autumn_actual_native_release_fields import keypos,wind,sm,digest
from grounded_root_relief import grade

def need(q,s):
 if not q:raise RuntimeError(s)
def vector_clock(doc,stock):
 scalar,_=clock(doc,stock);return clock_vectors(doc,stock,scalar)[0]
def same_array_hash(x,w,label):
 need(digest(x)==w,'exact original/native source '+label)
def field0(spec,keys,M,rec,inv):
 ph=M['leaf_phase'].astype(float);size=M['leaf_scale'];birth=M['born_age'].astype(float);host=M['original_host'];sid=M['stable_organ_id'];n=len(sid);need(n==rec['source_row_count'],'all original source rows')
 for a,b in (('stable_organ_id','actual_same_stable_id_order_sha256'),('original_host','actual_same_original_row_host_sha256'),('born_age','actual_source_f32_birth_sha256'),('leaf_phase','actual_source_f32_phase_sha256'),('leaf_scale','actual_source_f32_scale_sha256')):same_array_hash(M[a],rec[b],a)
 drop=spec['fall_base']+ph*spec['fall_spread'];frame,ages=inv(drop);ori=wind(keypos(keys,ages,host),ages,frame/24.,spec['height']);en=(sm(birth,birth+.071,ages)*sm(.055,.175,ori[:,2])).astype(np.float32);scale=(size*en).astype(np.float32);ground=np.column_stack((ori[:,0]+.87+.68*np.sin(17.2*ph)+.25*ori[:,2],ori[:,1]+.56*np.cos(16.3*ph),np.zeros(n)));ground[:,2]=grade(ground[:,0],ground[:,1])+.001;ground=ground.astype(np.float32);origin=ori.astype(np.float32)
 for a,b in ((origin,'actual_true_native_stored_clock_f32_release_origin_sha256'),(en,'actual_true_native_stored_clock_f32_release_enable_sha256'),(scale,'actual_true_source_f32_frozen_release_scale_sha256')):same_array_hash(a,rec[b],b)
 rows=rec['actual_active_full_ground_source_rows'];active=np.flatnonzero(scale>.018);need(len(rows)==rec['actual_physical_first_year_released_rows']==len(active),'same physically existing first-year leaf rows; no future leaf litter')
 for j,r in zip(active,rows):
  need(int(sid[j])==r['stable_id'] and int(host[j])==r['actual_same_source_original_host'] and int(j)==r['actual_native_row']and np.array_equal(origin[j],np.asarray(r['actual_original_f32_release_origin_m'],np.float32))and float(en[j])==r['actual_original_frozen_enable'] and float(scale[j])==r['actual_original_frozen_scale'] and r['actual_whole_donor_vs_conservative_root_min_clearance_m']>=.00010 and r['actual_true_donor_triangle_min_vertex_gap_m']>=r['actual_whole_triangle_floor_bound_m'],'same actual first-origin, scale, direct physical root clear whole donor.')
  ground[j]=np.asarray(r['actual_new_f32_ground_m'],np.float32)
 same_array_hash(ground,rec['actual_true_source_physical_f32_all_ground_sha256'],'actual R10C complete first-year direct-root cleared ground');return origin,ground,en,frame,ages

def mature_field(spec,keys,M,old,prior,strict,inv):
 sid=M['stable_organ_id'];host=M['original_host'];n=len(sid);size=M['leaf_scale'];birth=M['born_age'].astype(float);phase=M['leaf_phase'].astype(float);ground=M['ground_seat'].copy()
 same_array_hash(sid,old['original_stable_id_order_sha256'],'old identity');same_array_hash(ground,old['original_exact_adult_ground_field_sha256'],'old original native ground');need(n==old['row_count']==prior['actual_original_leaf_rows'],'same all native original rows')
 ground[:,2]=np.asarray(old['ground_height_m_original_row_order'],np.float32);index={int(v):j for j,v in enumerate(sid)}
 for a,x,y in old['actual_wood_deflected_nearby_landing_xy_m']:ground[index[int(a)],:2]=(x,y)
 same_array_hash(ground,old['exact_new_ground_field_sha256'],'old prior original physical ground');same_array_hash(ground,prior['actual_prior_physically_landed_mature_field_sha256'],'old R9B/root delta input')
 seen=set()
 for x in prior['actual_readable_source_exact_old_new_landing_deltas']:
  a=x['original_stable_id'];j=index[a];need(a not in seen and np.array_equal(ground[j],np.asarray(x['old_exact_physical_seat_m'],np.float32)),'exact original actual prior per row delta');seen.add(a);ground[j]=np.asarray(x['new_exact_physical_seat_m'],np.float32)
 same_array_hash(ground,prior['actual_new_both_current_and_proposed_roots_clear_mature_field_sha256'],'prior actual R10C physical ground delta full')
 same_array_hash(ground,strict['actual_prior_exact_F32_ground_field_sha256'],'strict root-donor original prior exact field');seen=set()
 for x in strict['actual_ground_delta_rows']:
  a=x['original_stable_id'];j=index[a];need(a not in seen and np.array_equal(ground[j],np.asarray(x['prior_exact_ground_m'],np.float32))and x['actual_strict_clearance_m']>=.00010,'actual exact strict direct physical root vs entire donor');seen.add(a);ground[j]=np.asarray(x['new_exact_F32_ground_m'],np.float32)
 same_array_hash(ground,strict['actual_new_F32_ground_field_sha256'],'strict complete mature cleared ground exact')
 enable=(sm(birth,birth+.071,1.)*sm(.055,.175,keys[-1][host,2].astype(float))).astype(np.float32);scale=(size*enable).astype(np.float32);same_array_hash(enable,strict['actual_same_original_native_enable_sha256'],'actual mature unchanged eligible field');same_array_hash(scale,strict['actual_same_original_native_F32_frozen_scale_sha256'],'actual mature unchanged frozen scale');need(int(np.count_nonzero(scale>.018))==strict['actual_same_mature_released_rows'],'actual original mature release count')
 drop=spec['fall_base']+phase*spec['fall_spread'];out=[]
 for yr in (1.,2.):
  frame,age=inv(yr+drop);need(np.all(np.abs(age-1.)<1e-6),'all actual original mature releases after original growth')
  out.append((wind(keypos(keys,age,host),age,frame/24.,spec['height']).astype(np.float32),frame,age))
 return ground,enable,out
