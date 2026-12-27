"""Cercis primary remap age envelope corrected for young birth continuity.
Substantive V1.1 geometry values at actual f82/f106 stay exact because all
five real measured primary arcs exceed the startup saturation boundary.
For a fixed source time and protected prefix length, target distal arc is
strictly increasing in original physical length. First derivative at the
start and saturation is continuous; no abrupt juvenile near-birth stall.
Actual full geometry chronology and contacts still require verification.
"""
import numpy as np
B={'arm/00':.52,'arm/01':.48,'arm/02':.46,'arm/03':.42}
A=.055;SPAN=.24;POWER=1.2
def smooth(u):return u*u*(3-2*u)
def startup(arc):
 u=float(np.clip((arc-A)/SPAN,0.,1.));v=u**POWER
 return 2*v-v*v
def startup_derivative(arc):
 u=(arc-A)/SPAN
 if not 0<u<1:return 0.
 v=u**POWER
 return 2*POWER*u**(POWER-1)*(1-v)/SPAN
def growth_beta(frame,actual_arc,owner,branch_birth):
 age=1-smooth(float(np.clip((frame-112)/81,0,1)))
 return B[owner]*startup(actual_arc)*age
def target_derivative(arc,protected_prefix,owner,age_restore=1.):
 if not 0<=protected_prefix<=arc or not 0<=age_restore<=1.:raise ValueError('physical prefix/age envelope')
 return 1.-B[owner]*age_restore*(startup(arc)+(arc-protected_prefix)*startup_derivative(arc))
