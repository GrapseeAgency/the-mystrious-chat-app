"""Actual young root2/3 ring0 cross-sections entirely above true grade.
Bring part of each continuous root section into its original loam while
preserving cross-sectional geometry, original x/y and all identities.
No arbitrary vertex flattening or decorative soil mask. Source only."""
import numpy as np

def lower_sections(skin,points,f):
 assert f==115 and skin.slug=='camellia-japonica';out=list(points);meta=[]
 for i in (2,3):
  ids=[j for j,(a,k,c) in enumerate(skin.descriptors)if a==i and k==0];assert len(ids)==16;P=np.asarray(points)[ids];C=P.mean(0);R=np.linalg.norm(P-C,axis=1);H=np.asarray([z-skin.root_grade.low(x,y)for x,y,z in P]);assert min(H)>0
  # Translate by enough to engage at least the first real root sector,
  # bounded at 0.65 local section radius. Distal ring and parent fixed.
  d=min(float(max(R)*.65),float(np.quantile(H,.28)+.0004));assert d>0
  for j in ids:x,y,z=points[j];out[j]=(x,y,z-d)
  Q=np.asarray(out)[ids];L=np.asarray([z-skin.root_grade.low(x,y)for x,y,z in Q]);assert np.max(np.abs((P-C)-(Q-Q.mean(0))))<1e-12
  meta.append(dict(axis=i,ids=ids,actual_dose_m=d,actual_original_local_radius_m=float(max(R)),actual_original_grade_min_m=float(min(H)),actual_original_grade_max_m=float(max(H)),actual_new_grade_min_m=float(min(L)),actual_new_grade_max_m=float(max(L)),actual_original_positive=int(sum(H>0)),actual_new_positive=int(sum(L>0)),same_section_exact=True))
 return out,meta
