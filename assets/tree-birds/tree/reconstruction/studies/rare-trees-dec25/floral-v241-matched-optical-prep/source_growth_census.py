"""Exact current V241 upper leader source clock and inspection targets.
Pure graph/schedule, not a rendered/native measurement.
"""
from pathlib import Path
import sys,hashlib,json,math
D=Path(__file__).resolve().parent.parent/'floral-pair-engine-v2.3-root-ribs'
assert hashlib.sha256((D/'plant_graph.py').read_bytes()).hexdigest()=='9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e'
assert hashlib.sha256((D/'animation_plan.py').read_bytes()).hexdigest()=='fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7'
sys.path.insert(0,str(D))
from plant_graph import graph,ArcPath,length_fraction
from animation_plan import scale_rows,pioneer_rows,foliage_rows
def eval(rows,f):
 if f<=rows[0][0]:return rows[0][1]
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<b:return x+(y-x)*(f-a)/(b-a)
 return rows[-1][1]
species=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);path=ArcPath(axes[0].points,axes[0].radii)
 fork=min((a for a in axes if a.order==1),key=lambda a:a.station)
 juv=min((i for i,q in enumerate(sites) if q.get('juvenile')),key=lambda i:sites[i]['station'])
 pioneers=[(i,q,scale_rows(pioneer_rows(q))) for i,q in enumerate(sites) if q.get('interim')]
 terminal=[(i,q,scale_rows(foliage_rows(q))) for i,q in enumerate(sites) if not q.get('juvenile') and not q.get('interim')]
 frames=[]
 for f in (1,85,140,180,205,258,365,390 if slug.startswith('camellia') else 407,533,648,720):
  front=length_fraction(axes[0],f);apex=path.at(front)[0]
  lp=[(i,q,eval(t,f)) for i,q,t in pioneers if q['axis']==0 and q['station']<=front]
  active=[x for x in lp if x[2]>.45];onset=[x for x in lp if x[2]>.05]
  top=max((x[1]['station'] for x in active),default=None);top_onset=max((x[1]['station'] for x in onset),default=None)
  frames.append(dict(source_frame=f,leader_length_fraction=front,live_source_leader_tip_m=apex,highest_pioneer_station_scale_above_045=top,source_arc_gap_to_tip_m=(front-top)*path.length if top is not None else None,highest_pioneer_station_scale_above_005=top_onset,source_arc_gap_to_tip_with_small_new_leaf_m=(front-top_onset)*path.length if top_onset is not None else None,source_active_pioneer_cohorts=sum(eval(t,f)>.45 for i,q,t in pioneers),source_active_terminal_cohorts=sum(eval(t,f)>.45 for i,q,t in terminal),leader_source_pioneer_count_reached=len(lp)))
 species.append(dict(species=slug,lower_primary_fork_axis=fork.id,lower_primary_fork_source_station=fork.station,lower_primary_fork_source_born=fork.birth,lower_primary_fork_source_full=fork.end,lower_primary_fork_source_seat_m=path.at(fork.station)[0],oldest_juvenile_surface_seat=juv,oldest_juvenile_source_station=sites[juv]['station'],oldest_juvenile_source_birth=sites[juv]['birth'],source_frames=frames))
print(json.dumps(dict(scope='Exact V241 unchanged V23 major growth/site/pioneer source schedule only. Gap measures arc to highest scaled pioneer cohort; ignores tiny separate meristem and V241 lower juvenile shoots. Not a native geometry/leaf visibility or pixel measurement.',species=species),indent=2))
