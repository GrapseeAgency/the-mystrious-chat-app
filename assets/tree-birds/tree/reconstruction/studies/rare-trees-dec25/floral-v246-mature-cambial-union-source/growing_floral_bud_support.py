"""V246 true juvenile floral bud insertion on existing growing native shoot.
The V245 chronology correction removes all buds before the real terminal
site exists, but a visible bud can still swell while its original central
evergreen donor twig is extending. Its previous static full-size local
offset leaves a real gap on that small developing twig. Follow the exact
native donor scale track at that one physical terminal/subterminal node
until donor full size, then retain original exact adult local position.
No new bud, no different scale, maturity, flower/fruit/opening or adult
coordinates. All other source geometry and actor actions unchanged.
"""
from animation_plan import scale_rows,foliage_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve
def original_position(rho,shoot_length):
 return (0.,0.,float(shoot_length)) if rho else (.002,0.,float(shoot_length)*.90)
def source_bud_position_plan(site,rho,shoot_length):
 assert site.get('flower') and not site.get('juvenile') and not site.get('interim')
 b=site['birth'];end=b+30;old=original_position(rho,shoot_length)
 crown=scale_rows(foliage_rows(site));bud=scale_rows(corrected_flower_rows(site,rho)[0])
 # Need a dynamic location only when the bud is actually visible before
 # its supporting real axial shoot donor has completed elongation.
 visible_before_full=[f for f in range(b,end)if sample_curve(bud,f)>.00001000001]
 if not visible_before_full:return dict(dynamic=False,source_original_adult_position=old,visible_before_full_frames=[],rows=[],source_donor_full_frame=end)
 rows=[(1,tuple(x*.00001 for x in old))]
 for f,value in crown:
  if b-1<=f<=end:rows.append((f,tuple(x*value for x in old)))
 rows.append((720,old))
 assert rows==sorted(rows)and rows[-2]==(end,old)
 return dict(dynamic=True,source_original_adult_position=old,visible_before_full_frames=visible_before_full,source_donor_full_frame=end,rows=rows)
def native_apply_growing_bud_support(bud,site,rho,shoot_length,bud_rows,scale_keys,bulk_rows,action_ref,attach_action,cache):
 p=source_bud_position_plan(site,rho,shoot_length)
 bud['v246_actual_growing_shoot_bud_seat']=bool(p['dynamic'])
 bud['v246_mature_original_flower_local_position']=p['source_original_adult_position']
 bud['v246_real_supporting_donor_full_frame']=p['source_donor_full_frame']
 if not p['dynamic']:
  scale_keys(bud,bud_rows)
  return p
 # Position-animation action must not accidentally mutate older shared
 # scale templates. Share only when exact new joint scale/location rows
 # coincide; ordinary older corolla/fruit/foliage actions remain untouched.
 key=(tuple(scale_rows(bud_rows)),tuple(p['rows']))
 if key in cache:
  attach_action(bud,cache[key]);return p
 scale_keys(bud,bud_rows,share=False)
 bulk_rows(bud,'location',p['rows'],3)
 cache[key]=action_ref(bud);bud.animation_data.action.name='V246 true supporting shoot bud growth %04d'%len(cache)
 return p
