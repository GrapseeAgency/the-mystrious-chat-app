"""Exact material inheritance for appended true Fagus parent skin.
Each new root-of-branch skin station is an actual barycentric sample of
three original raw parent fan vertices. Preserve original material
emergence coordinate, bark age and root weight via this same physical
interpolation, not fake new bark/tissue clock. New face material inherits
the original outer parent face linked to each edge. No native."""
import numpy as np
from copper_f166_new_distal_local_material_skin_topology_dec29_v1 import make,OWNER,PARENT
def build(raw,ids,faces,records):
 Y,V,skin,replaced,rec=make(raw,ids,faces,records);X=np.asarray(raw,dtype='<f4');ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids))
 p=records[PARENT];base=p['originalFirstShaftIDs'][0];n=len(p['originalFirstShaftIDs']);grid=X[ix[np.arange(base,base+14*n)]].reshape(14,n,3).astype(float);C=grid.mean(1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
 outer=np.asarray(rec['actualOriginalOuterMaterialParameter']);inner=np.asarray(rec['actualInnerMaterialParameter']);rows=[]
 for w in (.5,1.):
  for U,J in (1-w)*outer+w*inner:
   i=int(np.clip(np.searchsorted(arc,U,side='right')-1,0,len(arc)-2));a=float((U-arc[i])/(arc[i+1]-arc[i]));k=int(np.floor(J));v=float(J-k)
   A=base+i*n+k%n;B=base+i*n+(k+1)%n;D=base+(i+1)*n+k%n;E=base+(i+1)*n+(k+1)%n
   P,W=([A,B,E],[1-v,v-a,a]) if v>=a else ([A,E,D],[1-a,v,a-v])
   if np.min(W)<-1e-12 or abs(sum(W)-1)>1e-12 or (ix[P]<0).any():raise RuntimeError('true parent material weights outside')
   x=grid[(P[0]-base)//n,(P[0]-base)%n]*W[0]+grid[(P[1]-base)//n,(P[1]-base)%n]*W[1]+grid[(P[2]-base)//n,(P[2]-base)%n]*W[2]
   j=len(rows)
   if not np.array_equal(x.astype('<f4'),V[j]):raise RuntimeError('actual new skin point differs from inherited parent material')
   rows.append({'newOriginalID':221272+j,'sourceOriginalIDs':P,'materialWeights':W,'trueParentPositionXYZ':x.tolist()})
 # Each new face inherits unchanged actual parent skin material from
 # bordering original parent face. Existing rewired bridge face excluded.
 bd=rec['actualOldOuterBoundaryIDs'];skip={i for i,_ in replaced};adj=[]
 for j in range(len(bd)):
  edge=set((int(bd[j]),int(bd[(j+1)%len(bd)])))
  hit=[i for i,f in enumerate(faces) if i not in skip and any({int(u),int(v)}==edge for u,v in zip(f,f[1:]+f[:1]))]
  if len(hit)!=1:raise RuntimeError('one true old parent neighboring polygon required')
  adj.append(hit[0])
 face_source=adj+adj
 return rows,face_source
def apply_fields(rows,face_source,original_ids,fields,original_active_material):
 """For guarded material closure caller. Existing source arrays unmodified.
 Append new material values for new surface rows and true parent face mat."""
 idx=np.searchsorted(original_ids,np.asarray([r['sourceOriginalIDs'] for r in rows],int));w=np.asarray([r['materialWeights'] for r in rows],float);out={}
 for k,field in fields.items():
  X=np.asarray(field)[idx];ww=w.reshape(w.shape+(1,)*(X.ndim-2));out[k]=np.sum(X*ww,axis=1).astype(np.asarray(field).dtype)
 return out,np.asarray(original_active_material)[face_source]
