"""Same qualified f85 root2/3 material identities at later living dates,
transported on actual developmental parent chart. Original section clocks,
root front and radius fields, terrain remain actual. No native claim."""
import json,math,inspect,textwrap,numpy as np
import vascular_skin_final as vascular
from copy import copy
from pathlib import Path
from plant_graph import graph,length_fraction,depth_fraction,smooth
from vascular_skin_final import Skin,basis,TAU
from floral_ap3_camellia_root2_developmental_material_dec29 import Root2Live
from floral_ap3_camellia_root3_developmental_material_v2_dec29 import Root3Live
from floral_ap3_camellia_root23_basal_meridian_sleeve_dec29 import source as qualified,unit
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
P=json.load(open(D/'floral-ap3-camellia-root23-basal-meridian-sleeve-f85-dec29-proof.json'))
M2=json.load(open(D/'floral-ap3-camellia-root2-developmental-material-f85-dec29-proof.json'))['meta']
def current_living_positions():
 # Existing original taper incorrectly uses adult nominal station at the
 # crossing. A root's actual material first live ring must use real mapped
 # physical u throughout root development, like the existing branch neck.
 src=textwrap.dedent(inspect.getsource(Skin.positions));old="collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6)"
 new=old+" or (self.slug=='camellia-japonica' and i in (2,3) and k==0 and a.birth<=frame and front>1e-6)"
 assert src.count(old)==1;ns=dict(vars(vascular));exec(compile(src.replace(old,new),__file__,'exec'),ns);return ns['positions']
class BothLive(Skin):positions=current_living_positions()
def context():
 _,_,V,H,_,_,_=qualified();assert P['pass_local'] and phash(V)==P['new_world'] and fhash(H)==P['new_faces']
 return V,H
def source(f,ctx):
 V,H=ctx;assert f>=85
 cfg,axes,_=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');W=np.asarray(s.positions(f));F=s.faces;B=len(W);meta=[]
 if f==85:return W,F,V.copy(),H,dict(exact_qualified_reference=True)
 out=list(W)
 def material(axis,cls,m):
  live=copy(s);live.__class__=cls;live.descriptors=list(s.descriptors);ids={d:j for j,d in enumerate(live.descriptors)};h=next(q for q in s.plans[0]['holes']if q['child']==axis)
  for k in range(h['r0'],h['r1']):
   for c in range(h['j0'],h['j0']+h['w']):
    for r,i in ((k,c),(k,c+1),(k+1,c+1),(k+1,c)):
     key=(0,r,i%48)
     if key not in ids:ids[key]=len(live.descriptors);live.descriptors.append(key)
  X=np.asarray(live.positions(f));ring=[ids[axis,0,j]for j in range(16)];R=X[ring];center=R.mean(0)
  change=np.flatnonzero(np.any(X[:B]!=W,axis=1));assert all(s.descriptors[j][0]in(2,3) and s.descriptors[j][1]==0 for j in change)
  out.extend(X[B:]);base=len(out);rim=[]
  # Exact f85 chart cells and barycentric material coordinates are retained:
  # no new topology or sliding nearest-world projection at subsequent dates.
  for q in m['actual_original_root_section_sector_witnesses']:
   (k,c)=q['material_key'];a,b=q['actual_chart'];a-=math.floor(a);b-=k
   corners=X[[ids[0,k,c],ids[0,k,(c+1)%48],ids[0,k+1,(c+1)%48],ids[0,k+1,c]]]
   z=((1-a)*corners[0]+(a-b)*corners[1]+b*corners[2] if b<=a else (1-b)*corners[0]+a*corners[2]+(b-a)*corners[3]);rim.append(z)
  I=np.asarray(rim);out.extend(I)
  a=axes[axis];path=s.paths[axis];front=length_fraction(a,f);depth=depth_fraction(a,f);fraction=1-(1-smooth((f-180)/83))*(1-max(.15,min(1.,1.65*depth_fraction(axes[0],f)))) if f<263 else 1.
  u0=min(front,s.start[axis])*fraction+max(0,s.start[axis]-front)*.000018
  assert 0<u0<front;offset=center-np.asarray(path.at(u0)[0]);us=s.plans[axis]['us'];w=max(.008,min(.10,3*a.radii[0]/path.length));rows=[]
  for j,v in zip(ring,R):out[j]=v
  for k,nominal in enumerate(us):
   if k==0:continue
   u=u0+(front-u0)*(nominal-us[0])/(1-us[0]);Q,t,r=path.at(u);Q=np.asarray(Q)+offset;x,y,_=basis(t,s.ref[axis]);r*=depth*(.09+.91*smooth((front-u)/w) if front<.999999 else 1.)
   rr=np.asarray([Q+np.asarray(s.radial(axis,u,TAU*j/16,x,y,r))for j in range(16)]);dz=max(0.,max(z-s.root_grade.low(x,y)for x,y,z in rr)+.002);old=rr.copy();rr[:,2]-=dz
   assert np.max(np.abs((rr-rr.mean(0))-(old-old.mean(0))))<1e-12
   for j,v in enumerate(rr):out[ids[axis,k,j]]=v
   rows.append(dict(original_ring=k,actual_station=u,actual_radius_m=r,grade_shift_m=dz))
  assert abs(rows[-1]['actual_station']-front)<1e-12
  f85=M2 if axis==2 else P['root3'];radii=np.linalg.norm(R-center,axis=1);assert max(radii)>=max(f85['actual_live_root_ring_radii_m']) if f>85 else True;meta.append(dict(axis=axis,actual_f85_reference_max_radius_m=max(f85['actual_live_root_ring_radii_m']),actual_current_max_radius_m=float(max(radii)),actual_effective_living_radius_without_nominal_threshold=True,clock=[a.birth,a.end],actual_root_front=front,actual_first_living_station=u0,actual_root_path_span_m=(front-u0)*path.length,material_rim_ids=list(range(base,base+16)),actual_radius_m=np.linalg.norm(R-center,axis=1).tolist(),rings=rows))
  return I,R
 I2,R2=material(2,BothLive,M2);I3,R3=material(3,BothLive,P['root3'])
 cap=next(x for x in H if len(x)==48 and all(s.descriptors[j][0:2]==(0,0)for j in x));points=W[list(cap)];C=points.mean(0);N=unit(np.cross(points[1]-points[0],points[2]-points[1]));assert max(abs((points-C)@N))<1e-10
 radial=I3.mean(0)-C;M=unit(radial-N*(radial@N));axial=max(float(max((points-I3[j])@M))for j in range(16));available=float((R3.mean(0)-I3.mean(0))@M);length=max(axial+.000025,.000025);assert 0<length<available-.000025,('finite material sleeve interval unavailable',f,length,available)
 S=I3+M*length;assert max((I3-C)@N)<0 and min((S-C)@M)>max((points-C)@M)
 assert max(z-s.root_grade.low(x,y)for x,y,z in S)<=max(-.002,max(z-s.root_grade.low(x,y)for x,y,z in I3))+1e-12
 out.extend(S);Z=np.asarray(out);assert len(Z)==len(V);changed=np.flatnonzero(np.any(Z[:B]!=W,axis=1));assert all(s.descriptors[j][0]in(2,3)for j in changed)
 return W,F,Z,H,dict(exact_original_qualified_face_hash=fhash(H),original_other_geometry_exact=True,actual_root_clocks=meta,material_meridian_sleeve_length_m=length,actual_cap_clearance_m=float(min((S-C)@M)-max((points-C)@M)),actual_basal_plane_exact=True)
