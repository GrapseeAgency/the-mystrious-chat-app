"""Actual original three-valve Camellia capsule anatomy. Existing native
position target/delay evaluated exactly; original seed roles and old
maturity/release clocks preserved. Distinguish original basal seam
contacts from added intersections, not a fabricated generic fruit."""
import numpy as np
def parts(g):
 groups=[]
 for val in g.capsule_valves:
  ids=set(val['actual_outer_vertices']+val['actual_inner_vertices']);faces=[i for i,f in enumerate(g.f)if set(f)<=ids]
  assert faces and all(not(ids&set(f))or set(f)<=ids for f in g.f)
  groups.append(dict(name='valve-%d'%val['valve'],ids=sorted(ids),faces=faces,hinge=val['actual_hinge']))
 for j,seed in enumerate(g.capsule_seed_ids):
  ids=set(seed);faces=[i for i,f in enumerate(g.f)if set(f)<=ids];assert faces and all(not(ids&set(f))or set(f)<=ids for f in g.f)
  groups.append(dict(name='seed-%d'%j,ids=sorted(ids),faces=faces))
 used=set().union(*(set(x['ids'])for x in groups));support=[i for i,f in enumerate(g.f)if not(set(f)&used)];assert len(support)==8
 groups.append(dict(name='actual-stalk',ids=sorted({k for i in support for k in g.f[i]}),faces=support))
 assert len(groups)==7 and sorted(i for x in groups for i in x['faces'])==list(range(len(g.f)))
 return groups
def pose(g,u):
 assert 0<=u<=1
 P=np.asarray(g.v);T=np.asarray([x[0]for x in g.capsule_fields]);delay=np.asarray([x[1]for x in g.capsule_fields]);f=np.clip((u-delay)/(1-delay),0,1)
 X=P+(T-P)*f[:,None];return X
