"""Actual new organic physical material patch vs full persistent annual
twig source seat neighborhoods. No guessed annual roster: root material
consumer supplies actual original persistent twig seats. Also executable
on the actual previous original local actor seats as a narrower source
proof. Preserve full body/peer/wind/native holds."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
PINS={0:'a219218034f5c00676f61fa978444337ee06071df3a589cb05cf2a581975eaec',1:'e31563defc698fbfd6ce4f2560254898ef603b2a77e00679a5a81d05c886ada8'}
def point_triangle_distances(sub,pts):
 A,B,C=np.moveaxis(sub,1,0);u=B-A;v=C-A;w=pts[None]-A[:,None];uu=np.sum(u*u,1);vv=np.sum(v*v,1);uv=np.sum(u*v,1);wu=np.einsum('ijk,ik->ij',w,u);wv=np.einsum('ijk,ik->ij',w,v);den=uu*vv-uv*uv
 need(np.min(den)>0,'actual original/new material support subfacet positive area')
 l=(vv[:,None]*wu-uv[:,None]*wv)/den[:,None];m=(uu[:,None]*wv-uv[:,None]*wu)/den[:,None];inside=(l>=0)&(m>=0)&(l+m<=1)
 D=np.sum((w-l[:,:,None]*u[:,None]-m[:,:,None]*v[:,None])**2,2);D=np.where(inside,D,np.inf)
 for e in range(3):
  x=sub[:,e];d=sub[:,(e+1)%3]-x;w=pts[None]-x[:,None];t=np.clip(np.einsum('ijk,ik->ij',w,d)/np.sum(d*d,1)[:,None],0,1);D=np.minimum(D,np.sum((w-t[:,:,None]*d[:,None])**2,2))
 return np.maximum(0.,np.sqrt(D)-1e-12)
def check(proof,actor_by_owner):
 r=json.loads(Path(proof).read_text())['actualRows'][0];f=r['fan'];need(H(Path(proof))==PINS[f] and not r['held'],'exact actual qualified five-axis source')
 W=np.asarray(r['actualLocalXYZFloat32'],dtype='<f4').astype(float);T=np.asarray(r['actualLocalTriangles'],dtype='<i4');need(F(W,'<f4')==r['actualLocalXYZFloat32SHA256'] and F(T,'<i4')==r['actualLocalTrianglesSHA256'],'literal current material compound')
 tok=r['actualLocalVertexTokens'];L={x['actualNewToken']:x for x in r['actualNewSourceVertexMaterialRows']};n=len(W)-len(L);orig=W.copy();moved=np.zeros(len(W),bool);owner=np.empty(len(W),dtype=object);owner[:]=None;margin=np.zeros(len(W))
 for i,t in enumerate(tok[n:],n):
  z=L[t];need(np.array_equal(W[i].astype('<f4'),np.asarray(z['actualNewPointXYZ'],dtype='<f4')),'literal source organic point')
  orig[i]=z['actualOriginalPointXYZ'];moved[i]=z['actualDisplacementM']>0;owner[i]=z['actualOwner'];margin[i]=z['actualSourceActorProtectionMarginM']
 changed=np.flatnonzero(moved[T].any(1));group={}
 for i in changed:
  t=T[i];k=set(owner[t[moved[t]]]);need(len(k)==1,'all new material corners belong to one actual source owner');group.setdefault(k.pop(),[]).append(i)
 allrows=[];hits=[]
 for k,i in group.items():
  need(k in actor_by_owner,'actual complete source support roster includes changed owner '+k)
  rr=actor_by_owner[k];pts=np.asarray([x['actualSeatXYZ'] for x in rr],float).reshape(-1,3);I=np.asarray(i);m=margin[T[I]].max(1);A=orig[T[I]];B=W[T[I]]
  if len(pts):
   old=point_triangle_distances(A,pts);new=point_triangle_distances(B,pts);g=np.minimum(old,new)-m[:,None];bad=np.argwhere(g<=0)
   for ii,jj in bad:hits.append({'actualOwner':k,'actualTriangle':int(I[ii]),'actualSeatIdentity':rr[jj]['identity'],'actualOldDistanceM':float(old[ii,jj]),'actualNewDistanceM':float(new[ii,jj]),'actualOriginalProtectionRadiusM':float(m[ii])})
   clear=float(g.min());N=g.size
  else:clear=None;N=0
  allrows.append({'actualOwner':k,'actualOriginalSeatCount':len(pts),'actualChangedMaterialTriangleCount':len(I),'actualOldAndNewSeatDistancePairs':N,'actualMinimumOriginalProtectionMarginM':clear})
 return {'actualFiveAxisProofSHA256':H(Path(proof)),'actualRowChecks':allrows,'actualSupportNeighborhoodHolds':hits,'held':bool(hits),'actualChangedTriangleCount':len(changed),'actualOriginalSupportAndGeometryUnmodified':True}
def full_annual(proof,annual,seats):
 """Root-only after replaying actual original persistent annual source.
 All own source identity rows, including those retaining zero blades."""
 q=json.loads(Path(proof).read_text())['actualRows'][0];g={k:[] for k in q['actualOriginalAllActorRowsRetained']}
 need(len(annual)==len(seats),'all actual original annual seats provided')
 for a,p in zip(annual,seats):
  owner=a['originalRow']['owner']
  if owner in g:g[owner].append({'identity':[a['group'],a['index']],'actualSeatXYZ':np.asarray(p,float).tolist()})
 r=check(proof,g);need(not r['held'],'actual full persistent annual twig source protected neighborhood holds: '+json.dumps(r['actualSupportNeighborhoodHolds'][:8]))
 return r
def main():
 p=argparse.ArgumentParser();p.add_argument('proof',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists(),'fresh local actual source actor proof')
 q=json.loads(a.proof.read_text())['actualRows'][0];g={k:[{'identity':[x['frame'],x['group'],x['index']],'actualSeatXYZ':x['actualOriginalSeat']} for x in r] for k,r in q['actualOriginalAllActorRowsRetained'].items()}
 r=check(a.proof,g);out={'kind':'Actual local original f282/f506 visible actor seat neighborhood vs original and new static material subfacets. Not full persistent annual or body/peer/native acceptance.','actualLocalSeatProof':r,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),r['held'],len(r['actualSupportNeighborhoodHolds']),[(x['actualOwner'],x['actualMinimumOriginalProtectionMarginM']) for x in r['actualRowChecks']])
if __name__=='__main__':main()
