"""Mass-inspired, bounded response to the *existing* trailing-breeze curve.

These are visual stage parameters in native Blender frames, not measured
weight, wind speed or a claim of species-specific mechanical coefficients.
"""
from math import exp
import numpy as np
PARENT='a94a496bdeb3d2d581d29af6227dbee796468617743ba5918da25d86a6554b9b'
PARENT_COMMIT='12bafd7d7085ea1b4d7271a09b164366b27f4b87'
NAME='Yuragi'
BAND=((664,739),(1007,1088))
# Publish no motion during the edit-in or out, or near actual inherited
# petal and flower release hand-offs. Changes in the fast flora calendar
# remain distinct from physics explicitly authored on those same dates.
def ease(t):
    t=min(1.,max(0.,float(t)))
    return t*t*t*(10.+t*(-15.+6.*t))
def guard(f,lo,hi,events):
    return ease((f-lo)/9.)*ease((hi-f)/9.)*min((ease((abs(f-t)-4.)/8.)for t in events),default=1.)
def retard(curve,f,half_life):
    # A causal local mean of the stylized breeze. Immediate samples
    # contribute most; older samples die away monotonically.
    offsets=np.arange(0.,26.,1.)
    weights=np.exp2(-offsets/half_life)
    return float(np.dot(weights,[curve.evaluate(f-float(x)) for x in offsets])/weights.sum())
def mix(q):
    # Added deformation grows gradually below Musubi's exact collar. The
    # first three control rings are byte-for-byte outside this new field.
    t=np.clip((np.asarray(q,dtype='d')-2.)/10.,0.,1.)
    return ease_vec(t)
def ease_vec(t):
    return t*t*(3.-2.*t)
def vector(a,key):
    w=np.empty(len(a)*3,dtype='f')
    a.foreach_get('co',w)
    return w.reshape(-1,3).astype('d')
def local_ring_weights(shape):
    b=vector(shape.reference_key.data,'co')
    k=shape.key_blocks['Trailing breeze']
    assert k.relative_key==shape.reference_key and b.shape==(65,3)
    axis_delta=vector(k.data,'co')-b
    limited=(axis_delta.reshape(13,5,3)*mix(np.arange(13))[:,None,None]).reshape(65,3)
    limited[:15]=0.
    return b,axis_delta,limited
def offset_at(point_z,centre,delta):
    i=np.argsort(centre[:,2])
    return np.array([np.interp(point_z,centre[i,2],delta[i,j])for j in range(3)])
