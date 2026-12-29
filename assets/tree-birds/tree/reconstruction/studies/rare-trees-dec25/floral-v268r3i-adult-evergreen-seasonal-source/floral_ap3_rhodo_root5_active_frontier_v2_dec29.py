"""Actual Rhodo root5 f115 independent true parent material aperture,
original root physical living section and original active underground
path, preserving source curve and cambial radius. Old compact hold stays."""
import numpy as np
from plant_graph import graph,length_fraction,depth_fraction,smooth
from vascular_skin_final import Skin,basis,TAU
from floral_ap3_rhodo_root5_developmental_material_v2_dec29 import source as material
def source(f=115):
 W,F,Z,H,m=material(f);cfg,axes,_=graph('rhododendron-arboreum');s=Skin(cfg,axes,'rhododendron-arboreum');a=axes[5];path=s.paths[5];us=s.plans[5]['us'];n=s.plans[5]['n'];assert n==16;ids={(k,c):j for j,(axis,k,c)in enumerate(s.descriptors)if axis==5};ring0=np.asarray([ids[0,c]for c in range(n)]);assert list(ring0)==m['actual_original_root_first_ring_ids'];center=Z[ring0].mean(0);front=length_fraction(a,f);depth=depth_fraction(a,f);u0=m['actual_live_first_ring_effective_station'];assert u0<front and front==m['actual_root_front'];offset=center-np.asarray(path.at(u0)[0]);V=Z.copy();rows=[]
 for k,nominal in enumerate(us):
  if k==0:continue
  u=u0+(front-u0)*(nominal-us[0])/(1-us[0]);Q,t,r=path.at(u);Q=np.asarray(Q)+offset;x,y,_=basis(t,s.ref[5]);w=max(.008,min(.10,3*a.radii[0]/path.length));r*=depth*(.09+.91*smooth((front-u)/w));rr=np.asarray([Q+np.asarray(s.radial(5,u,TAU*j/n,x,y,r))for j in range(n)]);old=rr.copy();dz=max(0.,max(z-s.root_grade.low(x,y)for x,y,z in rr)+.002);rr[:,2]-=dz;assert np.max(np.abs((rr-rr.mean(0))-(old-old.mean(0))))<1e-12;row=[ids[k,c]for c in range(n)];V[row]=rr;rows.append(dict(original_ring=k,actual_current_station=u,actual_radius_m=r,actual_grade_shift_m=dz,actual_grade_max_m=float(max(z-s.root_grade.low(x,y)for x,y,z in rr))))
 assert np.array_equal(V[ring0],Z[ring0])and abs(rows[-1]['actual_current_station']-front)<1e-12
 m.update(actual_live_ring_unchanged=True,actual_original_root_clock=[a.birth,a.end],actual_grown_path_span_m=(front-u0)*path.length,actual_original_active_rows=rows)
 return W,F,V,H,m
