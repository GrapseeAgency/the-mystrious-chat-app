"""Actual V6 root01 source combined separately with current qualified root00/04/05. No unrelated V2 root motion. Full original finite local central host strict source comparison, all original contacts explicitly retained. Root01 not promoted merely for no new contact."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4 import proximal_descent
from copper_fagus_cold_root01_sector_material_neck_dec28_v6 import sector
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','829ecf9e17208f0dc533c685ed36e546e97b581d54d7331c1f7656873f82dbbf','7d640872949628b67a6bf0b2f2b0d1abe01d860c8b792fbda8925b9096302343','06f496960e262441c3ce1bb6d84bcc0e42f00be9a374136284dcf0e9a34e3e96')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','v6','v4','continuous','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.v6,a.v4,a.continuous))==PINS,'actual source and prior exact root receipts')
 for n,h in [('copper_fagus_cold_root01_sector_material_neck_dec28_v6.py','7d74554a7b33cd0f48f411e64b8611aa4bbc065902a6921d0f2e2cbc536adb95'),('copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4.py','ea72fb96db7765d08e6c5c93bfb33cb8eae8565251ca6153718f7c7826c9c7df')]:need(H(D/n)==h,'exact original source implementation')
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact grade source');src=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in src.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('exact_terrain_grid','ActualPolarGround')],type_ignores=[]),str(G),'exec'),ns);v,ff,rr=ns['exact_terrain_grid']();grade=ns['ActualPolarGround'](v,ff,rr)
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact predicate');exact=onlyfn(sat,'exact_sat')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);R=np.arange(6768,7584);B=np.arange(212780,212824);scope=np.r_[R,B];rootix=ix[scope];q6=json.loads(a.v6.read_text());q4=json.loads(a.v4.read_text());rows=[]
 for f in (18,28):
  P=d[f'original_raw_f{f}'];V2=d[f'original_v2_f{f}'];Z,_=proximal_descent(P,V2,ids);need(F(Z,'<f4')==q4['actualEndpointGeometrySHA256'][f==28],'actual saved V4 geometry')
  W,_=sector(P,Z,ids,d['original_aperture_vertex_ids'],poly) if f==18 else (Z,{})
  need(F(W,'<f4')==q6['actualCorrectedGeometrySHA256'][f==28],'actual saved V6 source exact')
  prior=P.copy()
  for path in (a.root0,a.roots45):
   rec=next(x for x in json.loads(path.read_text())['actualRows'] if x['actualFrame']==f);need(not rec['held'],'actual previous corrected roots')
   for z in rec['actualRootRecords']:prior[ix[np.asarray(z['actualRootOriginalIDs'])]]=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4')
  Y=prior.copy();Y[rootix]=W[rootix];changed=scope[np.any(Y[rootix]!=prior[rootix],axis=1)];need(np.array_equal(Y[~np.isin(ids,scope)],prior[~np.isin(ids,scope)]) and np.array_equal(Y[:,:2],P[:,:2]),'other qualified root source no change')
  tip=Y[ix[R[-24:]]].astype(float);cap=float((tip[:,2]-grade(tip[:,0],tip[:,1])).max());checks=[]
  for fan in (0,1):
   T,lab=triangles(poly,fan);J=ix[T];loc=np.flatnonzero(np.isin(T,scope).any(1));need((J>=0).all(),'actual local source topology')
   def contacts(x):
    A=x[J].astype(float);i,j,_=sweep(A[loc],A,T[loc],T);i=loc[i];h=exact(A[i],A[j]);return {tuple(sorted((int(u),int(v)))) for u,v in zip(i[h],j[h])}
   old=contacts(P);b0=contacts(prior);new=contacts(Y);extra=new-b0;gone=b0-new
   A=prior[J[loc]].astype(float);C=Y[J[loc]].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);M=np.cross(C[:,1]-C[:,0],C[:,2]-C[:,0]);n=np.linalg.norm(N,axis=1);m=np.linalg.norm(M,axis=1);k=n>1e-14;dot=(N[k]*M[k]).sum(1)/np.maximum(n[k]*m[k],1e-30)
   def details(pairs):return [[list(lab[i]),list(lab[j]),T[i].tolist(),T[j].tolist()] for i,j in sorted(pairs)]
   checks.append({'fan':fan,'actualOriginalStrictContactPairs':details(old),'actualPriorQualifiedRootCompoundContactPairs':details(b0),'actualNewRoot01CombinedContactPairs':details(new),'actualNewVersusPriorPairs':details(extra),'actualRemovedPriorPairs':details(gone),'actualNewVersusOriginalPairs':details(new-old),'actualOrientationMinDot':float(dot.min()),'actualOrientationHolds':int((dot<=0).sum())})
  rows.append({'actualFrame':f,'actualOriginalRoot01VertexIDs':scope.tolist(),'actualCorrectedRoot01XYZ':Y[rootix].tolist(),'actualCorrectedRoot01XYZSHA256':F(Y[rootix],'<f4'),'actualOtherRootsExact':True,'actualCapMaximumAboveGradeM':cap,'actualChecks':checks,'held':bool(cap>0 or any(x['actualNewRoot01CombinedContactPairs'] or x['actualOrientationHolds'] for x in checks))})
 out={'kind':'Actual prior V6 root01 local material source alone composed on newer qualified root00/04/05 geometry. Previous V6 no-new contacts does not imply original physical contact closure. Full original source root01 contacts explicit.','pins':PINS,'actualRows':rows,'previousThreeRootContinuousQualificationUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['actualFrame'],x['held'],[(y['fan'],len(y['actualPriorQualifiedRootCompoundContactPairs']),len(y['actualNewRoot01CombinedContactPairs']),len(y['actualNewVersusPriorPairs'])) for y in x['actualChecks']]) for x in rows])
if __name__=='__main__':main()
