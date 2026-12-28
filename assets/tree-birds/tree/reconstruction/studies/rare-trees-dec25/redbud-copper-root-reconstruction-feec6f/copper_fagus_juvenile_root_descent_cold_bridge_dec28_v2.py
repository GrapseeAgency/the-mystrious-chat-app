"""Refine the existing two-ring Fagus root bridge, holding topology fixed.

V1 cold factory f9 had one actual reversed changed triangle. V2 permits
only stable per-root bridge displacement weights, selected from physical
source ring-center arclength and local normal/area predicates at the saved
young dates. All rigid-descended shafts, caps and original stem apertures
stay exactly V1. This is a bounded source candidate, not native acceptance.
"""
from __future__ import annotations
import numpy as np
from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import root_descent,shaft_ids

def bridge_indices(layout,key):
    return tuple(np.asarray(r,dtype=int) for r in layout.sockets[key]['transitionRings'])

def bridge_arclength(layout,key,x):
    s=layout.sockets[key]
    ids=(np.asarray(s['boundary'],dtype=int),*bridge_indices(layout,key),shaft_ids(layout,key)[0])
    centers=np.asarray([np.mean(x[q].astype(float),axis=0) for q in ids])
    l=np.linalg.norm(np.diff(centers,axis=0),axis=1)
    total=float(l.sum());u=np.cumsum(l)[:2]/max(total,1e-20)
    return l,u*u*(3.-2.*u)

def apply_weights(tree,layout,x,grade,f,weights):
    y,moves=root_descent(tree,layout,x,grade,f)
    for m in moves:
        pair=weights.get(m.axis)
        if pair is None:continue
        a,b=map(float,pair)
        if not 0.<a<b<1.:raise ValueError('bridge weights must be strictly monotone')
        for q,w in zip(bridge_indices(layout,m.axis),(a,b)):
            y[q,2]=(x[q,2].astype(float)-m.depth_m*w).astype('<f4')
        # All existing parent aperture vertices remain exact.
        boundary=layout.sockets[m.axis]['boundary']
        if not np.array_equal(x[boundary],y[boundary]):raise RuntimeError('original aperture changed')
    return y,moves
