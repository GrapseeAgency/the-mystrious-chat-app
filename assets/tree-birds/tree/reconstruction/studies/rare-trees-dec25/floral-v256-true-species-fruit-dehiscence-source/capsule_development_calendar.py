"""Distinct source-only fruiting phenotype: source old exact set and
juvenile/flower clocks, genuine shell dry/open and actual seed release
before the returning bud at the same old seat grows. Such fruits on
evergreen Camellia (thick dry woody valves) and Rhododendron (thin
septicidally opening dry capsules) do not uniformly shrink away.
The original illustrative compressed seasonal frame dates remain;
native world-space seed/shell abscission is separate and required.
"""
import math
from animation_plan import flower_schedule,scale_rows,smooth_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve

def fruit_calendar(site,rho):
 bud,corolla,old,first_end=corrected_flower_rows(site,rho)
 old=scale_rows(old)
 if site['phase']>=.32:return None
 full=max(first_end+35,548);b=scale_rows(bud)
 threshold=next(f for f in range(full+1,720)if sample_curve(b,f)>=.28)
 phase=site['phase'];available=threshold-full
 assert available>=35 and sample_curve(old,full)==1.0
 dry_start=full+2+round(phase*8)
 split_start=full+8+round(phase*12)
 # Pericarp opens under dry autumn maturation, actual tissue
 # slowly separates. Stagger spread by existing site phenology.
 split_full=min(split_start+13,threshold-10)
 release_start=split_start+max(6,(split_full-split_start)//2)
 release_end=min(split_full+4,threshold-5)
 detach=threshold-2
 assert full<dry_start<split_start<release_start<split_full<release_end<detach<threshold
 # Preserve every originally authored growth sample through full adult
 # fruit size, then do not erase mature woody capsule by tiny scaling.
 # Keep mature shell near metric size (only modest drying), native
 # future same identity shell must physically detach and fall.
 shell=list((f,s)for f,s in old if f<=full)
 # Real size held throughout the dry opening/release phases and falling
 # capsule. No 'vanish/shrink to zero' source after maturation.
 shell.extend(smooth_rows([(full,1.),(split_full,.96 if rho else .97),(detach,.94 if rho else .96),(720,.94 if rho else .96)],step=2)[1:])
 dry=smooth_rows([(1,0),(dry_start,0),(split_start,.32),(split_full,.91),(detach,1),(720,1)],step=2)
 opening=smooth_rows([(1,0),(split_start,0),(split_full,1),(720,1)],step=1)
 release=smooth_rows([(1,0),(release_start,0),(release_end,1),(720,1)],step=1)
 return dict(first_fruit_set_frame=first_end,exact_original_full_maturity_frame=full,source_returning_bud_28_percent_frame=threshold,source_actual_drying_start_frame=dry_start,source_actual_valve_split_start_frame=split_start,source_actual_valve_full_open_frame=split_full,source_real_seed_release_begin_frame=release_start,source_real_seed_release_complete_frame=release_end,source_shell_physical_abscission_frame=detach,source_capsule_metric_scale_keys=shell,source_true_wood_desiccation_keys=dry,source_true_rigid_valve_angle_fraction_keys=opening,source_seed_release_phase_keys=release,source_exact_old_fruit_keys=old,source_old_fruit_geometry_size_floor_near_season=sample_curve(old,detach),source_existing_bud_and_corolla_unchanged=True,source_future_native_independent_worldspace_shell_fall_required=True)

def seed_release_dates(seeds,calendar,rho,variant):
 # Distinct actual source seeds, staggered as each real valve opens.
 # Do not animate metric seed size to zero; the true embedded seed
 # moves out into real space with existing actor and pose as launch.
 begin=calendar['source_real_seed_release_begin_frame'];end=calendar['source_real_seed_release_complete_frame'];opening=calendar['source_true_rigid_valve_angle_fraction_keys'];rows=[]
 for s in seeds:
  i=s.get('source_original_capsule_id',0);j=s['source_locule_id'];k=s['source_seed_id']
  # A representative set of the real original fruit bodies, not a
  # claim of complete field seed count or measured exact dates.
  a=(math.sin((i+1)*8.11+(j+1)*3.07+(k+1)*11.81+variant*.63)+1)*.5
  f=begin+round((end-begin)*a)
  assert begin<=f<=end and sample_curve(opening,f)>=.39
  rows.append(dict(source_original_capsule_id=i,source_locule_id=j,source_seed_id=k,source_real_release_frame=f,source_exact_launch_seed_inside_source_capsule_position_m=s['source_seed_center_m'],source_valve_open_fraction_on_seed_release=sample_curve(opening,f),source_true_seed_metric_geometry_unchanged=True,source_release_motion='wind-assisted tiny oblong seed' if rho else'gravity-dominated brown hard seed',source_native_future_launch_uses_real_evaluated_world_transform=True))
 return rows
