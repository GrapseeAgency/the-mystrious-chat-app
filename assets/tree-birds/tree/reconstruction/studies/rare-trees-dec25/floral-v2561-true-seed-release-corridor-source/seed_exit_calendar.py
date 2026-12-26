"""V256.1 release follows verified fully open real woody valves. Preserve
V256 entire pre-fruit development, original true donor geometry, existing
maturity/dry split/abscission/bud handoff/flower clocks. Release solely
after the exact fully opened topology used by the mathematical swept
clearance witness. Seed local travel at least three source frames.
"""
from capsule_development_calendar import fruit_calendar,seed_release_dates
from animation_plan import smooth_rows
from apical_node_plan import sample_curve

def verified_seed_calendar(site,rho):
 old=fruit_calendar(site,rho)
 if old is None:return None
 out=dict(old)
 full=out['source_actual_valve_full_open_frame'];end=out['source_real_seed_release_complete_frame'];detach=out['source_shell_physical_abscission_frame']
 assert full<end and end+3<=detach
 out['source_real_seed_release_begin_frame']=full
 out['source_seed_release_phase_keys']=smooth_rows([(1,0),(full,0),(end,1),(720,1)],step=1)
 out['source_swept_native_seed_corridor_required_at_fully_open_valve']=True
 out['source_local_seed_exit_duration_frames']=3
 return out

def verified_seed_release_dates(seeds,calendar,rho,variant,paths):
 assert calendar['source_actual_valve_full_open_frame']==calendar['source_real_seed_release_begin_frame']
 prior=seed_release_dates(seeds,calendar,rho,variant);out=[]
 for q in prior:
  key=(q['source_original_capsule_id'],q['source_locule_id'],q['source_seed_id']);p=paths[key]
  f=q['source_real_release_frame'];last=f+calendar['source_local_seed_exit_duration_frames']
  assert sample_curve(calendar['source_true_rigid_valve_angle_fraction_keys'],f)==1.0 and sample_curve(calendar['source_true_rigid_valve_angle_fraction_keys'],last)==1.0 and last<=calendar['source_shell_physical_abscission_frame']
  out.append(dict(q,source_true_exact_local_seed_corridor_centers_m=p,source_actual_local_seed_clear_time_range=[f,last],source_future_world_free_flight_begins_only_at_true_local_clearance=True))
 return out
