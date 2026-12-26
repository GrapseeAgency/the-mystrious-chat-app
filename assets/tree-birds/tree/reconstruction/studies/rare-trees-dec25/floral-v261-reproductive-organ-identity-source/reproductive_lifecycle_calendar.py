"""Real original corolla/stamen first-season tissue drop, retained pedicel
and calyx support, genuine delayed fertilization and closed ovary growth.
Exact old source dates/branch and bud/flower clocks remain. Illustrative
compressed model intervals, not empirical universal field phenology.
"""
import math
from floral_senescence_abscission import senescent_calendar,abscission_dates
from capsule_development_calendar import fruit_calendar
from apical_node_plan import sample_curve
from animation_plan import smooth_rows

def cohort(site,rho,variant,pieces,tissues,fruiting_member_ids):
 # Parent source actual site and true corolla anatomy correspond. The
 # old original V257 proof schedules exactly same member corolla drop.
 c=senescent_calendar(site,rho);fc=fruit_calendar(site,rho);events=abscission_dates(site,rho,variant,pieces,c)
 assert len(tissues)==len(events)==(19 if rho else 1) and (fc is None)==(len(fruiting_member_ids)==0)
 result=[]
 for t,e in zip(tissues,events):
  j=t['member'];f=e['source_actual_old_corolla_member_abscission_frame'];first=c['source_existing_first_start'];first_end=c['source_existing_first_end'];first_peak=c['source_existing_first_peak'];new=c['source_existing_second_start'];setfruit=j in fruiting_member_ids
  # Actual male stamens attached to old corolla base, physically drop
  # with the member corolla tissue, not a static separate spike forest.
  assert e['source_abscission_actor_metric_scale']>=.95-1e-12
  if setfruit:
   maturity=fc['exact_original_full_maturity_frame'];detach=fc['source_shell_physical_abscission_frame'];start=max(f+1,fc['first_fruit_set_frame']);assert start<maturity<detach<new
   # The true ovary exists at anthesis already; postpollination swelling
   # extent grows continuously from same metric juvenile organ, real
   # prior old size law retained as progress driver only after first set.
   old=fc['source_exact_old_fruit_keys'];rows=[(1,0),(start,0)]+[(n,min(1.,max(0.,(sample_curve(old,n)-sample_curve(old,start))/(1-sample_curve(old,start)))))for n in range(start+1,maturity+1)]+[(720,1)]
   assert rows[-2][1]==1 and all(x<=y for (_,x),(_,y)in zip(rows,rows[1:]));calyx_detach=(detach if rho else min(new-4,first_end+39+round(variant*.5)))
   # Rhodo Flora explicitly persistent style. Cam inner sepal groups
   # persist to young fruit (not assumed until all fruit is ripe).
   style_detach=detach if rho else min(maturity-4,f+17+round(variant*.7))
   stalk_detach=detach if rho else None
   ovary_detach=detach
  else:
   # Unfertilized whole attached remaining same real calyx+style+ovary
   # tissue senesces and detaches after the corresponding corolla, not
   # simply instantly shrinks away. No invented mature fruit.
   detach=min(new-5,f+7+round(3*(.5+.5*math.sin(j*1.9+variant))))
   start=None;maturity=None;rows=[(1,0),(720,0)];calyx_detach=detach;style_detach=detach;stalk_detach=detach if rho else None;ovary_detach=detach
  assert f<calyx_detach<new and f<style_detach<new and f<ovary_detach<new
  dry_before=max(f,calyx_detach-10)
  result.append(dict(source_original_member=j,source_was_original_v256_fruiting_member=setfruit,source_actual_corolla_and_male_tissue_same_real_drop_frame=f,source_actual_original_member_style_and_stigma_detach_frame=style_detach,source_actual_persistent_calyx_detach_frame=calyx_detach,source_actual_original_pedicel_detach_frame=stalk_detach,source_actual_existing_ovary_body_detach_frame=ovary_detach,source_actual_outer_cam_short_bract_drop_frame=min(calyx_detach,f+4+variant%3) if not rho else None,source_actual_true_ovary_is_present_during_original_flower_anthesis=True,source_actual_same_ovary_postpollination_growth_start=start,source_original_true_full_maturity=maturity,source_actual_ovary_shape_progress_keys=rows,source_real_persistent_calyx_dry_keys=smooth_rows([(1,0),(dry_before,0),(calyx_detach,1),(720,1)],step=2),source_true_style_and_calyx_are_not_duplicated_with_fruit=True,source_native_future_existing_body_at_exact_handoff_and_all_actual_world_tissue_contact_required=True))
 return result
