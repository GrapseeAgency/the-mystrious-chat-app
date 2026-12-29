"""Actual Rhodo f115 original root5 living material opening. Prior compact
aperture and true-live-neck outside holds untouched. Reconstruct true
original missing parent bole material, derive actual physical ordered
footprint around real mapped root5 cross-section, and weld to that exact
current elliptical section. No arbitrary grade burial or radius shrink.
Root5/4/6 and all other source geometry exact. Local source only."""
import inspect,textwrap,math,hashlib
from copy import copy
import numpy as np
from plant_graph import graph,length_fraction,depth_fraction
from vascular_skin_final import Skin
import vascular_skin_final as vascular
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import ray_hits,unit
from floral_ap3_rhodo_constrained_material_annulus_dec29 import annulus

def positions_method():
 src=textwrap.dedent(inspect.getsource(Skin.positions));old="collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6)";new=old+" or (self.slug=='rhododendron-arboreum' and i==5 and k==0 and a.birth<=frame and front>1e-6 )";assert src.count(old)==1;ns=dict(vars(vascular));exec(compile(src.replace(old,new),__file__,'exec'),ns);return ns['positions']
class Root5Live(Skin):positions=positions_method()

def source(f=115):
 assert f==115;cfg,axes,sites=graph('rhododendron-arboreum');old=Skin(cfg,axes,'rhododendron-arboreum');W=np.asarray(old.positions(f));F=old.faces;s=copy(old);s.__class__=Root5Live;s.descriptors=list(old.descriptors);ids={d:j for j,d in enumerate(s.descriptors)};h=next(q for q in s.plans[0]['holes']if q['child']==5);n=s.plans[0]['n'];assert n==48 and h['r0']==1 and h['w']==2
 def vid(k,c):
  key=(0,k,c%n)
  if key not in ids:ids[key]=len(s.descriptors);s.descriptors.append(key)
  return ids[key]
 restore={}
 for k in range(h['r0'],h['r1']):
  for c in range(h['j0'],h['j0']+h['w']):restore[k,c%n]=(vid(k,c),vid(k,c+1),vid(k+1,c+1),vid(k+1,c))
 P=np.asarray(s.positions(f));R=[ids[5,0,c]for c in range(16)];ring=P[R];center=ring.mean(0);changed=np.flatnonzero(np.any(P[:len(W)]!=W,axis=1));assert set(changed)<=set(R),'only original root5 first living ring may change';root=axes[5];front=length_fraction(root,f);depth=depth_fraction(axes[0],f);frac=max(.15,min(1.,1.65*depth));ue=min(front,s.start[5])*frac+max(0,s.start[5]-front)*.000018;T=unit(s.paths[5].at(ue)[1]);X=unit(ring[0]-center-T*((ring[0]-center)@T));Y=unit(np.cross(T,X))
 # True source bole quads, including reconstructed exact old opening cells.
 # Other original root/branch holes remain untouched and unavailable.
 fb={tuple(face):j for j,face in enumerate(F)};quads={};us=s.plans[0]['us']
 for k in range(len(us)-1):
  for c in range(n):
   key=(k,c);vv=((0,k,c),(0,k,(c+1)%n),(0,k+1,(c+1)%n),(0,k+1,c))
   if key in restore:quads[key]=(-1,restore[key]);continue
   if not all(q in ids for q in vv):continue
   face=tuple(ids[q]for q in vv)
   if face in fb:quads[key]=(fb[face],face)
 # Actual root neck center traces backward along its real axis to the
 # current true trunk material plane. Fixed fan0 defines the actual
 # material chart and matching fan1 supports independent qualification.
 planes=[];exits=[]
 for d in(0,1):
  tri=[];keys=[]
  for key,(_,face)in quads.items():
   ts=((face[0],face[1],face[2]),(face[0],face[2],face[3]))if d==0 else((face[0],face[1],face[3]),(face[1],face[2],face[3]));tri.extend(ts);keys.extend([key,key])
  tv=P[tri];ix,t=ray_hits(center,-T,tv);assert len(ix),'live root center has no actual backward material exit';j=min(ix,key=lambda a:t[a]);exits.append((float(t[j]),keys[j]));planes.append((tv,keys))
 # Original root5 section is still buried in its own bole; a backward
 # ray selected the far inner cortex with reversed orientation. Locate
 # true forward material exit along actual living source root trajectory.
 forward=[]
 for tv,keys in planes:
  ix,t=ray_hits(center,T,tv);assert len(ix),'actual root5 no forward cortex exit';j=min(ix,key=lambda a:t[a]);forward.append((float(t[j]),keys[j]))
 dist,(k0,cbase)=forward[0];origin=center+dist*T
 # Advance full physical ring by measured forward cortex exit + actual
 # transverse radius support. Preserve exact ellipse and original current
 # source clock/front; the complete real remaining root arc stays.
 old_center=center.copy();old_ring=ring.copy();max_radius=float(max(np.linalg.norm(ring-center,axis=1)));path=s.paths[5];hi=front-1e-8;need=max(x[0]for x in forward)+max_radius*.5
 def shift(t):return np.asarray(path.at(t)[0])-np.asarray(path.at(ue)[0])
 assert shift(hi)@T>=need,('actual root5 active growth insufficient to exit cortex',need,shift(hi)@T)
 lo=ue
 for _ in range(60):
  u=(lo+hi)/2
  if shift(u)@T<need:lo=u
  else:hi=u
 movement=shift(hi);ring=ring+movement;P[R]=ring;center=ring.mean(0);assert np.max(np.abs((ring-center)-(old_ring-old_center)))<1e-12;old_ue=ue;ue=hi
 vertex=P[list(quads[k0,cbase][1])];coords=np.asarray(((0.,k0),(1.,k0),(1.,k0+1),(0.,k0+1)));sol=[]
 for ti in((0,1,2),(0,2,3)):
  A,B,C=vertex[list(ti)];M=np.column_stack((B-A,C-A));a,b=np.linalg.lstsq(M,origin-A,rcond=None)[0];err=float(np.linalg.norm(A+M@np.array((a,b))-origin));
  if min(a,b,1-a-b)>=-1e-8:sol.append((err,ti,a,b))
 err,ti,a,b=min(sol,key=lambda q:q[0]);assert err<1e-9;uc=coords[list(ti)];q0=uc[0]+a*(uc[1]-uc[0])+b*(uc[2]-uc[0]);J=np.column_stack((vertex[ti[1]]-vertex[ti[0]],vertex[ti[2]]-vertex[ti[0]]))@np.linalg.inv(np.column_stack((uc[1]-uc[0],uc[2]-uc[0])));U=np.stack((X@J,Y@J));assert np.linalg.det(U)>1e-15,'actual root material orientation reversed'
 def surface(q):
  x,y=q;c=math.floor(x);k=math.floor(y);a=x-c;b=y-k;key=(k,(cbase+c)%n)
  if key not in quads:return None,key
  v=P[list(quads[key][1])];return ((1-a)*v[0]+(a-b)*v[1]+b*v[2] if b<=a else (1-b)*v[0]+a*v[2]+(b-a)*v[3]),key
 def radius(v):
  p=v-origin;return float(np.linalg.norm(p-T*(p@T)))
 # Actual developmental material support may be smaller than the real
 # downstream elliptical root ring (original root5 sector8 held). Measure
 # same finite local chart on each true sector and preserve its monotonic
 # physical radius extent. Derive uniform ellipsoidal *material neck*
 # factor from the smallest measured real supported sector. The original
 # living root ring itself and all source radii remain unchanged.
 specs=[]
 for j,v in enumerate(ring):
  vv=v-center;xy=np.array((vv@X,vv@Y));r=float(np.linalg.norm(xy));direction=np.linalg.solve(U,xy/r);prev=0.;last_t=0.
  for i in range(1,33):
   t=r*i/16;p,key=surface(q0+direction*t)
   if p is None:break
   a0=radius(p)
   if a0<prev-1e-10:break
   prev=a0;last_t=t
  assert prev>0 and last_t>0;specs.append((j,r,direction,prev,last_t))
 # 20 micron physical material safety inset, not a looser contact test.
 # No original downstream section or cross-section scale is reduced.
 neck_factor=min(1.,min((cap-.00002)/r for j,r,direction,cap,last_t in specs));assert neck_factor>0
 I=[];rim=[];meta=[]
 for j,r,direction,capacity,end in specs:
  target=r*neck_factor;lo=0.;hi=end;assert radius(surface(q0+direction*hi)[0])>=target
  for _ in range(55):
   t=(lo+hi)/2;p,key=surface(q0+direction*t);assert p is not None
   if radius(p)>=target:hi=t
   else:lo=t
  q=q0+direction*hi;p,key=surface(q);assert p is not None and abs(radius(p)-target)<1e-10;I.append(q);rim.append(p);meta.append(dict(sector=j,current_original_root_radius_m=r,actual_material_radius_m=radius(p),actual_local_material_support_m=capacity,actual_chart=q.tolist(),material_key=key))
 I=np.asarray(I);k0=int(np.floor(I[:,1].min()));k1=int(np.floor(I[:,1].max()))+1;c0=int(np.floor(I[:,0].min()));c1=int(np.floor(I[:,0].max()))+1;keys=[(k,(cbase+c)%n)for k in range(k0,k1)for c in range(c0,c1)];assert all(x in quads for x in keys);outer=[ids[0,k0,(cbase+c)%n]for c in range(c0,c1+1)]+[ids[0,k,(cbase+c1)%n]for k in range(k0+1,k1+1)]+[ids[0,k1,(cbase+c)%n]for c in range(c1-1,c0-1,-1)]+[ids[0,k,(cbase+c0)%n]for k in range(k1-1,k0,-1)];chart={}
 for k in range(k0,k1):
  for c in range(c0,c1):
   face=quads[k,(cbase+c)%n][1];cs=((c,k),(c+1,k),(c+1,k+1),(c,k+1))
   for j,v in zip(face,cs):
    if j in chart:assert chart[j]==v
    chart[j]=v
 O=np.asarray([chart[j]for j in outer],float);base=len(P);inner=list(range(base,base+16));G,detail=annulus(O,I,outer,inner);assert all(r is not None for r in rim);Z=np.concatenate((P,np.asarray(rim)))
 for j in range(16):k=(j+1)%16;G.append((inner[j],inner[k],R[k],R[j]))
 # Remove original old root5 bridge, restore actual original material
 # outside the footprint, replace only selected original parent cells.
 oldbridge={j for j,f in enumerate(F)if {old.descriptors[v][0]for v in f}=={0,5}};assert len(oldbridge)==44;oldremoved=oldbridge|{quads[k][0]for k in keys if quads[k][0]>=0};restored=[v for k,v in restore.items()if k not in keys];H=[face for j,face in enumerate(F)if j not in oldremoved]+restored+G
 detail.update(actual_root_axis=5,original_root_clock=[root.birth,root.end],actual_root_front=front,actual_live_first_ring_effective_station=ue,old_root_ring_radii_m=np.linalg.norm(W[R]-W[R].mean(0),axis=1).tolist(),actual_live_root_ring_radii_m=np.linalg.norm(ring-center,axis=1).tolist(),actual_root_material_rays=exits,actual_root_material_keys=keys,actual_original_root_section_sector_witnesses=meta,actual_original_root_first_ring_ids=R,actual_old_bridge_faces=sorted(oldbridge),actual_removed_original_parent_faces=sorted(oldremoved-oldbridge),actual_restored_parent_faces=len(restored),actual_other_original_points_exact=True,actual_forward_cortex_exits=forward,actual_old_first_material_station=old_ue,actual_full_section_translation_m=movement.tolist(),actual_material_neck_factor=neck_factor,actual_current_root_section_unscaled=True)
 return W,F,Z,H,detail
