"""Distinct Cam root4 shallow crest candidate with exact held bridge
support sectors4–6 preserved. Root6 max crest belongs to its measured
fold-prone support fan; do not alter root6 without local collar redesign.
Existing real root grade bands, ground, clocks, parent hole and distal
geometry untouched. No arbitrary soil burial.
"""
from floral_ap3_juvenile_root_transition_dec28 import transition
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def shallow_crest(skin,pts,frame,basal):
 assert skin.slug=='camellia-japonica' and basal>0
 age=smooth((frame-57)/48)*(1-smooth((frame-140)/123));out=list(pts);metrics=[]
 for i,(axis,k,col) in enumerate(skin.descriptors):
  if axis!=4 or k!=0:continue
  x,y,z=pts[i];grade=skin.root_grade.low(x,y);h=z-grade
  # True held bridge triangles connect original child sectors4–6.
  # Maintain these support vertices exactly. Adjacent sector3 blends
  # rather than introducing an abrupt angular shoulder into that fan.
  fan=(0. if col in(4,5,6)else .35 if col in(3,7)else 1.)
  excess=max(0.,h-.22*basal)
  d=.58*excess*smooth(excess/(.25*basal))*age*fan
  if d>0:out[i]=(x,y,z-d)
  metrics.append(dict(axis=axis,vertex=i,sector=col,original_grade_height_m=h,new_grade_height_m=h-d,lowering_m=d,actual_held_fan_protected=col in(4,5,6)))
 return transition(skin,out,frame,basal),metrics
