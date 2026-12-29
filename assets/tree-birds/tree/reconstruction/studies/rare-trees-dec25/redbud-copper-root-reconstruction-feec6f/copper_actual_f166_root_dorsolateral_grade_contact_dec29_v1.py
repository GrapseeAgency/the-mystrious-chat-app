"""Direct original terrain grade intersection check for actual changed
root dorsal shoulders. Preserve all original rooted intersections but no
new grade obstruction. Uses unchanged exact SAT; no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
from cercis_fagus_actual_f166_root_crown_habitat_source_dec29_v1 import terrain_surface
D=Path(__file__).resolve().parent
def fan_tri(off,flat,fan):
 T=[]
 for n in np.unique(np.diff(off)):
  J=np.flatnonzero(np.diff(off)==n);V=np.roll(flat[off[J,None]+np.arange(n)],-fan,axis=1)
  for i in range(1,n-1):T.extend(V[:,[0,i,i+1]])
 return np.asarray(T,dtype='<i4')
def main():
 p=argparse.ArgumentParser()
 for k in ('compound','candidate','strict0','strict1','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.compound,a.candidate,a.strict0,a.strict1))==('acdb7894f02c07a2dc58b87cc4f910e89da74ba7680103ecc215747343a89f12','9acc5079894f8a914b4141c3edda99139d135849160b04650fe78f784c8191aa','5da356ba8fd7c874c1cb7d2776d7d4ea24dbae6582c102c6337f59f466f89f8b','285743a4d498fcaf00ebe3b1724ac823b7d42af2a5c8019ff28e249d49c11613'),'exact prior both-fan physical source')
 with np.load(a.compound,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 q=json.loads(a.candidate.read_text());X=d['actual_root_corrected_wood_xyz'];Y=X.copy();ids=d['wood_original_ids']
 for r in q['actualRows']:
  j=np.searchsorted(ids,r['actualOriginalRingIDs']);v=np.asarray(r['actualNewRootXYZ'],dtype='<f4');need(F(X[j],'<f4')==r['actualPriorRootXYZSHA256'] and F(v,'<f4')==r['actualNewRootXYZSHA256'],'exact actual root material');Y[j]=v
 touched=np.any(X!=Y,axis=1);need(F(Y,'<f4')==q['actualNewRootGeometrySHA256'],'full actual refined wood hash')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged exact SAT');exact=onlyfn(sat,'exact_sat')
 t=d['terrain_xyz'];tf=np.split(d['terrain_vertices'],d['terrain_offsets'][1:-1]);rows=[]
 for fan in (0,1):
  G=terrain_surface(t,[np.roll(f,-fan) if len(f)==4 else f for f in tf]);pre=X[touched,2]-G(X[touched,0],X[touched,1]);after=Y[touched,2]-G(Y[touched,0],Y[touched,1]);need(np.all(pre>0),'all original changed points above actual original grade')
  T=fan_tri(d['wood_offsets'],np.searchsorted(ids,d['wood_poly_vertices']),fan);j=np.flatnonzero(touched[T].any(1));old=X[T[j]].astype(float);new=Y[T[j]].astype(float)
  K=fan_tri(d['terrain_offsets'],d['terrain_vertices'],fan);Z=t[K];lo=np.minimum(old.min((0,1)),new.min((0,1)));hi=np.maximum(old.max((0,1)),new.max((0,1)));sel=np.flatnonzero(((Z.min(1)<=hi+1e-9)&(Z.max(1)>=lo-1e-9)).all(1))
  def hit(A):
   i,k,_=sweep(A,Z[sel].astype(float),T[j],K[sel]+len(X));h=exact(A[i],Z[sel[k]].astype(float));return set(zip(j[i[h]].tolist(),sel[k[h]].tolist())),len(i)
  O,oc=hit(old);N,nc=hit(new);rows.append({'fan':fan,'actualChangedRootPoints':int(touched.sum()),'actualPriorMinimumAboveGradeM':float(pre.min()),'actualCandidateMinimumAboveGradeM':float(after.min()),'actualMovedVerticesBelowGrade':int(np.sum(after<=0)),'actualOldNarrowPairs':oc,'actualNewNarrowPairs':nc,'actualOriginalIntentionalTerrainContacts':len(O),'actualNewTerrainContacts':len(N),'actualNovelRootTerrainPairs':sorted(N-O),'actualGoneOldTerrainPairs':sorted(O-N),'held':bool(np.any(after<=0) or N-O or O-N)})
 o={'kind':'Actual directly checked original terrain and shoulder geometry exact contacts and changed vertex grade; old root/grade contacts preserved, no hiding. Current static f166 only.','actualRows':rows,'held':any(x['held'] for x in rows),'nativeStarted':False}
 a.out.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(H(a.out),rows)
if __name__=='__main__':main()
