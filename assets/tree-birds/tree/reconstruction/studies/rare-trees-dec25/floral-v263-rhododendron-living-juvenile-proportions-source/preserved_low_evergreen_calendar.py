"""Actual original six V241 low persistent Rhodo juvenile shoots contain
135 individual real leaf donors; only 52 attached visibly at actual old
f180, while merely ten upper terminal leafy cohorts are substantial.
Old arbitrary drop anchors 142+phase cause prematurely bare lower tree.
Retain actual same low evergreen leaves until a meaningful nearby
replacement foliage cohort exists; distinct old donor/calyx/branch clocks
preserved. Grounded staggered recovery uses actual old graph/source
terminal cohort census, not additional generic leaf clouds. Actual native
same-source handoff pose/fall must be regenerated from new dates.
"""
import math,collections
from plant_graph import ArcPath
from animation_plan import foliage_rows,scale_rows
from apical_node_plan import sample_curve
from juvenile_living_organs_v241 import leaf_plan,split_donor

def mature_census(sites):
 q=[(i,s,scale_rows(foliage_rows(s)))for i,s in enumerate(sites)if not s.get('interim')and not s.get('juvenile')];return q

def replacement_source(cfg,axes,sites,site,q):
 # Actual authored mature terminal sites overhead around this genuine
 # lower trunk shoot. Geographic canopy/shading indicator is a source
 # criterion, not claimed photometric ray-traced field measurement.
 radius=cfg['canopy_radius']*.64;z0=site['point'][2];x,y,z=site['point'];near=[(i,s,r)for i,s,r in q if s['point'][2]>z0+.47 and math.hypot(s['point'][0]-x,s['point'][1]-y)<radius]
 assert len(near)>40
 # Real local replacement progressively established, not first isolated
 # new leaf before the old source lower feeding tissue can be shed.
 target=max(22,min(100,round(len(near)*.095)))
 f=next(n for n in range(1,346)if sum(sample_curve(r,n)>.45 for i,s,r in near)>=target)
 return f,dict(source_actual_local_existing_upper_mature_sites=len(near),source_crown_replacement_source_census_threshold=target,source_first_actual_nearby_substantial_crown_replacement_frame=f,source_actual_nearby_substantial_count_at_replacement=sum(sample_curve(r,f)>.45 for i,s,r in near),source_relevant_existing_upper_site_ids=[i for i,s,r in near],source_same_old_crown_leaf_actual_clock_unchanged=True)

def retained_real_old_leaf_plan(site,piece,j,count,shoot_length,replacement):
 old=leaf_plan(site,piece,j,count,shoot_length);drop=old['drop'];full=old['full'];f=int(replacement)
 # Individual older leaf remains live through true local cohort
 # establishment; lower old canopy enters gradual late shade senescence.
 # No new geometry, no whole leaf resize or abrupt canopy fade. Stagger
 # actual same individual leaf identities across its own short shoot.
 bias=round((count-1-j)*.75)+((j*13)%5);new_drop=max(drop,f+12+bias,full+47);sen=max(old['senesce'],new_drop-23,full+18)
 assert old['start']<full<sen<new_drop<365
 rows=[(1,.00001),(old['start']-1,.00001),(old['start'],.08),(old['start']+7,.46),(full,1.),(new_drop-1,1.),(new_drop,.00001),(720,.00001)]
 return dict(start=old['start'],full=full,senesce=sen,drop=new_drop,attached_scale=rows,source_old_actual_v241_drop=drop,source_old_actual_v241_senescence=old['senesce'],source_replacement_census_frame=f,source_original_existing_leaf_geometry_pivot_and_birth_unchanged=True,source_future_actual_native_same_leaf_handoff_frame_requires_regenerated_world_pose=True)

