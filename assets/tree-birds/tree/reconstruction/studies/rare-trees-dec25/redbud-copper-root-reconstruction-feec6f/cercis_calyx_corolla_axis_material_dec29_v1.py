"""Orient each existing Cercis pea-flower calyx along its own corolla axis,
rather than the original global Z ellipsoid. Original calyx center,
dimensions, material, topology and stem/petal positions unchanged.
"""
import numpy as np
def orient_points(points,center,u,v,z):
 c=np.asarray(center,float);R=np.array([u,v,z],float).T
 if not np.allclose(R.T@R,np.eye(3),atol=1e-12) or np.linalg.det(R)<.999999:raise RuntimeError('actual flower tissue frame must be right handed')
 return (np.asarray(points,float)-c)@R.T+c
def ellipsoid_on_corolla(p,center,radii,colors,u,v,z,m=1,count=7,bands=5):
 start=len(p.v)
 p.ellipsoid(center,radii,colors,m,count,bands)
 p.v[start:]=[tuple(x) for x in orient_points(p.v[start:],center,u,v,z)]
 p.alt[start:]=[tuple(x) for x in orient_points(p.alt[start:],center,u,v,z)]
