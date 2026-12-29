"""Same qualified f115 root5/6 material identities at later living dates,
transported on actual developmental parent chart. Original section clocks,
root front and radius fields, terrain remain actual. No native claim."""
import json,math,inspect,textwrap,ast,numpy as np
import vascular_skin_final as vascular
from copy import copy
from pathlib import Path
from plant_graph import graph,length_fraction,depth_fraction,smooth
from vascular_skin_final import Skin,basis,TAU
from floral_ap3_rhodo_root6_developmental_material_dec29 import Root6Live
from floral_ap3_rhodo_root5_developmental_material_v3_dec29 import Root5Live
from floral_ap3_rhodo_root56_basal_meridian_sleeve_v3_dec29 import source as qualified,unit
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
P=json.load(open(D/'floral-ap3-rhodo-root56-basal-meridian-sleeve-v3-f115-dec29-proof.json'))
P0=P;P=P0['actual_developmental_material'];M2=P['root6']
def current_living_positions():
 # Existing original taper incorrectly uses adult nominal station at the
 # crossing. A root's actual material first live ring must use real mapped
 # physical u throughout root development, like the existing branch neck.
 src=textwrap.dedent(inspect.getsource(Skin.positions));old="collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6)"
 new=old+" or (self.slug=='rhododendron-arboreum' and i in (5,6) and k==0 and a.birth<=frame and front>1e-6)"
 assert src.count(old)==1;ns=dict(vars(vascular));exec(compile(src.replace(old,new),__file__,'exec'),ns);return ns['positions']
class BothLive(Skin):positions=current_living_positions()
def context():
 _,_,V,H,_=qualified();assert P0['pass_local'] and phash(V)==P0['actual_world'] and fhash(H)==P0['actual_faces']
 return V,H
def source(f,ctx):
 V,H=ctx;assert f>=115
 cfg,axes,_=graph('rhododendron-arboreum');s=Skin(cfg,axes,'rhododendron-arboreum');W=np.asarray(s.positions(f));F=s.faces;B=len(W);meta=[]
 if f==115:return W,F,V.copy(),H,dict(exact_qualified_reference=True)
 out=list(W)
 def material(axis,cls,m):
  live=copy(s);live.__class__=cls;live.descriptors=list(s.descriptors);ids={d:j for j,d in enumerate(live.descriptors)};h=next(q for q in s.plans[0]['holes']if q['child']==axis)
  for k in range(h['r0'],h['r1']):
   for c in range(h['j0'],h['j0']+h['w']):
    for r,i in ((k,c),(k,c+1),(k+1,c+1),(k+1,c)):
     key=(0,r,i%48)
     if key not in ids:ids[key]=len(live.descriptors);live.descriptors.append(key)
  X=np.asarray(live.positions(f));ring=[ids[axis,0,j]for j in range(16)];R=X[ring];center=R.mean(0)
  change=np.flatnonzero(np.any(X[:B]!=W,axis=1));assert all(s.descriptors[j][0]in(5,6) and s.descriptors[j][1]==0 for j in change)
  out.extend(X[B:]);base=len(out);rim=[]
  # Exact f115 chart cells and barycentric material coordinates are retained:
  # no new topology or sliding nearest-world projection at subsequent dates.
  for q in m['actual_original_root_section_sector_witnesses']:
   (k,c)=q['material_key'];a,b=q['actual_chart'];a-=math.floor(a);b-=k
   corners=X[[ids[0,k,c],ids[0,k,(c+1)%48],ids[0,k+1,(c+1)%48],ids[0,k+1,c]]]
   z=((1-a)*corners[0]+(a-b)*corners[1]+b*corners[2] if b<=a else (1-b)*corners[0]+a*corners[2]+(b-a)*corners[3]);rim.append(z)
  I=np.asarray(rim);out.extend(I)
  a=axes[axis];path=s.paths[axis];front=length_fraction(a,f);depth=depth_fraction(a,f);fraction=1-(1-smooth((f-180)/83))*(1-max(.15,min(1.,1.65*depth_fraction(axes[0],f)))) if f<263 else 1.
  u0=min(front,s.start[axis])*fraction+max(0,s.start[axis]-front)*.000018
  assert 0<u0<front
  if axis==5:
   T=unit(path.at(u0)[1]);need=max(0.,float((I.mean(0)-center)@T)+.5*float(max(np.linalg.norm(R-center,axis=1))))
   before=u0;hi=front-1e-8
   def shift(t):return np.asarray(path.at(t)[0])-np.asarray(path.at(before)[0])
   assert shift(hi)@T>=need
   lo=u0
   for _ in range(60):
    mid=(lo+hi)/2
    if shift(mid)@T<need:lo=mid
    else:hi=mid
   delta=shift(hi);R=R+delta;center=R.mean(0);u0=hi
  offset=center-np.asarray(path.at(u0)[0]);us=s.plans[axis]['us'];w=max(.008,min(.10,3*a.radii[0]/path.length));rows=[]
  for j,v in zip(ring,R):out[j]=v
  for k,nominal in enumerate(us):
   if k==0:continue
   u=u0+(front-u0)*(nominal-us[0])/(1-us[0]);Q,t,r=path.at(u);Q=np.asarray(Q)+offset;x,y,_=basis(t,s.ref[axis]);r*=depth*(.09+.91*smooth((front-u)/w) if front<.999999 else 1.)
   rr=np.asarray([Q+np.asarray(s.radial(axis,u,TAU*j/16,x,y,r))for j in range(16)]);dz=max(0.,max(z-s.root_grade.low(x,y)for x,y,z in rr)+.002);old=rr.copy();rr[:,2]-=dz
   assert np.max(np.abs((rr-rr.mean(0))-(old-old.mean(0))))<1e-12
   for j,v in enumerate(rr):out[ids[axis,k,j]]=v
   rows.append(dict(original_ring=k,actual_station=u,actual_radius_m=r,grade_shift_m=dz))
  assert abs(rows[-1]['actual_station']-front)<1e-12
  f115=M2 if axis==6 else P['root5'];radii=np.linalg.norm(R-center,axis=1);assert max(radii)>=max(f115['actual_live_root_ring_radii_m']) if f>115 else True;meta.append(dict(axis=axis,actual_f115_reference_max_radius_m=max(f115['actual_live_root_ring_radii_m']),actual_current_max_radius_m=float(max(radii)),actual_effective_living_radius_without_nominal_threshold=True,clock=[a.birth,a.end],actual_root_front=front,actual_first_living_station=u0,actual_root_path_span_m=(front-u0)*path.length,material_rim_ids=list(range(base,base+16)),actual_radius_m=np.linalg.norm(R-center,axis=1).tolist(),rings=rows))
  return I,R
 I2,R2=material(6,BothLive,M2);I3,R3=material(5,BothLive,P['root5'])
 cap=next(x for x in H if len(x)==48 and all(s.descriptors[j][0:2]==(0,0)for j in x));points=W[list(cap)];C=points.mean(0);N=unit(np.cross(points[1]-points[0],points[2]-points[1]));assert max(abs((points-C)@N))<1e-10
 # Later actual thicker root can follow its true curved proximal arc
 # without requiring the conservative all-points-above-infinite-plane
 # condition used at f115. Check the actual finite original basal cap
 # against both physical sleeve strips, both fans, on unchanged SAT.
 pred=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];ns=dict(np=np,math=math);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns);triangles=ns['triangles'];tri_contact=ns['tri_contact']
 grade=lambda X:max(z-s.root_grade.low(x,y)for x,y,z in X);limit=max(-.002,grade(I3));root_axis=unit(R3.mean(0)-I3.mean(0));rootpath=s.paths[5];u0=meta[1]['actual_first_living_station'];origin=np.asarray(rootpath.at(u0)[0]);M=unit(root_axis-N*(root_axis@N));available=float((R3.mean(0)-I3.mean(0))@M)
 captri={d:points[np.asarray(triangles(tuple(range(48)),d))]for d in(0,1)}
 def clears(S):
  P=np.concatenate((I3,S,R3));quads=[(a+j,a+(j+1)%16,b+(j+1)%16,b+j)for a,b in ((0,16),(16,32))for j in range(16)]
  for d in(0,1):
   c=captri[d];lo=c.min(1);hi=c.max(1)
   for q in quads:
    for tri in triangles(q,d):
     t=P[list(tri)];ids=np.flatnonzero(np.all(hi>=t.min(0)-1e-10,axis=1)&np.all(lo<=t.max(0)+1e-10,axis=1))
     if any(tri_contact(t,c[j])for j in ids):return False
  return True
 options=[];held=[]
 for f0 in np.linspace(.12,.88,20):
  # Actual rooted first-section vector, original curvature reflected by
  # current source path near first living ring. Section remains rigid.
  raw=I3+f0*(R3.mean(0)-I3.mean(0))
  g=grade(raw)
  if g<=limit+1e-12 and clears(raw):options.append((f0,raw,g,0.));break
  # Rigid tilt only if needed to meet real grade. No per-vertex distortion.
  protected=np.flatnonzero((I3-C)@N>=max((I3-C)@N)-.00005);anchor=raw[protected].mean(0);j=int(np.argmax([z-s.root_grade.low(x,y)for x,y,z in raw]));v=raw[j]-anchor;axis=unit(np.cross(v,np.array((0.,0.,-1.))));K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)))
  for k in range(1,31):
   theta=math.radians(k);Q=np.eye(3)+math.sin(theta)*K+(1-math.cos(theta))*(K@K);S=(raw-anchor)@Q.T+anchor;g=grade(S)
   if g<=limit+1e-12 and clears(S):options.append((f0,S,g,float(k)));break
  if options:break
  held.append((float(f0),float(g)))
 assert options,('actual finite basal cap root5 material sleeve unavailable',f,limit,available,held)
 f0,S,g,angle=options[0];length=float(np.linalg.norm(S.mean(0)-I3.mean(0)));assert np.max(abs(np.linalg.norm(S[:,None]-S[None,:],axis=2)-np.linalg.norm(I3[:,None]-I3[None,:],axis=2)))<1e-12
 out.extend(S);Z=np.asarray(out);assert len(Z)==len(V);changed=np.flatnonzero(np.any(Z[:B]!=W,axis=1));assert all(s.descriptors[j][0]in(5,6)for j in changed)
 return W,F,Z,H,dict(exact_original_qualified_face_hash=fhash(H),original_other_geometry_exact=True,actual_root_clocks=meta,material_meridian_sleeve_length_m=length,actual_rigid_sleeve_tilt_deg=angle,actual_sleeve_grade_max_m=g,actual_original_grade_limit_m=limit,actual_finite_cap_both_fans_pass=True,actual_current_sleeve_fraction=float(f0),actual_basal_plane_exact=True)
