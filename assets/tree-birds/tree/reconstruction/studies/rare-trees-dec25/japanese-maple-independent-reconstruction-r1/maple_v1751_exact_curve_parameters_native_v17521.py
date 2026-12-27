"""Exact original V1751 curve parameter functions only; source triangle
screen remains in original SciPy source compiler, not a Blender runtime
stock import. Function bodies preserved literally."""
import numpy as np
from maple_source_age_pose_and_organ_clock_v175 import smooth
from maple_v173_actual_first_opposite_node_attachment import fraction
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
def parameters(D,V,age,leaf):
 ring=D['axis_records'][0]['mesh_rings'];c2=V[ring[2]].mean(0);c3=V[ring[3]].mean(0);c4=V[ring[4]].mean(0);axis=unit(c4-c3);lower=unit(c3-c2);bend=lower-axis*float(lower@axis)
 if np.linalg.norm(bend)<1e-9:bend=np.asarray(D['axis_records'][0]['source_V'][3]);bend-=axis*float(bend@axis)
 bend=unit(bend);t,_=fraction(leaf,age);t=float(np.clip(t,.025,.93));span=float(np.linalg.norm(c4-c3));envelope=float(smooth((age-leaf['actual_original_birth_age'])/.025)*(1-smooth((age-1.15)/1.45)));amp=min(.0032,.055*span)*envelope
 ts=np.r_[0.,.5*t,t,t+(1.-t)*np.arange(1,7)/6.];return ts,bend,amp,span
