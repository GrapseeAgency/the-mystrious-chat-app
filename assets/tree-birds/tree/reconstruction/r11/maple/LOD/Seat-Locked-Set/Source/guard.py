"""Detached seat guard independent of Blender scene/device dimensions."""
import numpy as np
def seat_guard(p,t,mat):
    # Native lamina/stalk can be separate shells without shared vertex IDs.
    # Guard numerical source proximity, not biological or installed clearance.
    nonlamina=np.unique(t[mat!=1])
    lamina=np.unique(t[mat==1])
    span=float(np.ptp(p,axis=0).max())
    radius=.01*span
    x=p[lamina].astype(np.float64); y=p[nonlamina].astype(np.float64)
    d2=np.min(np.sum((x[:,None,:]-y[None,:,:])**2,axis=2),axis=1)
    core=lamina[d2<radius*radius]
    assert len(core)>0 and span>0
    # Lock every incident lamina face of the close source vertices, all its
    # endpoint vertices, and every non-lamina face including disconnected hairs.
    lock=(mat!=1)|np.any(np.isin(t,np.r_[nonlamina,core]),axis=1)
    assert np.count_nonzero((mat==1)&lock)>0
    return lock,dict(native_local_max_axis_span=span,seat_proximity_guard_radius_local=radius,
         source_shell_nearest_vertex_separation_local=float(np.sqrt(d2.min())),
         guard_core_lamina_vertex_count=len(core))
