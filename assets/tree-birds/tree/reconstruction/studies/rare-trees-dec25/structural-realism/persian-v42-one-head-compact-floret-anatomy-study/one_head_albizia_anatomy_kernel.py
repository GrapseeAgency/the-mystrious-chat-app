"""One existing Albizia head anatomy study. Pure native-mesh input, metres.
The rooted donor peduncle remains byte-exact. The fifteen actual floret
identities and original filament curve sources remain represented explicitly.
Only one head is proposed for a macro A/B: no whole-canopy change, no
developmental, pollination, collision-free or specimen-scan claim.

Botanical constraints: NYBG Barneby/Grimes Albizia julibrissin species
treatment (receptacle 1.5–2.5mm, florets 12–20, peripheral near-sessile,
peripheral calyx 2.2–4.2 x 1.1–1.7mm, corolla 7–11mm, stamens 24–34,
assembly 24–38mm, basal staminal tube 6.5–13mm and separation diameter
<=1mm; terminal floret sessile, calyx 3.5–4.5 x 2.2–2.8mm, corolla
9–11mm, fused tube 11–16.5mm and separation diameter around 2mm).
Flora Reipublicae Popularis Sinicae (ca.3mm calyx, 8mm corolla, five lobes). These dimensions inform an artist's
model, not accession-specific measurements. Tiny anthers/pollen not modeled.
"""
import hashlib,json,math,collections
import numpy as np
MM=.001
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def norm(x):
 a=np.asarray(x,dtype='f8');n=np.linalg.norm(a);assert n>1.e-12
 return a/n
def xyzframe(axis,ref=(1.,0.,0.)):
 w=norm(axis);a=np.asarray(ref,dtype='f8');a-=w*(a@w)
 if np.linalg.norm(a)<.01:
  a=np.array([0.,1.,0.]);a-=w*(a@w)
 u=norm(a);return u,norm(np.cross(w,u)),w
def lerp_path(c,t):
 d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
 return np.column_stack([np.interp(t,d/d[-1],c[:,i]) for i in range(3)])
def angle01(x,y):return float(math.atan2(y,x)%(2*math.pi))
def tube_source(v,mat,loops,po):
 i=j=0
 def pull(n,s,materials):
  nonlocal i,j
  m=(n-1)*s+2
  idx=i;co=v[i:i+n*s].reshape(n,s,3).astype('f8')
  expected=[]
  for t in range(n-1):
   for a in range(s):
    b=(a+1)%s;expected.append((i+t*s+a,i+t*s+b,i+(t+1)*s+b,i+(t+1)*s+a))
  expected.extend([tuple(i+a for a in reversed(range(s))),tuple(i+(n-1)*s+a for a in range(s))])
  assert [tuple(loops[po[k]:po[k+1]])for k in range(j,j+m)]==expected
  assert list(mat[j:j+m])==[x for x in materials for _ in range(s)]+[materials[0],materials[-1]]
  i+=n*s;j+=m
  center=co.mean(axis=1);r=np.linalg.norm(co-center[:,None,:],axis=2).mean(axis=1)
  return idx,co,center,r,expected
 ped=pull(3,6,[4,4]);assert i==18 and j==14
 q=ped[2][-1];rows=[]
 for f in range(15):
  sp=pull(4,7,[4,4,4]);ca=pull(3,6,[4,4]);root=ca[2][0];w=norm(ca[2][-1]-root)
  radial=sp[2][-1]-q
  ref=radial.copy();ref[2]=0.
  if np.linalg.norm(ref)<1.e-6:ref=np.array([1.,0.,0.])
  u,b,w=xyzframe(w,ref);strands=[]
  for k in range(17+(f+2)%9):
   s=pull(5,4,[0,0,1,2 if(f+k)%8 else 3]);c=s[2];d=c[-1]-c[0]
   ph=angle01(d@u,d@b);r=math.cos(ph)*u+math.sin(ph)*b;t=np.cross(w,r)
   local=(c-c[0])@np.array([r,t,w]).T
   l=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum())
   assert abs(float(local[-1,1]))<1.e-9 and local[-1,0]>0.
   strands.append(dict(original_filament_index=k,source_vertex_start=s[0],azimuth=ph,local=local,r=s[3],length=l,source_tip_material=2 if(f+k)%8 else 3))
  rows.append(dict(index=f,original_spoke_azimuth=angle01(ref[0],ref[1]),old_base=root,actual_original_strands=strands))
 assert i==len(v) and j==len(mat)
 return ped,rows
class Mesh:
 def __init__(self):
  self.v=[];self.f=[];self.m=[];self.s=[];self.groups={}
 def add(self,xyz):
  a=len(self.v);self.v.extend([list(p)for p in xyz]);return list(range(a,len(self.v)))
 def face(self,f,m,s=True):
  assert len(f)>=3 and len(set(f))==len(f)
  self.f.append(tuple(f));self.m.append(m);self.s.append(s)
 def bridge(self,a,b,m,reverse=False):
  assert len(a)==len(b)
  for j in range(len(a)):
   k=(j+1)%len(a);q=(a[j],a[k],b[k],b[j])
   self.face(tuple(reversed(q))if reverse else q,m)
 def cap(self,a,m,reverse=False):
  self.face(tuple(reversed(a))if reverse else a,m)
 def region(self,name,start):
  assert name not in self.groups
  self.groups[name]=(start[0],len(self.v),start[1],len(self.f))
 def start(self):return len(self.v),len(self.f)
def circ(c,u,v,r,n,phase=0.,h=None,w=None):
 a=phase+2*math.pi*np.arange(n)/n
 rr=np.broadcast_to(r,(n,));p=c+rr[:,None]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)
 if h is not None:p=p+np.asarray(h)[:,None]*w
 return p
def solid(mesh,o,u,v,w,z,r,n,mat,phase=0.):
 rings=[]
 for zi,ri in zip(z,r):
  rings.append(mesh.add(circ(o+zi*w,u,v,ri,n,phase)))
 for a,b in zip(rings[:-1],rings[1:]):mesh.bridge(a,b,mat)
 mesh.cap(rings[0],mat,True);mesh.cap(rings[-1],mat)
 return rings
def hollow(mesh,o,u,v,w,levels,radii,thickness,n,mats,phase=0.,rim_lobe=None):
 """Closed tissue wall with an open lumen. Outer and inner wall topologies
 are connected by narrow bottom and top annuli; five rim lobes optional."""
 outer=[];inner=[]
 for k,(z,r,th) in enumerate(zip(levels,radii,thickness)):
  h0=None
  if k==len(levels)-1 and rim_lobe is not None:
   depth,flare=rim_lobe
   a=2*math.pi*np.arange(n)/n
   petal=(1.+np.cos(a*5.))/2.
   h0=-depth*(1.-petal);r=r+flare*petal
  assert np.min(np.asarray(r)-th)>0.
  co=o+z*w
  outer.append(mesh.add(circ(co,u,v,r,n,phase,h0,w)))
  inner.append(mesh.add(circ(co,u,v,r-th,n,phase,h0,w)))
 for j in range(len(outer)-1):
  mesh.bridge(outer[j],outer[j+1],mats[j])
  mesh.bridge(inner[j],inner[j+1],mats[j],True)
 # annular end wall outward normals: bottom -axis, top +axis.
 mesh.bridge(inner[0],outer[0],mats[0])
 mesh.bridge(inner[-1],outer[-1],mats[-1],True)
 return outer,inner
def ring_wall_base(mesh,o,u,v,w,fused,n,central,phase):
 """One genuine annular staminal wall, junction rim intentionally open.
 Every top sector becomes the root ring of a filament. Inner and outer
 top vertices are shared by adjacent sectors, not intersected cylinders."""
 outer=[];inner=[]
 z=np.array([.16,.60,2.5,5.4,fused/MM-.85,fused/MM])*MM
 assert np.all(np.diff(z)>0)
 # Rim radius and tissue thickness permit 24–31 thin branches.
 rim=(.96 if central else .48)*MM
 r=np.array([.18,.23,.31,.43 if central else .37,rim/MM-.055,rim/MM])*MM
 th=np.array([.075,.085,.105,.135 if central else .105,.16 if central else .115,.175 if central else .12])*MM
 for zi,ri,ti in zip(z,r,th):
  c=o+w*zi
  outer.append(mesh.add(circ(c,u,v,ri,n,phase)))
  inner.append(mesh.add(circ(c,u,v,ri-ti,n,phase)))
 for a,b,c,d in zip(outer[:-1],outer[1:],inner[:-1],inner[1:]):
  mesh.bridge(a,b,0);mesh.bridge(c,d,0,True)
 mesh.bridge(inner[0],outer[0],0)
 return outer[-1],inner[-1]
def choose_strands(old,count):
 """Use all actual old native curves once. New curves interpolate angular
 neighbours in the original donor distribution, not merely duplicate strands."""
 old=sorted(old,key=lambda a:a['azimuth']);assert len(old)<=count
 n=len(old);angles=np.asarray([a['azimuth']for a in old])
 # Preserve original cyclic order. Fill largest unfilled angular intervals.
 gaps=[float((angles[(i+1)%n]-angles[i])%(2*math.pi))for i in range(n)]
 extra=np.zeros(n,dtype='i4')
 for _ in range(count-n):
  k=max(range(n),key=lambda i:(gaps[i]/(extra[i]+1),-i));extra[k]+=1
 rows=[]
 for j,x in enumerate(old):
  y=old[(j+1)%n]
  rows.append(dict(source=[x['original_filament_index']],path=x['local'],r=x['r'],length=x['length'],material=x['source_tip_material']))
  for k in range(int(extra[j])):
   t=(k+1)/(extra[j]+1)
   # Interpolate same source arc fractions, keeping all original identities.
   q=np.linspace(0.,1.,5);p=lerp_path(x['local'],q)*(1.-t)+lerp_path(y['local'],q)*t
   rows.append(dict(source=[x['original_filament_index'],y['original_filament_index']],path=p,r=x['r']*(1.-t)+y['r']*t,length=x['length']*(1.-t)+y['length']*t,material=x['source_tip_material']if t<.5 else y['source_tip_material']))
 assert len(rows)==count and sorted(r['source'][0]for r in rows if len(r['source'])==1)==sorted(x['original_filament_index']for x in old)
 return rows,float(angles[0])
def free_filament(mesh,root,c0,axis,radial,source,target_free,slot_width):
 """Existing native curve translated to the true shared tube mouth.
 Individual path/diameter variation retained; no basal gap. First new
 ring aligns from the true 4-vertex sector to the slender free filament."""
 w=axis;u=radial;v=np.cross(w,u)
 # Resample actual source native centerline. Positively directed mouth
 # departure prevents retrograde filament geometry. No collision claim.
 t=np.asarray([0.,.065,.16,.34,.56,.78,1.])
 s=lerp_path(source['path'],t);s=s-s[0]
 sr=np.maximum.accumulate(np.maximum(0.,s[:,0]))
 sz=np.maximum.accumulate(np.maximum(t*.0022,s[:,2]))
 side=s[:,1]*.58
 d=np.column_stack([sr,side,sz]);d[0]=0.
 d*=target_free/np.linalg.norm(np.diff(d,axis=0),axis=1).sum()
 center=c0+d@np.array([u,v,w]);assert np.min(np.diff(center@w))>=-1.e-10
 rootxyz=np.asarray([mesh.v[k]for k in root],dtype='f8')
 # Winding and angular phase copied from actual mouth vertices projected
 # onto the new ring planes; parallel transport avoids twisting the ribbon.
 initial=norm(np.diff(center,axis=0)[0])
 basis=rootxyz-c0;assert np.linalg.norm(basis[0])>0.
 rbase=norm(basis[0]-initial*(basis[0]@initial))
 # The mouth corners are in angular order; use their projected order.
 # If the first plane faces tangent, choose a stable positive orientation.
 # Match the shared quad ordering by positive orientation, not arbitrary twist.
 assert np.dot(np.cross(rootxyz[1]-rootxyz[0],rootxyz[2]-rootxyz[1]),w)>0.
 old=root
 for k in range(1,len(center)):
  direction=norm(center[k]-center[k-1] if k==len(center)-1 else center[k+1]-center[k-1])
  rbase=rbase-direction*(rbase@direction)
  if np.linalg.norm(rbase)<.01:rbase=u-direction*(u@direction)
  rbase=norm(rbase);rb=norm(np.cross(direction,rbase))
  r=float(np.interp(t[k],np.linspace(0.,1.,len(source['r'])),source['r']))
  # A narrow actual strand must not flare into its neighbours at the
  # true fusion mouth; below is a manufacturing/geometric seat constraint.
  if k==1:r=min(r,.51*slot_width,.15*MM)
  ring=mesh.add(circ(center[k],rbase,rb,r,4,0.))
  # Match orientation continuously to prior four corners. Cyclically shift
  # the new vertex indexing only; preserve physical cross sections.
  oldv=np.asarray([mesh.v[q]for q in old])-np.asarray([mesh.v[q]for q in old]).mean(axis=0)
  newv=np.asarray([mesh.v[q]for q in ring])-center[k]
  shift=int(np.argmin([np.linalg.norm(oldv-np.roll(newv,-j,axis=0))for j in range(4)]))
  ring=ring[shift:]+ring[:shift]
  material=0 if t[k]<.38 else (1 if t[k]<.77 else source['material'])
  mesh.bridge(old,ring,material);old=ring
 mesh.cap(old,source['material'])
 length=float(np.linalg.norm(np.diff(center,axis=0),axis=1).sum())
 assert abs(length-target_free)<1.e-9
 return length,float(np.min(np.linalg.norm(np.diff(center,axis=0),axis=1))),center
def verify_surface(v,fs,regions):
 """Exact f32 spatial and edge proof: closed oriented components, vertex
 links single cycle, positive area, positive volume. Not intersection test."""
 v=np.asarray(v,dtype='<f4');assert np.isfinite(v).all()
 result={};small=float('inf')
 for name,(a,b,c,d) in regions.items():
  edge=collections.defaultdict(list);links=collections.defaultdict(list);areas=[];vol=0.
  for j in range(c,d):
   p=fs[j];assert all(a<=k<b for k in p)
   for k in range(len(p)):
    x,y,z=p[k-1],p[k],p[(k+1)%len(p)]
    edge[tuple(sorted((y,z)))].append((y,z));links[y].append((x,z))
   q=v[list(p)].astype('f8');p0=q[0]
   for z in range(1,len(q)-1):
    normal=np.cross(q[z]-p0,q[z+1]-p0);area=float(np.linalg.norm(normal)*.5)
    assert area>1.e-13,(name,j,area)
    areas.append(area);vol+=float(p0@np.cross(q[z],q[z+1]))/6.
  assert len(links)==b-a and vol>1.e-16,(name,vol)
  assert all(len(q)==2 and q[0]==q[1][::-1]for q in edge.values()),name
  adj=collections.defaultdict(set)
  for x,y in edge:adj[x].add(y);adj[y].add(x)
  seen={a};queue=[a]
  while queue:
   q=queue.pop()
   for z in adj[q]-seen:seen.add(z);queue.append(z)
  assert len(seen)==b-a,name
  # Every vertex link is exactly one cycle, not a nonmanifold bow tie.
  for x,edges in links.items():
   la=collections.defaultdict(list)
   for y,z in edges:la[y].append(z);la[z].append(y)
   assert len(la)>=3 and all(len(q)==2 for q in la.values()),(name,x)
   z0=next(iter(la));q=[z0];ss={z0}
   while q:
    y=q.pop()
    for z in la[y]:
     if z not in ss:q.append(z);ss.add(z)
   assert len(ss)==len(la),(name,x)
  m=min(areas);small=min(m,small)
  result[name]=dict(vertices=b-a,faces=d-c,edges=len(edge),oriented_closed_connected_vertex_links=True,minimum_triangle_area_m2=m,positive_volume_m3=vol)
 return result,small

def positive_halfspace_distance(mesh,region,points):
 """Signed maximum outward normal distance for the convex receptacle or
 actual distal stalk segment. Negative = tissue seat within all faces."""
 a,b,c,d=mesh.groups[region];points=np.asarray(points,dtype='f8')
 distances=[]
 for f in mesh.f[c:d]:
  q=np.asarray([mesh.v[j]for j in f],dtype='f8')
  n=norm(np.cross(q[1]-q[0],q[2]-q[0]))
  distances.append((points-q[0])@n)
 return np.max(np.stack(distances),axis=0)
def segment_distance(a,b,c,d):
 # Distance between two finite axis segments, including clamped ends.
 u=b-a;v=d-c;w=a-c
 A=float(u@u);B=float(u@v);C=float(v@v);D=float(u@w);E=float(v@w)
 out=[];den=A*C-B*B
 if den>1.e-16:
  x=(B*E-C*D)/den;y=(A*E-B*D)/den
  if 0<=x<=1 and 0<=y<=1:out.append(float(np.linalg.norm(w+x*u-y*v)))
 for x in (0.,1.):
  y=float(np.clip((E+B*x)/C,0.,1.));out.append(float(np.linalg.norm(w+x*u-y*v)))
 for y in (0.,1.):
  x=float(np.clip((B*y-D)/A,0.,1.));out.append(float(np.linalg.norm(w+x*u-y*v)))
 return min(out)


def triangles(v,faces):
 out=[]
 for f in faces:
  for i in range(1,len(f)-1):out.append((f[0],f[i],f[i+1]))
 return v[np.asarray(out,dtype='i4')].astype('f8')
def intersecting_triangles(A,B):
 # Convex triangle-pair SAT, including coplanar separating directions.
 # AABB rejection uses exact f32 positions converted to f64. Numerical
 # contact tolerance 0.02 micrometres; no all-scene collision claim.
 eps=2.e-8
 al=A.min(axis=1);ah=A.max(axis=1);bl=B.min(axis=1);bh=B.max(axis=1)
 pairs=[]
 for i,a in enumerate(al):
  jj=np.flatnonzero(np.all((a<=bh+eps)&(ah[i]>=bl-eps),axis=1))
  pairs.extend((i,int(j))for j in jj)
 hit=[]
 for k in range(0,len(pairs),4096):
  ix=np.asarray(pairs[k:k+4096],dtype='i4')
  P=A[ix[:,0]];Q=B[ix[:,1]]
  # translate to avoid substantial absolute-coordinate cancellation.
  org=P[:,0:1];P=P-org;Q=Q-org
  ep=np.roll(P,-1,axis=1)-P;eq=np.roll(Q,-1,axis=1)-Q
  n=np.cross(ep[:,0],ep[:,1]);m=np.cross(eq[:,0],eq[:,1])
  axes=[n,m]
  axes.extend(np.cross(ep[:,i],eq[:,j])for i in range(3)for j in range(3))
  axes.extend(np.cross(n,ep[:,i])for i in range(3))
  axes.extend(np.cross(m,eq[:,i])for i in range(3))
  axes=np.stack(axes,axis=1);l=np.linalg.norm(axes,axis=-1)
  unit=np.divide(axes,l[:,:,None],out=np.zeros_like(axes),where=l[:,:,None]>1.e-20)
  p=np.einsum('npi,nqi->npq',P,unit);q=np.einsum('npi,nqi->npq',Q,unit)
  sep=(p.max(axis=1)<q.min(axis=1)-eps)|(q.max(axis=1)<p.min(axis=1)-eps)
  keep=~np.any(sep,axis=1)
  hit.extend(ix[keep].tolist())
 return len(pairs),np.asarray(hit,dtype='i4').reshape(-1,2)
def calyx_surface_contact(v,fs,groups,fl):
 rows=[];tests=0;possible=0
 names=['Floret %02d green calyx'%q['index']for q in fl]
 ts=[triangles(v,fs[groups[n][2]:groups[n][3]])for n in names]
 for i,a in enumerate(fl):
  A=ts[i]
  for j,b in enumerate(fl[i+1:],start=i+1):
   B=ts[j]
   if np.any(A.max(axis=(0,1))<B.min(axis=(0,1))-2.e-8)or np.any(B.max(axis=(0,1))<A.min(axis=(0,1))-2.e-8):continue
   count,hit=intersecting_triangles(A,B);possible+=count;tests+=1
   if len(hit):
    za=(A[hit[:,0]]-a['actual_candidate_calyx_base_m'])@a['actual_candidate_axis']
    zb=(B[hit[:,1]]-b['actual_candidate_calyx_base_m'])@b['actual_candidate_axis']
    rows.append(dict(pair=[i,j],touching_triangle_pairs=len(hit),conservative_axial_extent_a_m=[float(za.min()),float(za.max())],conservative_axial_extent_b_m=[float(zb.min()),float(zb.max())]))
 return dict(scope='Native candidate local inter-floret calyx triangles only; 2e-8m tolerance. Extents bound participating triangles, not exact intersection points. No whole-floret or crown contact claim.',aabb_overlapping_calyx_pairs=tests,aabb_overlapping_triangle_pairs=possible,actual_candidate_calyx_surface_contact_pairs=rows)

def plan(v,mat,loops,po,smooth=None):
 v=np.asarray(v,dtype='<f4');mat=np.asarray(mat,dtype='<i4');loops=np.asarray(loops,dtype='<i4');po=np.asarray(po,dtype='<i4')
 assert v.shape==(7068,3)and len(mat)==6293
 ped,rows=tube_source(v,mat,loops,po)
 q=ped[2][-1];B=Mesh()
 st=B.start();B.add(v[:18])
 for j in range(14):B.face(tuple(loops[po[j]:po[j+1]]),int(mat[j]),True if smooth is None else bool(smooth[j]))
 B.region('Original exact peduncle',st)
 # Small domed receptive head at the existing native peduncle endpoint.
 # Its lower .28mm occupies stalk-tip tissue; no long invented spokes.
 U,V,W=np.eye(3)
 st=B.start()
 rz=np.array([-.28,-.10,.15,.41,.64,.83,.98])*MM
 rr=np.array([.66,1.03,1.17,1.13,.94,.65,.28])*MM
 solid(B,q,U,V,W,rz,rr,40,4,.02);B.region('Compact receptacle',st)
 receptor_end=len(B.v);fl=[]
 # Receptacle must actually emerge from the exact terminal peduncle skin.
 # The original last two rings and side faces define a closed terminal
 # segment; check the real convex-hull oriented faces against all lower
 # receptacle vertices. The original peduncle remains unmodified.
 stalk=Mesh();st0=stalk.start();stalk.add(v[6:18])
 for j in range(6):
  k=(j+1)%6;stalk.face((j,k,6+k,6+j),4)
 stalk.cap(list(range(6)),4,True);stalk.cap(list(range(6,12)),4)
 stalk.region('Exact terminal stalk segment',st0)
 base_gap=positive_halfspace_distance(stalk,'Exact terminal stalk segment',B.v[18:58])
 assert float(np.max(base_gap))<=-.010*MM

 # Retain original cyclic azimuth ordering but ease the compressed radial
 # spacing into an irregular compact cup. In the old outer ring one pair
 # was only 20deg apart because the long source spokes spaced their bases.
 # The new short receptive attachment cannot support that same packing.
 phas={}
 for group in (rows[1:6],rows[6:]):
  order=sorted(group,key=lambda x:x['original_spoke_azimuth']);n=len(order)
  old=np.array([x['original_spoke_azimuth']for x in order])
  equ=np.arange(n)*2.*math.pi/n;equ+=float(np.mean(old-equ))
  relaxed=.26*old+.74*equ
  for row0,v0,old0 in zip(order,relaxed,old):
   assert abs(float(v0-old0))<math.radians(23.)
   phas[row0['index']]=float(v0)
 # One differentiated sessile central flower + fourteen peripheral florets.
 for row in rows:
  i=row['index'];central=i==0
  ph=phas.get(i,row['original_spoke_azimuth'])
  if central:
   radial=np.array([1.,0.,0.]);o=q+np.array([0.,0.,.83])*MM
   tilt=.075;phi=.48;axis=norm(np.array([math.sin(tilt)*math.cos(phi),math.sin(tilt)*math.sin(phi),math.cos(tilt)]))
  else:
   radial=np.array([math.cos(ph),math.sin(ph),0.])
   # Near-sessile packed bases at actual dome stations. Earlier sourced
   # radial azimuth retained; outer florets fan more strongly from it.
   inner=i<=5
   rho=(.55+.075*math.sin(i*1.91))if inner else (.955+.075*math.sin(i*1.37))
   z=(.735+.045*math.cos(i*1.73))if inner else (.345+.075*math.cos(i*1.47))
   o=q+rho*MM*radial+z*MM*W
   tilt=math.radians((43.0+3.5*math.sin(i*.73))if inner else(76.0+3.0*math.sin(i*.59)))
   axis=norm(radial*math.sin(tilt)+W*math.cos(tilt))
  u,b,w=xyzframe(axis,radial)
  # Actual stem seat inside receptive dome, almost sessile peripheral.
  # Central has .22mm stalk and enlarged fused tube.
  pedicel=(0. if central else .44+.13*math.sin(i*1.47))*MM
  calyx=(4.05 if central else 3.0+.16*math.sin(i*1.13))*MM
  corolla=(9.65 if central else 8.10+.32*math.sin(i*.91))*MM
  fused=13.35*MM if central else min(9.35+.85*math.sin(i*1.11),corolla/MM+1.85)*MM
  assert (pedicel==0. and .0035<=calyx<=.0045 and .009<=corolla<=.011)if central else(0<pedicel<=.8*MM and 2.2*MM<=calyx<=4.2*MM and 7*MM<=corolla<=11*MM)
  assert (11*MM<=fused<=16.5*MM)if central else(6.5*MM<=fused<=13*MM)
  # Entire basal ring of each near-sessile peripheral pedicel (or central
  # calyx itself) must penetrate the actual convex receptor shell.
  original_station=o.copy()
  for seat_attempt in range(13):
   basal=circ(o+(-.03 if central else -.10)*MM*w,u,b,(.30 if central else .205)*MM,40 if central else 8,.06*i)
   dg=positive_halfspace_distance(B,'Compact receptacle',basal)
   if float(np.max(dg))<=-.018*MM:break
   o=o-.02*MM*w
  else:raise AssertionError(('No actual basal ring seat',i,dg.tolist()))
  assert np.linalg.norm(o-original_station)<=.25*MM
  base=o+w*pedicel
  if not central:
   start=B.start()
   solid(B,o,u,b,w,[-.10*MM,pedicel+.16*MM],[.205*MM,.267*MM],8,4,.06*i)
   B.region('Floret %02d attached pedicel'%i,start)
  # Distinct green calyx, five toothed lobes, compact tube seated at base.
  phase=.11*i
  start=B.start()
  cz=np.array([-.03,.27,1.10,1.94,calyx/MM-.70,calyx/MM])*MM
  rr=np.array([.30,.43,.70,.99,1.16,1.19]if central else [.30,.38,.48,.60,.67,.67])*MM
  ct=np.array([.12,.13,.15,.16,.135,.115])*MM
  hollow(B,base,u,b,w,cz,rr,ct,40 if central else 30,[4]*5,phase,(.45*MM,(.075 if central else .04)*MM))
  B.region('Floret %02d green calyx'%i,start)
  # Real lobed corolla separately modeled, five 1.45mm lobes emerging above
  # the calyx. Narrow basal tube inside calyx; terminal cream rather than
  # a second thick green 12mm spike.
  start=B.start()
  co=np.array([.035,.32,1.05,2.30,3.2,corolla/MM-1.75,corolla/MM-1.42,corolla/MM])*MM
  cr=np.array([.16,.22,.33,.43,.49,.86,.90,1.00])*MM
  ct=np.array([.07,.085,.10,.12,.12,.13,.13,.12])*MM
  hollow(B,base,u,b,w,co,cr,ct,40,[4,4,4,4,0,0,0],phase+.16,(1.42*MM,.16*MM))
  B.region('Floret %02d five-lobed corolla'%i,start)
  # All source filaments represented; add only necessary real branch exits.
  n0=len(row['actual_original_strands'])
  n=(31 if central else 26+(i*7)%5)
  assert 24<=n<=34 and n>=n0
  sr,p0=choose_strands(row['actual_original_strands'],n)
  start=B.start()
  top0,top1=ring_wall_base(B,base,u,b,w,fused,n,central,p0)
  widths=[];branch_rows=[]
  for j,source in enumerate(sr):
   k=(j+1)%n;root=[top0[j],top0[k],top1[k],top1[j]]
   rco=np.asarray([B.v[k]for k in root],dtype='f8');c0=rco.mean(axis=0)
   ph0=p0+(j+.5)*2*math.pi/n;rad=math.cos(ph0)*u+math.sin(ph0)*b
   width=float(np.linalg.norm(rco[1]-rco[0]));widths.append(width)
   target_total=float(np.clip(source['length']+.0068,.0270,.0365))
   target_free=target_total-fused
   L,m,cc=free_filament(B,root,c0,w,rad,source,target_free,width)
   assert .024<=fused+L<=.038 and m>.0003
   branch_rows.append(dict(original_curve_indices=source['source'],original_curve_length_m=float(source['length']),native_candidate_free_length_m=L,native_candidate_total_length_m=fused+L,actual_shared_root_vertex_ids=root,actual_free_tip_xyz_m=cc[-1].tolist()))
  B.region('Floret %02d continuous fused stamen organ'%i,start)
  fl.append(dict(index=i,central=central,original_source_strands=n0,new_candidate_stamens=n,original_green_proxy_base_m=row['old_base'].tolist(),actual_candidate_receptacle_seat_m=o.tolist(),actual_candidate_calyx_base_m=base.tolist(),actual_candidate_axis=w.tolist(),source_spoke_azimuth_rad=row['original_spoke_azimuth'],candidate_floret_azimuth_rad=ph,actual_basal_ring_maximum_outward_receptacle_face_distance_m=float(np.max(dg)),actual_basal_seat_retraction_m=float(np.linalg.norm(o-original_station)),pedicel_length_m=pedicel,calyx_length_m=calyx,corolla_length_m=corolla,fused_tube_length_m=fused,actual_staminal_tube_mouth_diameter_m=.00192 if central else .00096,actual_maximum_calyx_diameter_m=.00253 if central else .00142,source_filament_indices_each_preserved_once=True,shared_sector_root_ring_topology=True,minimum_outer_sector_width_m=min(widths),stamens=branch_rows))
 V=np.asarray(B.v,dtype='<f4');F=B.f;MAT=np.asarray(B.m,dtype='<i4')
 off=np.r_[0,np.cumsum([len(f)for f in F])].astype('<i4');lp=np.asarray([k for f in F for k in f],dtype='<i4')
 assert np.array_equal(V[:18],v[:18])and np.array_equal(MAT[:14],mat[:14])and np.array_equal(lp[:po[14]],loops[:po[14]])and np.array_equal(off[:15],po[:15])
 proof,area=verify_surface(V,F,B.groups)
 cp=V[18:receptor_end].astype('f8');diam=float(np.max(np.linalg.norm((cp[:,None,:]-cp[None,:,:])[:,:,:2],axis=-1)))
 p=np.asarray([f['actual_candidate_receptacle_seat_m']for f in fl]);span=float(np.max(np.linalg.norm(p[:,None,:]-p[None,:,:],axis=-1)))
 oldp=np.asarray([r['old_base']for r in rows]);oldspan=float(np.max(np.linalg.norm(oldp[:,None,:]-oldp[None,:,:],axis=-1)))
 assert .0015<=diam<=.0025 and span<=.0025 and .034<=oldspan<=.036
 
 # At the crown of the calyx, corolla tube and free-filament takeoff,
 # measure actual axis clearance among flowers to expose overpacked cups.
 # This is a conservative envelope test only, not a triangle collision pass.
 envelopes=[]
 for low,high,radius,label in [(1.1,3.0,.71,'calyx'),(3.3,6.3,.91,'corolla-shaft'),(6.5,7.8,1.16,'corolla-lips')]:
  pair=[]
  for ii,a in enumerate(fl):
   a0=np.asarray(a['actual_candidate_calyx_base_m']);aw=np.asarray(a['actual_candidate_axis'])
   for b in fl[ii+1:]:
    b0=np.asarray(b['actual_candidate_calyx_base_m']);bw=np.asarray(b['actual_candidate_axis'])
    d=segment_distance(a0+aw*low*MM,a0+aw*high*MM,b0+bw*low*MM,b0+bw*high*MM)
    rad=(radius+(1.265 if a['central']and label=='calyx' else radius))*MM
    pair.append((d-rad,a['index'],b['index']))
  m=min(pair);envelopes.append(dict(tissue=label,minimum_conservative_cylinder_clearance_m=m[0],nearest_floret_pair=list(m[1:]),potentially_overlapping_envelope_pairs=sum(x[0]<0 for x in pair)))
 contact=calyx_surface_contact(V,F,B.groups,fl)
 assert not contact['actual_candidate_calyx_surface_contact_pairs']
 assert all(x['minimum_conservative_cylinder_clearance_m']>0 for x in envelopes if x['tissue']!='calyx')
  # Exact float32 geometry metrics, not merely dimensions from design inputs.
 for f in fl:
  i=f['index'];base=np.asarray(f['actual_candidate_calyx_base_m']);w=np.asarray(f['actual_candidate_axis'])
  def dim(p):
   dv=p.astype('f8')-base;x=dv@w;r=np.linalg.norm(dv-x[:,None]*w,axis=1)
   return float(x.max()),2.*float(r.max())
  ap,bp,_,_=B.groups['Floret %02d green calyx'%i]
  ac,bc,_,_=B.groups['Floret %02d five-lobed corolla'%i]
  aa,bb=dim(V[ap:bp]);cc,dd=dim(V[ac:bc])
  rid=sorted(set(y for x in f['stamens']for y in x['actual_shared_root_vertex_ids']))
  ee,ff=dim(V[rid])
  assert abs(aa-f['calyx_length_m'])<1.e-8 and abs(cc-f['corolla_length_m'])<1.e-8 and abs(ee-f['fused_tube_length_m'])<1.e-8
  if f['central']:assert .0022<=bb<=.0028 and .0018<=ff<=.0021
  else:assert .0011<=bb<=.0017 and ff<=.00100001
  f['actual_f32_calyx_length_diameter_m']=[aa,bb]
  f['actual_f32_corolla_length_diameter_m']=[cc,dd]
  f['actual_f32_fused_tube_length_separation_diameter_m']=[ee,ff]
 counts=collections.Counter(x['new_candidate_stamens']for x in fl)
 # Exact topology of fused branches: each adjacent sector shares its
 # radial edge (two vertex IDs) and every sector owns one actual branch.
 for f in fl:
  roots=[x['actual_shared_root_vertex_ids']for x in f['stamens']]
  n=len(roots);assert n==f['new_candidate_stamens']
  assert all(len(set(roots[k])&set(roots[(k+1)%n]))==2 for k in range(n))
  assert len(set(k for x in roots for k in x))==2*n
 # Source/world units: exact source actor scale/range preserved separately.
 summary=dict(scope='One actual native mature local head anatomy candidate. Original peduncle vertices/topology/materials exactly retained, all fifteen actual floret mappings preserved, compact anatomy and actual donor-derived filament paths. Native actor world dimensions still follow original scale clocks. No visual, all-surface collision, biological pollination, petal motion or anther fidelity claim.',variant=2,source_position_sha256=h(v),source_native_face_material_sha256=h(mat),source_native_corner_vertices_sha256=h(loops),source_native_face_offsets_sha256=h(po),candidate_position_sha256=h(V),candidate_face_material_sha256=h(MAT),candidate_corner_vertices_sha256=h(lp),candidate_face_offsets_sha256=h(off),candidate_smooth_face_sha256=h(np.asarray(B.s,dtype='?')),source_actual_vertices=len(v),candidate_vertices=len(V),candidate_faces=len(F),candidate_loops=len(lp),original_first_18_stalk_vertices_and_14_faces_exact=True,original_florets=len(fl),old_base_span_m=oldspan,candidate_compact_receptacle_diameter_m=diam,candidate_floret_seat_pairwise_span_m=span,actual_receptacle_lower_ring_max_outward_exact_terminal_stalk_face_distance_m=float(np.max(base_gap)),original_stamen_paths=sum(f['original_source_strands']for f in fl),candidate_stamens=sum(f['new_candidate_stamens']for f in fl),stamens_per_floret_histogram=dict(counts),actual_one_fused_connected_organ_per_floret=True,all_named_tissue_components_closed_oriented_connected_vertex_links=True,minimum_triangle_area_m2=area,all_fourteen_actual_peripheral_pedicels_and_sessile_central_calyx_basal_rings_receptacle_seated=True,conservative_interfloret_envelopes=envelopes,actual_local_calyx_surface_contact=contact,source_head_bounds_m=[v.min(0).tolist(),v.max(0).tolist()],candidate_head_bounds_m=[V.min(0).tolist(),V.max(0).tolist()],tissue_component_proof=proof,florets=fl)
 return V,F,MAT,np.asarray(B.s,dtype='?'),summary
