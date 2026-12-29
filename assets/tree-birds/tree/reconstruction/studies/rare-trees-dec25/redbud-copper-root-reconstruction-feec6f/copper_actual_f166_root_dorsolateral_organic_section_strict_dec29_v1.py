"""Exact original physical wood changed-region source contact test for
actual f166 free root crest recession. Both fan input triangulations,
same original SAT; conservative global changed-region bbox rejects all
impossible other source triangles. Original old contacted faces recorded
when they persist. No full original unchanged self, native or age claim."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from copper_actual_f166_root_dorsolateral_organic_section_dec29_v1 import B as BUNDLE,R as RECEIPT
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
C={'rising-sun-redbud':'50addf012f147d3ccf0434b84b6ccebefac7f1634e3625e99e2667602fdea470','copper-beech':'d75dfc6c8e71b7cfaac686ae663a003ea4f05c0881ca4bf3ef83f44dbe192d19'}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('copper-beech',))
 for k in ('receipt','bundle','candidate','out'):p.add_argument(k,type=Path)
 p.add_argument('--fan',type=int,choices=(0,1),required=True);a=p.parse_args();sp=a.species;fan=a.fan;need(not a.out.exists() and tuple(H(v) for v in (a.receipt,a.bundle,a.candidate))==(RECEIPT,BUNDLE,'9acc5079894f8a914b4141c3edda99139d135849160b04650fe78f784c8191aa'),'literal original and candidate source')
 q=json.loads(a.receipt.read_text());c=json.loads(a.candidate.read_text());need(all(x['held'] and x['actualOriginalAllSharedAndBuriedPointsExact'] for x in c['actualRows']),'actual source grade candidate held pending strict')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need({**q['actualOriginalArraySHA256'],**q['actualAddedArraySHA256']}=={k:F(v,v.dtype.str) for k,v in d.items()},'literal original source arrays')
 ids=d['wood_original_ids'];X=d['actual_root_corrected_wood_xyz'];Y=X.copy();owner=np.full(len(X),-1,int);new=np.zeros(len(X),bool)
 for j,r in enumerate(c['actualRows']):
  I=np.asarray(r['actualOriginalRingIDs']);ix=np.searchsorted(ids,I);V=np.asarray(r['actualNewRootXYZ'],dtype='<f4');need(np.array_equal(ids[ix],I) and F(X[ix],'<f4')==r['actualPriorRootXYZSHA256'] and F(V,'<f4')==r['actualNewRootXYZSHA256'],'literal actual root candidate')
  Y[ix]=V;owner[ix]=j;new[ix]=np.any(V!=X[ix],axis=2)
 need(np.array_equal(Y[~new],X[~new]) and np.array_equal(Y[:,:2],X[:,:2]),'all other actual source and plan path exact')
 fi=d['wood_face_ids'];off=d['wood_offsets'];flat=d['wood_poly_vertices'];sz=np.diff(off);orig=np.searchsorted(ids,flat);need(np.array_equal(ids[orig],flat),'literal original source face material IDs')
 T=[];L=[]
 for n in np.unique(sz):
  I=np.flatnonzero(sz==n);V=orig[off[I,None]+np.arange(n)];V=np.roll(V,-fan,axis=1)
  for j in range(1,int(n)-1):
   T.extend(V[:,[0,j,j+1]]);L.extend(np.column_stack((fi[I],np.full(len(I),j-1))))
 T=np.asarray(T,dtype='<i4');L=np.asarray(L);changed=np.flatnonzero(new[T].any(1));need(len(changed)>0,'actual candidate changed root faces')
 A=Y[T[changed]].astype(float);A0=X[T[changed]].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N0=np.cross(A0[:,1]-A0[:,0],A0[:,2]-A0[:,0]);bad=np.flatnonzero(np.einsum('ij,ij->i',N,N0)<=0)
 # Conservative actual source region bound, covers every triangle whose
 # candidate bbox can intersect any changed source triangle. Independent
 # original external unchanged self contacts not evaluated.
 lo=A.min((0,1));hi=A.max((0,1));B0=Y[T];use=((B0.min(1)<=hi+1e-9)&(B0.max(1)>=lo-1e-9)).all(1);J=np.flatnonzero(use);B=B0[J].astype(float)
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original strict SAT');exact=onlyfn(sat,'exact_sat')
 i,j,broad=sweep(A,B,T[changed],T[J]);I=changed[i];K=J[j];keep=(I<K)|(~np.isin(K,changed));i=i[keep];j=j[keep];I=I[keep];K=K[keep];hit=exact(A[i],B[j])
 oldhit=exact(X[T[I[hit]]].astype(float),X[T[K[hit]]].astype(float)) if hit.any() else np.zeros(0,bool)
 contacts=[]
 for u,v,was in zip(I[hit],K[hit],oldhit):
  roots=sorted(set(owner[T[u]][new[T[u]]].tolist()+owner[T[v]][new[T[v]]].tolist()));contacts.append({'actualOriginalFaceFanA':L[u].tolist(),'actualOriginalFaceFanB':L[v].tolist(),'actualMovingRootIndices':roots,'actualOldSourceAlreadyContacted':bool(was)})
 rows=[]
 for j,r in enumerate(c['actualRows']):
  m=(owner[T[changed]]==j)&new[T[changed]];rows.append({'actualRoot':r['actualRoot'],'actualChangedSourceTriangles':int(m.any(1).sum()),'actualNewOrientationHolds':int(sum(m[k].any() for k in bad)),'actualStrictUnintendedContacts':sum(j in x['actualMovingRootIndices'] for x in contacts)})
 # Original soil and grass are real separate actual source objects.
 # Check exact every changed wood surface candidate against all actual
 # soil/grass facets, same fan convention and no shared ID exemptions.
 def triangles(off,flat):
  Q=[]
  for n in np.unique(np.diff(off)):
   g=np.flatnonzero(np.diff(off)==n);V=np.roll(flat[off[g,None]+np.arange(n)],-fan,axis=1)
   for k in range(1,int(n)-1):Q.extend(V[:,[0,k,k+1]])
  return np.asarray(Q,dtype='<i4')
 sv=d['actual_soil_xyz'];ST=triangles(d['actual_soil_offsets'],d['actual_soil_faces'])
 sg=d['actual_original_habitat_blade_xyz'];gv=sg.reshape(-1,3);gf=[]
 for k in range(len(sg)):
  b=k*7;gf.extend(((b,b+1,b+2,b+3),(b+3,b+2,b+4,b+5),(b+5,b+4,b+6)))
 go=np.r_[0,np.cumsum([len(x) for x in gf])];GT=triangles(go,np.concatenate(gf))
 hab=[]
 for label,V,K0 in (('soil',sv,ST),('grass',gv,GT)):
  Z=V[K0];J0=np.flatnonzero(((Z.min(1)<=hi+1e-9)&(Z.max(1)>=lo-1e-9)).all(1));u,v,br=sweep(A,Z[J0].astype(float),T[changed],K0[J0]+len(X));hv=exact(A[u],Z[J0[v]].astype(float));hab.append({'kind':label,'actualCandidatePairs':len(u),'actualActualSourceUnintendedContacts':[[int(changed[x]),int(J0[y])] for x,y in zip(u[hv],v[hv])]})
 out={'kind':'Actual f166 changed physical root crest source contact gate, all actual potentially colliding original material triangles conservatively covered. Root source static only, original other unchanged geometry, actor and full age/native pending.','species':sp,'fan':fan,'actualCandidateSHA256':H(a.candidate),'actualOriginalBundleSHA256':H(a.bundle),'actualNewWoodXYZSHA256':F(Y,'<f4'),'actualAllSourceTriangleCount':len(T),'actualChangedRootSourceTriangleCount':len(changed),'actualPotentialOtherTriangleCount':len(J),'actualChangedStrictCandidatePairs':len(I),'actualStrictPairs':contacts,'actualBadOrientationOriginalFaceFans':L[changed[bad]].tolist(),'actualRows':rows,'actualOriginalGroundHabitatStrict':hab,'held':bool(contacts or len(bad) or any(x['actualActualSourceUnintendedContacts'] for x in hab)),'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),out['held'],len(I),len(contacts),len(bad),rows)
if __name__=='__main__':main()
