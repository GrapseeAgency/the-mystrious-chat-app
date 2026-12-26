"""Actual two geometrically coarse, connected six-sided R10C lateral root
bodies. Conforming physical subdivided tubular surface with curved
intermediate radial/axial points, same original ring/socket/host positions
and exact source triangular surface before active maturation. No smooth
shade or paint substitution. New indices appended. Full shape-key and
physical-root gate separate."""
import numpy as np
from grounded_root_relief import grade
def need(q,m):
 if not bool(q):raise RuntimeError(m)
def edges(t):return [(min(a,b),max(a,b))for a,b in zip(t,t[1:]+t[:1])]
def fan(v):return [[v[0],v[i],v[i+1]]for i in range(1,len(v)-1)]
def split_triangle(t,mid):
 m=[mid.get(e)for e in edges(t)];n=sum(q is not None for q in m)
 if not n:return [t]
 if n==3:
  a,b,c=t;x,y,z=m;return [[a,x,z],[x,b,y],[z,y,c],[x,y,z]]
 if n==1:
  j=next(i for i,q in enumerate(m)if q is not None);a,b,c=t[j:]+t[:j];x=m[j];return [[a,x,c],[x,b,c]]
 j=next(i for i,q in enumerate(m)if q is None);r=(j+1)%3;a,b,c=t[r:]+t[:r];x=m[r];y=m[(r+1)%3];need(x is not None and y is not None,'conforming two-edge triangle split');return [[a,x,c],[x,y,c],[x,b,y]]
def topology(O,F,M,affected,params,nv):
 fs=[F[O[i]:O[i+1]].tolist()for i in range(len(M))];sel=set(int(i)for i in affected);need(len(sel)==98,'two actual original 6-sided root tube strips with eight rings plus caps')
 mid={};mapping=[]
 for i in sorted(sel):
  for t in fan(fs[i]):
   for e in edges(t):
    if e not in mid:mid[e]=nv+len(mid);mapping.append(e)
 owner={}
 for i,p in enumerate(params):
  rings=np.asarray([p['boundary'],*p['new_ring_ids']],np.int32);need(rings.shape==(9,6),'same original six welded parent boundary and real six angular source rows')
  for j,rr in enumerate(rings):
   for c,v in enumerate(rr):need(v not in owner,'distinct actual root tube source points');owner[int(v)]=(i,j,c)
 natural_edges=set()
 for i,p in enumerate(params):
  R=np.asarray([p['boundary'],*p['new_ring_ids']],np.int32)
  for j,r in enumerate(R):
   for c in range(6):natural_edges.add(tuple(sorted((int(r[c]),int(r[(c+1)%6])))))
  for j in range(8):
   for c in range(6):natural_edges.add(tuple(sorted((int(R[j,c]),int(R[j+1,c])))))
 faces=[];roles=[];old_face=[];changed_faces=[]
 for i,f in enumerate(fs):
  shared=any(e in mid for e in edges(f))
  if i not in sel and not shared:faces.append(f);roles.append(int(M[i]));old_face.append(i);continue
  n0=len(faces);pieces=[]
  for t in fan(f):pieces.extend(split_triangle(t,mid))
  for t in pieces:faces.append(t);roles.append(int(M[i]));old_face.append(i)
  changed_faces.extend(range(n0,len(faces)))
 O2=np.r_[0,np.cumsum([len(f)for f in faces])].astype(np.int64);F2=np.asarray([v for f in faces for v in f],np.int32);M2=np.asarray(roles,np.int32)
 rings12=[]
 for p in params:
  rr=[]
  for ring in [p['boundary'],*p['new_ring_ids']]:
   x=[]
   for j,a in enumerate(ring):
    x.extend([int(a),mid[tuple(sorted((int(a),int(ring[(j+1)%6]))))]])
   rr.append(x)
  rings12.append(rr)
 return {'edge_pairs':np.asarray(mapping,np.int32),'edge_to_index':mid,'old_face_id':np.asarray(old_face,np.int32),'new_changed_faces':np.asarray(changed_faces,np.int32),'owner':owner,'root_rings12':rings12,'original_root_faces':np.asarray(sorted(sel),np.int32),'original_parent_boundary_edges':sum(1 for a,b in mid if a in owner and b in owner and owner[a][1]==0 and owner[b][1]==0),'newnv':nv+len(mid),'O':O2,'F':F2,'M':M2}
def sm(a,b,x):
 s=np.clip((x-a)/(b-a),0.,1.);return s*s*(3.-2.*s)
def curved_mid(a,b,c,d):return (9.*(b+c)-a-d)/16.
def points(old,params,top,age,strength=.72):
 nv=len(old);need(top['newnv']==nv+len(top['edge_pairs']),'same root old source prefix');pairs=top['edge_pairs'];x=old.astype(float);z=(x[pairs[:,0]]+x[pairs[:,1]])*.5;target=z.copy();blend=float(sm(.345,.78,age))*strength
 R=[np.asarray([p['boundary'],*p['new_ring_ids']],np.int32)for p in params];own=top['owner']
 def q(i,j,k):return x[R[i][j,k%6]]
 def circum(i,j,k):
  b,c=q(i,j,k),q(i,j,k+1)
  return (b+c)*.5 if j==0 else curved_mid(q(i,j,k-1),b,c,q(i,j,k+2))
 def axial(i,j,k):
  b,c=q(i,j,k),q(i,j+1,k);a=q(i,j-1,k)if j>0 else 2.*b-c;d=q(i,j+2,k)if j<7 else 2.*c-b
  h=curved_mid(a,b,c,d)
  # Round the actual original angular ridge on the longitudinal edge,
  # most important near the six-point first root collar. Original root
  # socket vertices and the full first ring positions stay exact.
  inward0=.5*(q(i,j,k-1)+q(i,j,k+1))-b;inward1=.5*(q(i,j+1,k-1)+q(i,j+1,k+1))-c
  return h+.12*.5*(inward0+inward1)
 for n,(a,b) in enumerate(pairs):
  pa,pb=own[int(a)],own[int(b)];need(pa[0]==pb[0],'actual root refinement does not connect other roots');i,j,k=pa;_,l,m=pb
  if j==l:
   if j==0 or (m-k)%6 not in (1,5):continue
   k=k if (m-k)%6==1 else m;target[n]=circum(i,j,k)
  else:
   if j>l:j,l=l,j;k,m=m,k
   need(l==j+1,'same exact previous root face spans single source station')
   if k==m:target[n]=axial(i,j,k)
   else:
    need((m-k)%6 in (1,5),'same actual quad fan diagonal on tube shoulder')
    c=k if (m-k)%6==1 else m
    b0=circum(i,j,c);c0=circum(i,l,c);a0=circum(i,j-1,c)if j>0 else 2.*b0-c0;d0=circum(i,l+1,c)if l<8 else 2.*c0-b0;target[n]=curved_mid(a0,b0,c0,d0)
 # Each physical altered point is a local rounded continuation, with bounded
 # amplitude by actual source chord and real individual root thickness.
 delta=(target-z)*blend;dist=np.linalg.norm(delta,axis=1);chord=np.linalg.norm(x[pairs[:,0]]-x[pairs[:,1]],axis=1);cap=np.minimum(.0065*float(sm(.20,.78,age)),.23*chord);delta*=np.minimum(1.,cap/np.maximum(1e-15,dist))[:,None]
 candidate=z+delta
 # Do not create a new visible uplift at a physically buried real root end.
 # Above-grade cap is rounded, but crest heights cannot exceed prior local
 # actual source endpoint crest by >1.0mm.
 oldh=x[pairs[:,0],2]-grade(x[pairs[:,0],0],x[pairs[:,0],1]);oldh2=x[pairs[:,1],2]-grade(x[pairs[:,1],0],x[pairs[:,1],1]);hi=np.maximum(oldh,oldh2)+.001;lo=np.minimum(oldh,oldh2)-.001
 if blend>0:
  level=grade(candidate[:,0],candidate[:,1]);candidate[:,2]=np.clip(candidate[:,2],level+lo,level+hi)
  exact=np.linalg.norm(delta,axis=1)<1e-15;candidate[exact]=z[exact]
 out=np.concatenate((old,candidate.astype(np.float32)),axis=0);need(np.array_equal(out[:nv],old),'all original native geometry/leaf/root socket source vertices exact')
 return out,{'new_root_mid_vertices':len(candidate),'actual_nonzero_curved_mid_vertices':int(np.count_nonzero(np.any(candidate.astype(np.float32)!=z.astype(np.float32),axis=1))),'actual_max_curved_physical_mid_displacement_m':float(np.max(np.linalg.norm(candidate-z,axis=1))),'actual_age_rounded_surface_weight':blend}
