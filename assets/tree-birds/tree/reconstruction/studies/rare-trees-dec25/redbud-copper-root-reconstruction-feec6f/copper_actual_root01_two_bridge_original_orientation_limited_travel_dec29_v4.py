"""Actual remaining f18 root01 first bridge corner folds after center-preserving taper. Restore measured material travel on implicated original host-to-second bridge columns at existing first bridge centerline fraction, smoothly blend adjacent columns, preserve stem aperture, actual root/cap and all other roots. f28 held unchanged; no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a','6601ecb98678ed68fb342a19941cde5bfc69ffda75991af6875c9a8c9f3bf091')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','root01','taper','corner','full_corner','prior_relative','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and H(a.corner)=='aea3689ef882d75b29be68f48205878b1b04c3cc0f77d6dc879f34f21b93cd5d' and H(a.full_corner)=='84ea59187550db69b3c65352364c5631c288d788bb138105306fb46b6d794581' and H(a.prior_relative)=='1ee587721ea2637fc0f01adb49b6085829719db61959ce4ac80d710df5bd3beb' and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.root01,a.taper))==PINS,'exact actual source and held taper')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact predicate');exact=onlyfn(sat,'exact_sat')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);P=d['original_raw_f18'];prior=P.copy()
 for path in (a.root0,a.roots45):
  rec=next(x for x in json.loads(path.read_text())['actualRows'] if x['actualFrame']==18);need(not rec['held'],'previous qualified corrected roots')
  for z in rec['actualRootRecords']:prior[ix[np.asarray(z['actualRootOriginalIDs'])]]=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4')
 r=next(x for x in json.loads(a.root01.read_text())['actualRows'] if x['actualFrame']==18);I=np.asarray(r['actualOriginalRoot01VertexIDs']);W=np.asarray(r['actualCorrectedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualCorrectedRoot01XYZSHA256'],'actual prior root01');prior[ix[I]]=W
 q=next(x for x in json.loads(a.taper.read_text())['actualRows'] if x['actualFrame']==18);ids0=np.concatenate([z['actualOriginalRingIDs'] for z in q['actualMaterialRingRecords']]);W=np.asarray(q['actualChangedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==q['actualChangedRoot01XYZSHA256'],'actual tapered root01 shape');prior[ix[ids0]]=W
 ap=d['original_aperture_vertex_ids'].reshape(6,22)[1];b1=np.arange(212780,212802);b2=np.arange(212802,212824);shaft=np.arange(6768,6792)
 oldc=json.loads(a.corner.read_text());need(oldc['held'] and len(oldc['actualChecks'][0]['actualCurrentStrictPairs'])==1,'actual distinct previous first bridge-only candidate held')
 prior[ix[np.asarray(oldc['actualChangedOriginalSourceIDs'])]]=np.asarray(oldc['actualChangedWorldXYZ'],dtype='<f4')
 A=prior[ix[ap]].astype(float);B=prior[ix[b1]].astype(float);C0=prior[ix[b2]].astype(float);S=prior[ix[shaft]].astype(float)
 ctr=np.array([A.mean(0),B.mean(0),C0.mean(0),S.mean(0)]);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ctr,axis=0),axis=1))];u=arc[1:3]/arc[-1]
 z=np.arange(22)*24/22.;i=np.floor(z).astype(int);a0=(z-i)[:,None];end=(1-a0)*S[i]+a0*S[(i+1)%24]
 hold=oldc['actualChecks'][0]['actualCurrentStrictPairs'];s=set()
 for x,y in hold:
  for j in (x[0],y[0]):s.update(int(k-212780 if k in b1 else k-212802) for k in poly[j] if k in b1 or k in b2)
 need(s=={17,18,19},'actual second strip corner material columns');s.update(oldc['actualContactColumnIndices'])
 weights=np.asarray([1. if j in s else .5 if min(min((j-i)%22,(i-j)%22) for i in s)==1 else 0. for j in range(22)])
 Y=prior.copy()
 for ring,v,t in ((b1,B,u[0]),(b2,C0,u[1])):
  target=(1-t)*A+t*end;Y[ix[ring]]= ((1-weights[:,None])*v+weights[:,None]*target).astype('<f4')
 changed=np.r_[b1[weights>0],b2[weights>0]];need(np.array_equal(Y[~np.isin(ids,changed)],prior[~np.isin(ids,changed)]),'all outside actual corner bridge columns unchanged')
 full=json.loads(a.full_corner.read_text());need(full['held'] and all(not x['actualCurrentStrictPairs'] for x in full['actualChecks']) and any(x['actualOrientationHolds'] for x in full['actualChecks']),'previous full material travel contact free but orientation held')
 need(np.array_equal(Y[ix[changed]],np.asarray(full['actualChangedWorldXYZ'],dtype='<f4')),'literal prior full geometry')
 # Determine maximal safe material travel from actual signed normal
 # polynomial roots (unchanged strictly positive orientation predicate).
 # A0->A1 edge vectors are linear; dot of current normal with moved
 # triangle normal is quadratic, exact coefficients from source.
 limits=[]
 for fan in (0,1):
  T,L=triangles(poly,fan);J=ix[T];sel=np.flatnonzero(np.isin(T,changed).any(1));A=prior[J[sel]].astype(float);Q=Y[J[sel]].astype(float);E=A[:,1:]-A[:,:1];D=(Q-A)[:,1:]-(Q-A)[:,:1];N=np.cross(E[:,0],E[:,1]);N1=np.cross(E[:,0],D[:,1])+np.cross(D[:,0],E[:,1]);N2=np.cross(D[:,0],D[:,1]);O=P[J[sel]].astype(float);Norig=np.cross(O[:,1]-O[:,0],O[:,2]-O[:,0]);
  for label,ref in [('prior',N),('original',Norig)]:
   p0=(ref*N).sum(1);p1=(ref*N1).sum(1);p2=(ref*N2).sum(1)
   for j,(x,y,z) in enumerate(zip(p0,p1,p2)):
    if x<=1e-28:continue
    sol=np.roots([z,y,x]) if abs(z)>1e-30 else np.roots([y,x])
    for v in sol:
     if abs(v.imag)<1e-10 and 0<v.real<=1:limits.append((float(v.real),fan,list(L[sel[j]]),label))
 need(bool(limits),'actual full material orientation boundary exists');limit=min(limits);alpha=limit[0]*(1-1e-3)
 # Give a measured safety margin inside first actual orientation root.
 # No threshold relaxation, exact float32 source and strict contacts.
 Y[ix[changed]]=(prior[ix[changed]].astype(float)+(Y[ix[changed]].astype(float)-prior[ix[changed]].astype(float))*alpha).astype('<f4')
 checks=[];scope=np.r_[np.arange(6768,7584),np.arange(212780,212824)]
 for fan in (0,1):
  T,L=triangles(poly,fan);J=ix[T];loc=np.flatnonzero(np.isin(T,scope).any(1));chl=np.flatnonzero(np.isin(T,changed).any(1))
  def test(X):
   V=X[J].astype(float);i,j,_=sweep(V[loc],V,T[loc],T);i=loc[i];h=exact(V[i],V[j]);return {tuple(sorted((int(v),int(w)))) for v,w in zip(i[h],j[h])}
  before=test(prior);after=test(Y);A0=prior[J[chl]].astype(float);B0=Y[J[chl]].astype(float);N=np.cross(A0[:,1]-A0[:,0],A0[:,2]-A0[:,0]);M=np.cross(B0[:,1]-B0[:,0],B0[:,2]-B0[:,0]);nn=np.linalg.norm(N,axis=1);mm=np.linalg.norm(M,axis=1);sel=nn>1e-14;dot=(N[sel]*M[sel]).sum(1)/np.maximum(nn[sel]*mm[sel],1e-30)
  O=P[J[loc]].astype(float);H0=Y[J[loc]].astype(float);N0=np.cross(O[:,1]-O[:,0],O[:,2]-O[:,0]);N1=np.cross(H0[:,1]-H0[:,0],H0[:,2]-H0[:,0]);n0=np.linalg.norm(N0,axis=1);n1=np.linalg.norm(N1,axis=1);k0=n0>1e-14;dot0=(N0[k0]*N1[k0]).sum(1)/np.maximum(n0[k0]*n1[k0],1e-30)
  checks.append({'actualDirectOriginalOrientationMinDot':float(dot0.min()),'actualDirectOriginalOrientationHolds':[list(L[i]) for i in loc[k0][dot0<=0]],'fan':fan,'actualPriorStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(before)],'actualCurrentStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(after)],'actualNewStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(after-before)],'actualMinimumNormalDot':float(dot.min()),'actualOrientationHolds':[list(L[i]) for i in chl[sel][dot<=0]]})
 out={'kind':'Actual Copper f18 root01 both bridge corner direct original plus prior orientation-limited common material travel correction from measured folded original host-to-second ring column. All source outside actual twelve changed rows, qualified neighbors and cap unchanged; no f28 or lifecycle promotion.','pins':PINS,'actualFrame':18,'actualMaterialTravelFraction':u.tolist(),'actualContactColumnIndices':sorted(s),'actualFirstOrientationBoundary':list(limit),'actualSelectedPhysicalMaterialTravelFraction':alpha,'actualChangedOriginalSourceIDs':changed.tolist(),'actualChangedWorldXYZ':Y[ix[changed]].tolist(),'actualChangedXYZSHA256':F(Y[ix[changed]],'<f4'),'actualMaxCorrectionM':float(np.linalg.norm(Y[ix[changed]].astype(float)-prior[ix[changed]].astype(float),axis=1).max()),'actualChecks':checks,'held':any(x['actualCurrentStrictPairs'] or x['actualOrientationHolds'] or x['actualDirectOriginalOrientationHolds'] for x in checks),'actualRoot01F28HeldUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),out['held'],[(x['fan'],len(x['actualPriorStrictPairs']),len(x['actualCurrentStrictPairs']),len(x['actualOrientationHolds'])) for x in checks])
if __name__=='__main__':main()
