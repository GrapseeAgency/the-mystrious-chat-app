"""Real lower juvenile advancing stem leaf flushes where old original
V242 main leaf source explicitly excludes trunk stations <=.26 (1.92m
on the actual Rhodo source). Current young f180 visual failure shows a
needle-like long pole, not a living broadleaf evergreen. Under new
physical clock current-young f140 displays actual old-age82.6 frame;
old first near-tip leaf cluster does not yet exist. Add biologically
small actual fixed phyllotactic leaf nodes onto existing intact cambial
faces in the young lower section (not moving with tip, not larger
adult leaves or generic foliage cards). Each physical source support
must be derived from exact existing native control mesh/subdivision
and actual coordinate samples, mature crown and all old identities kept.
"""
import math,random,bisect
from plant_graph import length_fraction,depth_fraction,reach_frame,smooth
from apical_node_plan import surface_plan,GOLDEN,sample_curve
from juvenile_establishment_clock import old_age,new_frame
from coupled_collar_age_skin_v24731 import source_age_radius

CENTERS=(.032,.060,.090,.125,.167,.212,.255)
def need(x,m):
 if not x:raise RuntimeError(m)
def planned_early_nodes(cfg,axes,sites,skin,slug):
 need(slug=='rhododendron-arboreum','Rhodo actual young source only');a=axes[0];path=skin.paths[0];rho=True;rng=random.Random(cfg['seed']+263180) ;existing_juvenile=[s['station']for s in sites if s.get('juvenile')]
 nodes=[]
 for gid,mid in enumerate(CENTERS):
  count=2 if gid==0 else 3;span=(.018 if gid==0 else rng.uniform(.026,.039));alpha=rng.random()*math.tau
  for rank in range(count):
   u=mid+(rank/(count-1)-.5)*span/path.length
   need(0<u<.26 and min(abs(u-v)*path.length for v in existing_juvenile)>.045,'new real lower leaf node too close previous durable branch collar')
   reached=reach_frame(a,u)
   # Original real trunk radial tissue before any leaf becomes visible.
   # Only new source nodes whose actual pre-existing anatomical radius
   # exceeds finite source petiole insertion target are eligible.
   f0=next(f for f in range(reached+2,min(180,a.end))if source_age_radius(a,path,u,f,slug)>=.0013 and length_fraction(a,f)>u)
   start=f0+rank%2;full=start+15;substantial=start+6;drop=229+gid+((rank*7+gid*3)%13);sen=drop-23
   need(reached<start<substantial<full<sen<drop<365,'actual new source fixed leaf chronology')
   L=rng.uniform(.055,.071) if gid==0 else rng.uniform(.065,.096)if gid<=2 else rng.uniform(.076,.112);W=min(.035,L*rng.uniform(.30,.34));pe=rng.uniform(.010,.018);tilt=rng.uniform(-.46,.17)
   nodes.append(dict(id=26000+gid*4+rank,source_axis=0,station=u,arc_length_m=u*path.length,original_leader_pioneer_site=None,flush_group=gid,rank_within_flush=rank,nodes_in_group=count,desired_azimuth_rad=(alpha+rank*GOLDEN+rng.uniform(-.08,.08))%math.tau,leaf_length_m=L,leaf_width_m=W,petiole_length_m=pe,adult_leaf_tilt=tilt,reach_frame=reached,emergence_frame=start,substantial_frame=substantial,full_frame=full,senescence_frame=sen,abscission_frame=drop,attached_scale_rows=[(1,.00001),(start-1,.00001),(start,.10),(start+2,.25),(substantial,.68),(full,1.),(drop-1,1.),(drop,.00001),(720,.00001)],attached_pitch_rows=[(1,-.86),(start,-.86),(start+3,-.61),(substantial,-.20),(full,0.),(720,0.)],source_new_fixed_lower_current_young_node_actual_radius_at_emergence_m=source_age_radius(a,path,u,start,slug)))
 physical,omitted=surface_plan(skin,nodes);groups={g:[q for q in physical if q['flush_group']==g]for g in range(len(CENTERS))};valid=[n for n in physical if len(groups[n['flush_group']])>=2];need(len(valid)>=16,'insufficient actual intact old trunk lower seats for genuinely rooted young clusters');return valid,omitted,[q for q in physical if q not in valid]
