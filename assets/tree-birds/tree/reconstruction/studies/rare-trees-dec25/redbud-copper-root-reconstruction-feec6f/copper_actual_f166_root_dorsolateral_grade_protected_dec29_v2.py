"""Distinct actual free dorsal shoulder candidate after grade-contact hold:
for BOTH exact original fan triangulations, preserve every corner of any
changed-source swept triangle whose AABB could touch true terrain.
Original actual grade contact region untouched, no predicate relaxation;
remaining real local shoulder deformation falls away from grade."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_actual_f166_root_dorsolateral_grade_contact_dec29_v1 import fan_tri
D=Path(__file__).resolve().parent
P=('acdb7894f02c07a2dc58b87cc4f910e89da74ba7680103ecc215747343a89f12','9acc5079894f8a914b4141c3edda99139d135849160b04650fe78f784c8191aa','0627eea985d93264c89eb17078fec8893c44b79f5e22878b7d4ac35f511628f3')
def main():
 p=argparse.ArgumentParser()
 for k in ('compound','candidate','hold','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(v) for v in (a.compound,a.candidate,a.hold))==P,'literal prior candidate and held actual grade')
 with np.load(a.compound,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 q=json.loads(a.candidate.read_text());X=d['actual_root_corrected_wood_xyz'];Y=X.copy();ids=d['wood_original_ids']
 for r in q['actualRows']:
  j=np.searchsorted(ids,r['actualOriginalRingIDs']);v=np.asarray(r['actualNewRootXYZ'],dtype='<f4');need(F(X[j],'<f4')==r['actualPriorRootXYZSHA256'] and F(v,'<f4')==r['actualNewRootXYZSHA256'],'literal prior actual root');Y[j]=v
 need(F(Y,'<f4')==q['actualNewRootGeometrySHA256'],'literal prior candidate body')
 moved=np.any(X!=Y,axis=1);protect=np.zeros(len(X),bool);records=[];T0=[]
 for fan in (0,1):
  T=fan_tri(d['wood_offsets'],np.searchsorted(ids,d['wood_poly_vertices']),fan);j=np.flatnonzero(moved[T].any(1));U=T[j];A=X[U];B=Y[U];lo=np.minimum(A.min(1),B.min(1));hi=np.maximum(A.max(1),B.max(1))
  K=fan_tri(d['terrain_offsets'],d['terrain_vertices'],fan);Z=d['terrain_xyz'][K];zlo=Z.min(1);zhi=Z.max(1)
  near=((zlo<=hi.max(0)+1e-9)&(zhi>=lo.min(0)-1e-9)).all(1);zlo=zlo[near];zhi=zhi[near]
  # Chunked exact six AABB bounds; no approximate center pruning.
  contacts=[]
  for k in range(0,len(U),64):
   i=np.flatnonzero(((lo[k:k+64,None]<=zhi[None]+1e-9)&(hi[k:k+64,None]>=zlo[None]-1e-9)).all(2).any(1))+k;contacts.extend(i.tolist())
  protect[U[contacts].ravel()]=True;T0.append((U,np.asarray(contacts,int),lo,hi,zlo,zhi));records.append({'fan':fan,'actualOriginalSweptChangedTriangles':len(U),'actualPotentialTrueGradeTriangles':int(near.sum()),'actualAllPotentialGradeTouchedSweptTrianglesProtected':len(contacts)})
 Y[protect]=X[protect];new=np.any(X!=Y,axis=1);need(new.any() and np.all(new<=moved),'distinct genuine source shoulders remain after grade guard')
 for (U,c,lo,hi,zlo,zhi),r in zip(T0,records):
  need(not np.any(new[U[c]]) ,'all corners of every old potentially grade-touching swept root face original')
  check=U[new[U].any(1)];L=np.minimum(X[check].min(1),Y[check].min(1));H0=np.maximum(X[check].max(1),Y[check].max(1));n=0
  for k in range(0,len(check),64):n+=int(((L[k:k+64,None]<=zhi[None]+1e-9)&(H0[k:k+64,None]>=zlo[None]-1e-9)).all(2).sum())
  need(n==0,'original and candidate changed swept surface disjoint from terrain all exact bounds');r.update(actualFinalChangedSweptTriangles=len(check),actualFinalChangedSweptGradeBoundPairs=n)
 rows=[]
 for r in q['actualRows']:
  i=np.searchsorted(ids,r['actualOriginalRingIDs']);v=Y[i];m=new[i];need(m.any(),'each actual root retains true free shoulder detail');z={**r,'actualNewRootXYZ':v.tolist(),'actualNewRootXYZSHA256':F(v,'<f4'),'actualChangedOriginalPointCount':int(m.sum()),'actualMaximumDorsolateralRecessionM':float(np.max(X[i][...,2]-v[...,2])),'actualGradeContactMaterialPreserved':True};rows.append(z)
 o={**q,'kind':'Distinct grade-protected actual root shoulder deformation: every original potentially terrain-contacting face unchanged, remaining free root shoulder physical source local; other strict wood and habitat re-evaluation required.','actualPriorGradeHoldSHA256':P[2],'actualOriginalAndNewChangedSweptTerrainBounds':records,'actualPriorCandidateProtectedMovedPoints':int(np.sum(moved&protect)),'actualNewRootGeometrySHA256':F(Y,'<f4'),'actualRows':rows}
 a.out.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(F(Y,'<f4'),H(a.out),[(r['actualRoot'],r['actualChangedOriginalPointCount'],r['actualMaximumDorsolateralRecessionM']) for r in rows],records)
if __name__=='__main__':main()
