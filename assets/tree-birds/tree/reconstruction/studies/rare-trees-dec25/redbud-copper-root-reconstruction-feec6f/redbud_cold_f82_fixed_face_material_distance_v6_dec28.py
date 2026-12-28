"""Refine intrinsic transition transport by preserving original material
offset to the exact real parent/shaft triangles at the seven held pairs.
No fixed aperture or shaft motion. Original signed normal-distance is
measured on both original and co-grown true faces; each affected transition
row receives the minimum-norm correction that restores that original
material offset. Multiple genuine local faces are coupled via least squares.
This is one physical change, not a free-parameter variation.
"""
import numpy as np

def unit(v):
 n=float(np.linalg.norm(v))
 if n<=1e-14:raise RuntimeError('original fixed source face degenerate')
 return v/n
def normal(p):return unit(np.cross(p[1]-p[0],p[2]-p[0]))

def restore_fixed_face_material_distance(raw,intrinsic,original_ids,T,triids,station,pairs):
 a=np.asarray(raw,dtype='<f4');x=np.asarray(intrinsic,dtype='<f4');T=np.asarray(T,int);ix=np.full(99506,-1,int);ix[original_ids]=np.arange(len(original_ids))
 m=set(np.asarray(station[16:48],int).tolist());constraints={};witness=[]
 for l,r in pairs:
  t=T[np.searchsorted(triids,[l,r])];left=set(t[0].tolist())&m;right=set(t[1].tolist())&m
  if bool(left)==bool(right):raise RuntimeError('these actual seven held contacts require a fixed material face')
  i,j=(0,1) if right else (1,0);fixed=t[i];moving=t[j];A=a[ix[fixed]].astype(float);B=x[ix[fixed]].astype(float);n0=normal(A);n1=normal(B)
  if n0@n1<=0:raise RuntimeError('source host face flipped between original and co-grown geometry')
  rows=[]
  for id0 in moving:
   if id0 not in m:continue
   idx=ix[id0];old=float((a[idx]-A[0])@n0);now=float((x[idx]-B[0])@n1);delta=old-now
   # Preserve signed normal material offset of real source tissue across
   # the same fixed physical host/shaft face, without adding a margin or
   # changing the original collar width.
   constraints.setdefault(int(id0),{})[int((l,r)[i])]=(n1,delta)
   rows.append({'originalVertexID':int(id0),'actualOriginalSignedDistanceM':old,'actualIntrinsicSignedDistanceM':now,'measuredCorrectionM':delta})
  witness.append({'originalPair':[int(l),int(r)],'fixedTriangleID':int((l,r)[i]),'fixedOriginalVertexIDs':fixed.tolist(),'movingOriginalVertexIDs':moving.tolist(),'measurements':rows})
 y=x.copy();records=[]
 for v,con in sorted(constraints.items()):
  A=np.asarray([q[0] for q in con.values()]);b=np.asarray([q[1] for q in con.values()])
  # All measured local normals describe the original tissue's actual host
  # material neighbourhood. Preserve both signed distances where possible;
  # pseudoinverse chooses minimum displacement in the compatible tangent.
  u,s,vt=np.linalg.svd(A,full_matrices=False);rank=s>max(s[0]*1e-3,1e-10)
  d=vt[rank].T@((u[:,rank].T@b)/s[rank])
  # Enforce bounded physical displacement based on measured offsets, not
  # arbitrary expansion; ill-conditioned constraints remain held.
  if np.linalg.norm(d)>2*max(np.abs(b).max(),1e-12):
   d*=2*max(np.abs(b).max(),1e-12)/float(np.linalg.norm(d))
  y[ix[v]]=(x[ix[v]].astype(float)+d).astype('<f4')
  records.append({'originalVertexID':v,'fixedFaceIDs':list(con),'actualDeltaM':d.tolist(),'actualDeltaNormM':float(np.linalg.norm(d)),'actualResidualM':(A@d-b).tolist()})
 outside=~np.isin(original_ids,list(constraints))
 if not np.array_equal(y[outside],x[outside]):raise RuntimeError('outside genuine transition touched')
 return y,{'actualOriginalPairWitness':witness,'actualAffectedTransitionRows':len(records),'actualOutsideRowsExact':int(outside.sum()),'actualCorrections':records,'actualMaxDisplacementM':max(v['actualDeltaNormM'] for v in records),'fixedOriginalApertureAndShaftExact':True}
