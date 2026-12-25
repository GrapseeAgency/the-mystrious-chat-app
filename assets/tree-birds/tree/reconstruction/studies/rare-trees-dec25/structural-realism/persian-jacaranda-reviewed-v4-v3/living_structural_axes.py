"""Living wood junction geometry derived from the existing native ring keys.
No bpy dependency; input/output are actual stored ring coordinates, same topology.
Species-specific curve, collar, cambial taper and existing root-toe integration.
"""
import math
import numpy as np
EPS=1.e-10
Z=np.array([0.,0.,1.])
def clamp(v,lo=0.,hi=1.):return float(max(lo,min(hi,v)))
def smooth(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def ramp(x,a,b):return smooth((np.asarray(x)-a)/max(EPS,b-a))
def window(x,a,b,c,d):return ramp(x,a,b)*(1-ramp(x,c,d))
def unit(v,fallback=Z):
 v=np.asarray(v,dtype='f8');n=np.linalg.norm(v)
 return v/n if n>EPS else np.asarray(fallback,dtype='f8')
def mix(a,b,t):return a*(1-t)+b*t
def centers(a):return a.mean(axis=1)
def radii(a):
 c=centers(a);return np.sqrt(np.mean(np.sum((a-c[:,None,:])**2,axis=2),axis=1))
def arc(c):
 dist=np.linalg.norm(np.diff(c,axis=0),axis=1);cum=np.r_[0.,np.cumsum(dist)];return cum,float(cum[-1])
def tangent(c,i):
 for d in range(1,len(c)):
  v=c[min(len(c)-1,i+d)]-c[max(0,i-d)]
  if np.linalg.norm(v)>EPS:return unit(v)
 return Z.copy()
def lerp_ring(v,t):
 u=clamp(t)*(len(v)-1);i=min(len(v)-2,int(u));return mix(v[i],v[i+1],u-i)
def sample(keys,f):
 frames,poses=keys;j=int(np.searchsorted(frames,f,side='right'))
 if j<=0:return poses[0].astype('f8')
 if j>=len(frames):return poses[-1].astype('f8')
 a,b=float(frames[j-1]),float(frames[j]);return mix(poses[j-1].astype('f8'),poses[j].astype('f8'),(f-a)/(b-a))
def seat(a,t):
 c=centers(a);r=radii(a);u=clamp(t)*(len(c)-1)
 return lerp_ring(c,t),float(lerp_ring(r,t)),tangent(c,min(len(c)-1,int(round(u))))
def rotated_offsets(v,a,b):
 # Minimal rigid transport of the existing cross-section angular ordering.
 a=unit(a);b=unit(b);cs=clamp(float(a@b),-1.,1.);w=np.cross(a,b);sn=np.linalg.norm(w)
 if sn<EPS:
  if cs>0:return v.copy()
  n=unit(np.cross(a,np.array([1.,0.,0.]) if abs(a[0])<.8 else np.array([0.,1.,0.])))
  return -v+2*np.outer(v@n,n)
 n=w/sn
 return cs*v+sn*np.cross(n,v)+(1-cs)*np.outer(v@n,n)
def ground_z(x,y):
 # Exact continuous generating law of the retained artist-authored radial bed.
 # Its triangulation means final native intersection is independently checked.
 r=math.hypot(float(x),float(y))
 return float((.009*math.sin(2.9*x)*math.cos(4*y)+.017*math.sin(.7*x+1.5*y))*ramp(r,.39,1.29)*(1-ramp(r,3.6,6.))-.012)
def corrected_ring_pose(old,frame,node,nodes,old_keys,new_keys,children,silk):
 c=centers(old);r=radii(old);cum,L=arc(c);u=cum/max(EPS,L)
 ident=node['id'];parent=node['parent'];root=node['root'];depth=node['depth']
 # The learned parent-to-child material station is not redistributed.
 # Descendants inherit the parent centreline motion even when not yet visible.
 out=c.copy();parent_R=None;parent_seat=None;target_dir=None;chord=unit(c[-1]-c[0])
 if parent is not None:
  po=sample(old_keys[parent],frame);pn=sample(new_keys[parent],frame)
  op,_,ot=seat(po,node['parent_station']);np0,parent_R,pt=seat(pn,node['parent_station'])
  parent_seat=np0;out+=np0-op
  initial=tangent(c,0);blend=(.32 if silk else .26) if depth==1 else (.23 if depth==2 else .13)
  target_dir=unit((1-blend)*initial+blend*pt,initial)
  # Seat inside the actual enclosing parent, not on an unattached exterior.
  bury=min(.34*parent_R,.13*L)
  if root:bury=min(.43*parent_R,.17*L)
  p0=np0-initial*bury
  if root:
   # Root toes join the buried collar of the same parent trunk, not an
   # aerial fork at the source station's small above-grade discretization.
   # Declared parent and station stay preserved as lineage metadata.
   foot,foot_r,_=seat(pn,0.)
   p0=foot-initial*min(.30*foot_r,.10*L)
   p0[2]=min(p0[2],ground_z(p0[0],p0[1])-min(.018,.18*foot_r))
  delta=p0-out[0]
  # Smooth Hermite correction from buried seat to original distal path.
  # C1 blend vanishes at the proximal end of the unmodified distal axis.
  span=.35 if depth<=2 else .42
  if root:span=.34
  if L>2.e-5:
   s=np.clip(u/span,0,1)
   h0=2*s**3-3*s*s+1;h1=s**3-2*s*s+s
   out+=h0[:,None]*delta + (h1*span*L)[:,None]*(target_dir-initial)
  else:out+=delta
 else:
  # Cambial trunk is not a ruler-straight pole. Small single-specimen S curve,
  # zero at foot and terminal so original camera/root contact still applies.
  amp=min(.19,.045*L);phase=.43 if silk else 1.17
  bow=(np.sin(np.pi*u)**2)[:,None]
  out+=bow*amp*np.column_stack((np.sin(phase+2*np.pi*u),.67*np.cos(phase+np.pi*u),np.zeros(len(c))))
  # Bury the original closed foot cap under actual soil instead of exposing
  # a flat cut disc. This relief grows gradually with native cambial radius.
  burial=min(.036,.003+.085*r[0])
  out[:,2]-=burial*np.exp(-(u/.085)**2)
 if parent is not None and not root and L>1.e-4:
  # Native Albizia axes flatten and droop toward a broad low umbrella; Jacaranda
  # is a more ascending, irregular dry-tropical crown. Preserve original distal end.
  side=unit(np.cross(Z,chord),np.array([1.,0.,0.]))
  phase=math.sin((ident+1)*1.61803398875)
  ease=np.sin(np.pi*u)**2
  side_amp=min(.09 if depth<=2 else .028,.027*L)*phase
  z_amp=(-.075 if depth==1 else -.025)*L if silk else ((.017+.013*phase)*L if depth<=2 else -.013*L)
  # Do not let a long branch correction exceed a bounded anatomical curve.
  z_amp=clamp(z_amp,-.24,.11)
  out+=ease[:,None]*(side*side_amp+Z*z_amp)
 if root and L>2.e-5:
  # Existing root toes keep their XY path and distal tip. Lift only the living
  # mid-root upper surface just above soil, then taper into the same planted bed.
  # Young roots with millimetre girth stay almost invisible below the loam.
  for i,t in enumerate(u):
   w=float(np.sin(np.pi*t)**2)*float(ramp(L,.025,.27))
   ground=ground_z(out[i,0],out[i,1])
   target=ground-r[i]*(.38+1.4*float(ramp(t,.55,1.)))
   out[i,2]=mix(out[i,2],target,w)
 # Preserve numerical latent ring connectivity and exact original indexing.
 # Ring offsets follow the new tangent rather than shearing as the axis bends.
 result=np.empty_like(old,dtype='f8')
 taper=np.minimum.accumulate(r)
 cscale=np.divide(.70*r+.30*taper,r,out=np.ones_like(r),where=r>EPS)
 # Bounded supported child base section, anatomical collar prominence
 # according to branch:parent diameter ratio (not false huge graft collars).
 support=1.;collar=0.
 if parent_R is not None and L>2.e-5:
  support=min(1.,.77*parent_R/max(EPS,r[0]))
  # Collar is more prominent on a small lateral, not a codominant stem.
  ratio=r[0]/max(EPS,parent_R)
  collar=(.23 if ratio<.54 else .10)*float(ramp(L,.012,.22))
  if root:collar=.29*float(ramp(L,.025,.25))
 # Read known child geometry once per actual stored pose, not once per ring.
 root_lobe_dirs=[];active_child_info=[]
 for child in children.get(ident,[]):
  nc=nodes[child]
  if nc['root']:
   if parent is None:
    cq=centers(sample(old_keys[child],frame));axis=cq[-1]-cq[0];axis[2]=0
    if np.linalg.norm(axis)>EPS:root_lobe_dirs.append(unit(axis))
   continue
  if frame<nc['born']:continue
  ch=sample(old_keys[child],frame);cc=centers(ch);cl=arc(cc)[1]
  if cl<.003:continue
  active_child_info.append((float(nc['parent_station']),unit(cc[min(2,len(cc)-1)]-cc[0]),float(radii(ch)[0]),float(ramp(cl,.015,.25))))
 for i,t in enumerate(u):
  offsets=rotated_offsets(old[i]-c[i],tangent(c,i),tangent(out,i))
  fac=float(cscale[i]);ring_scale=np.full(len(offsets),fac)
  if parent_R is not None:
   # proximal support/taper decays gently, retains true distal twigs
   ring_scale*=mix(support,1.,float(ramp(t,.18,.65)))
   # A native collar is a flared asymmetric root of branch, not a separate ring.
   radial=unit(np.cross(tangent(out,i),target_dir),unit(np.cross(tangent(out,i),Z),np.array([1.,0.,0.])))
   dirs=offsets/np.maximum(EPS,np.linalg.norm(offsets,axis=1))[:,None]
   ring_scale*=1+collar*math.exp(-(t/.18)**2)*(.70+.30*np.maximum(0.,dirs@radial))
  else:
   # Fluted lower bole/buttress responds to the actual six extant root directions.
   mat_age=float(ramp(r[0],.014,.18))
   dirs=offsets/np.maximum(EPS,np.linalg.norm(offsets,axis=1))[:,None]
   lobes=np.zeros(len(offsets))
   for axis in root_lobe_dirs:lobes=np.maximum(lobes,np.maximum(0.,dirs@axis)**5)
   # Flared only below native first branch, varied radial buttresses not a cylinder.
   ring_scale*=1+mat_age*math.exp(-(t/.14)**2)*(.32+.26*lobes)
  # Parent-side cambial shoulders facing active existing laterals, localized
  # longitudinally and directionally. No uniform gasket ring or added fork.
  if L>2.e-5:
   dirs=offsets/np.maximum(EPS,np.linalg.norm(offsets,axis=1))[:,None];bulge=np.zeros(len(offsets))
   for ct,d,cr,development in active_child_info:
    station=i/(len(c)-1)
    # Only the nearby native ring receives a bark ridge, proportional to actual child girth.
    w=math.exp(-((station-ct)/.075)**2)
    if w<.003:continue
    pr=max(EPS,r[i])
    bulge+=.18*w*min(1.,cr/pr)*np.maximum(0.,dirs@d)**3*development
   ring_scale*=1+np.minimum(.24,bulge)
  radial_offsets=offsets*ring_scale[:,None]
  # Preserve the designed centreline exactly even when fluting/bark ridge
  # multiplication is directional; no hidden attachment centroid drift.
  result[i]=out[i]+radial_offsets-radial_offsets.mean(axis=0)
 if parent is not None and not root:
  # Newly emerged laterals elongate and thicken continuously at their own
  # native material node, rather than revealing a pre-built full fork.
  first=node['born'];g=.00015+.99985*float(ramp(frame,first-3,first+34))
  if g<1.:
   anchor=result[0].mean(axis=0)
   result=anchor+(result-anchor)*g
 assert result.shape==old.shape and np.isfinite(result).all()
 return result.astype('f4')
def correct_tree(nodes,old_keys,silk):
 children={n:[] for n in nodes}
 for i,n in nodes.items():
  if n['parent']is not None:assert n['parent']<i;children[n['parent']].append(i)
 new={};count=0
 for i,n in sorted(nodes.items()):
  F,poses=old_keys[i];ys=[]
  for f,p in zip(F,poses):
   ys.append(corrected_ring_pose(p.astype('f8'),int(f),n,nodes,old_keys,new,children,silk));count+=1
  new[i]=(F.copy(),np.asarray(ys,dtype='f4'))
 return new,count
def actual_seat_curve(keys,station,frames):
 # This is exactly the linear material-station interpolant of the stored
 # absolute wood keys, so matching the common native key dates also matches
 # intermediate frames when all source F-curves remain linear.
 return np.asarray([seat(sample(keys,int(f)),station)[0]for f in frames],dtype='f8')
def organ_scales(kind,silk,frames,old,visible,first,ident):
 F=np.asarray(frames,dtype='f8');old=np.maximum(0.,np.asarray(old,dtype='f8'))
 peak=float(np.max(old));assert peak>0
 base_old=old[:,0];q=np.clip((base_old/peak-.009)/.991,0.,1.);q*=visible.astype('f8')
 phase=math.sin((ident+1)*1.61803398875)*9.
 if kind=='leaf':
  # Actual source-node birth retained; a slow staged petiole opening rather
  # than a newly visible full leaves card. A deterministic seasonal cohort
  # replaces the prior key-by-key random Bernoulli dry-season flicker.
  q*=ramp(F,first-1,first+24+abs(phase)*.6)
  adult_mask=(F>=585)&(F<=635)
  adult=float(np.max(q[adult_mask])) if adult_mask.any() else float(q[-1])
  if silk:
   adult=float(max(adult,np.max(q[(F>=486)&(F<=610)])))
   intended=adult*(1-window(F,638+phase,681+phase,754+phase*.45,795+phase*.45))
  else:
   retain=.09+.08*(.5+.5*math.sin(ident*.913)) if ident%7==0 else .015
   intended=adult*(retain+(1-retain)*ramp(F,548+phase,603+phase))*(1-window(F,725+phase,769+phase,812+phase*.4,839+phase*.4))
  # Smooth first mature seasonal handoff; no jump at the authored age boundary.
  blend=ramp(F,451,484);q=mix(q,intended,blend)
  q=np.where(q<.009,0.,q);ease=smooth(q)
  total=peak*q
  # Local petiole starts at anatomical node. Delicate fronds unfurl breadth more slowly than axial growth.
  return np.column_stack((total*(.36+.64*ease),total,total*(.64+.36*ease)))
 if kind=='flower':
  # Original authored anthesis cohorts and dry/summer seasons preserved.
  # Small bud-like narrow heads/panicles open radially; no shared pop of all mature flowers.
  q=np.where(q<.010,0.,q);e=smooth(q);total=peak*q
  radial=(.28+.72*e) if silk else (.43+.57*e)
  axial=.58+.42*e
  return np.column_stack((total*radial,total*radial,total*axial))
 assert kind=='fruit'
 q=np.where(q<.009,0.,q);e=smooth(q);total=peak*q
 return np.column_stack((total*(.63+.37*e),total,total*(.58+.42*e)))
