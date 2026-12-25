"""Exact authored Camellia cohort interpolation for independent stock reopen.
Native author used sampled cubic tracks written to LINEAR F-curves. This checks
actual per-site native scale and separate geometric petal position fraction;
scale alone is not an open corolla. No Blender dependency here, no author edit.
"""
from bisect import bisect_right
from animation_plan import flower_rows,scale_rows,flower_schedule,flower_open_rows
WITNESS_FRAMES=(628,648,659,680,710,720)
TOL=5e-5

def at(rows,f):
 if f<=rows[0][0]:return rows[0][1]
 if f>=rows[-1][0]:return rows[-1][1]
 i=bisect_right([t for t,v in rows],f)-1;(a,x),(b,y)=rows[i:i+2]
 return x+(y-x)*(f-a)/(b-a)

def tracks(sites):
 result={}
 for i,s in enumerate(sites):
  if not s['flower']:continue
  b,c,r,_=flower_rows(s,False)
  result[i]=(scale_rows(b),scale_rows(c),scale_rows(r),tuple(flower_open_rows(s,False)))
 return result

def expected_at(plant_tracks,frame):return {i:tuple(at(rows,frame) for rows in t) for i,t in plant_tracks.items()}

def cohort_counts(values):
 return dict(total_sites=len(values),visible_protective_buds=sum(b>.4 for b,c,r,u in values),
  closed_bud_sites=sum(b>.4 and c<=.6 and u<=.001 for b,c,r,u in values),
  enlarged_corolla_sites=sum(c>.6 for b,c,r,u in values),
  partially_emerging_sites=sum(c>.6 and .001<u<=.6 for b,c,r,u in values),
  substantially_unfolded_bloom_sites=sum(c>.6 and u>.6 for b,c,r,u in values),
  near_fully_unfolded_bloom_sites=sum(c>.6 and u>.9 for b,c,r,u in values),
  visible_fruit_sites=sum(r>.3 for b,c,r,u in values),max_actual_open_fraction=max(u for b,c,r,u in values))

def discrete(counts):return {k:v for k,v in counts.items() if k!='max_actual_open_fraction'}

def verify_progression(table):
 # Real phenological brackets, not a relaxed f648 threshold. Prior to the
 # first returning cohort all corollas are closed. Winter Camellia then has
 # a transition with protective buds and emerging folded petal surfaces.
 a,b,c,d,e,g=(table[str(f)] for f in WITNESS_FRAMES);n=a['total_sites']
 assert all(x['total_sites']==n for x in (a,b,c,d,e,g))
 assert a['closed_bud_sites']>.90*n and a['enlarged_corolla_sites']==0 and a['max_actual_open_fraction']<=TOL
 assert 0<b['closed_bud_sites']<n and 0<b['partially_emerging_sites']<n and b['substantially_unfolded_bloom_sites']==0 and .08<b['max_actual_open_fraction']<.55
 assert c['partially_emerging_sites']>b['partially_emerging_sites'] and c['max_actual_open_fraction']>b['max_actual_open_fraction'] and c['substantially_unfolded_bloom_sites']==0
 assert d['substantially_unfolded_bloom_sites']>0 and d['near_fully_unfolded_bloom_sites']>0 and d['visible_protective_buds']<b['visible_protective_buds'] and d['partially_emerging_sites']>0
 assert e['visible_protective_buds']==0 and e['closed_bud_sites']==0 and e['partially_emerging_sites']==0 and e['substantially_unfolded_bloom_sites']==n and e['near_fully_unfolded_bloom_sites']>.85*n
 assert g['visible_protective_buds']==0 and g['closed_bud_sites']==0 and g['partially_emerging_sites']==0 and g['substantially_unfolded_bloom_sites']==n and g['near_fully_unfolded_bloom_sites']==n and abs(g['max_actual_open_fraction']-1)<TOL

def endpoints(sites):
 ids=[i for i,s in enumerate(sites) if s['flower']]
 early=min(ids,key=lambda i:(flower_schedule(sites[i],False)[3],i));late=max(ids,key=lambda i:(flower_schedule(sites[i],False)[3],i))
 return early,late
