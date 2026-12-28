"""Exact original Cam three-valve endpoints and delays, real rigid
hinge rotation instead of old chord-interpolated shell shrink. Original
maturity/seed release dates unchanged; true attached basal faces remain.
"""
import numpy as np
from floral_ap3_camellia_actual_capsule_opening_geometry_dec28 import parts,pose
from floral_ap3_rhodo_true_fruit_hinge_clearance_dec28 import valve_rotation
def prepare(g):
 P=np.asarray(g.v);T=np.asarray([x[0]for x in g.capsule_fields]);R=[]
 for v in g.capsule_valves:
  rec=valve_rotation(g,P,T,v);R.append((rec,v['delay']))
 return P,T,R
def rigid(g,u,prepared=None):
 P,T,R=prepare(g)if prepared is None else prepared;X=P.copy()
 for (ids,h,axis,theta),delay in R:
  k=float(np.clip((u-delay)/(1-delay),0.,1.));Q=P[ids]-h
  if k==1:X[ids]=T[ids];continue
  if k==0:continue
  t=theta*k
  X[ids]=h+Q*np.cos(t)+np.cross(axis,Q)*np.sin(t)+(Q@axis)[:,None]*axis*(1-np.cos(t))
 return X
