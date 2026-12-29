"""Grade-derived source material coordinate for actual Copper f18–28 qualified
four-root geometry. No vertex movement, root concealment, terrain replacement,
material clock change or native. Continuous actual source pose evaluation and
original triangulated grade; material wetness band artistic, not measured."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent
FILES={
'roots45':('COPPER-ACTUAL-ROOT04-05-GROWTH-GRADE-ARC-V1-DEC29.json','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e'),
'root0':('COPPER-ACTUAL-ROOT00-GRADE-QUINTIC-ARC-V2-DEC29.json','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d'),
'root01':('COPPER-ACTUAL-ROOT01-V6-ON-QUALIFIED-GRADE-ROOTS-V1-DEC29.json','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a'),
'taper':('COPPER-ACTUAL-ROOT01-CENTER-PRESERVING-MATERIAL-TAPER-V2-DEC29.json','6601ecb98678ed68fb342a19941cde5bfc69ffda75991af6875c9a8c9f3bf091'),
'corner':('COPPER-ACTUAL-ROOT01-CORNER-MATERIAL-TRAVEL-V1-DEC29.json','aea3689ef882d75b29be68f48205878b1b04c3cc0f77d6dc879f34f21b93cd5d'),
'f18':('COPPER-ACTUAL-ROOT01-TWO-BRIDGE-ORIGINAL-ORIENTATION-LIMITED-TRAVEL-V4-DEC29.json','68c16f48ace935d3a9b4f26f7c9e819493124687148022e23e307acf03b30f26'),
'f28':('COPPER-ACTUAL-ROOT01-F28-NEIGHBOR-SUPPORT-PLANE-V1-DEC29.json','3d4e43a6e54446cbcac40a34d326c83e6104f53de41c1185b5e3566db6f3d96d'),
'strict':('COPPER-ACTUAL-ROOT01-F18-F28-ABSOLUTE-HALFDATE-CHRONOLOGY-V2-DEC29.json','b34b3042b8a97a0900b579860712cb0ce80ea5b7bceab6da1195b779da0f29b4'),
'continuous':('COPPER-ACTUAL-ROOT01-F18-F28-CONTINUOUS-CONTACT-RELATIVE-PRUNE-V1-DEC29.json','21f379d85ec607ae5c51171c9595f6ee062cf87fcc7c44466d1826f3e929c965')}
def pose(deck,t):return ((1-t)*deck[0]+t*deck[1]).astype('<f4')
def grade_fields(P,grade):
 # Common shared position material coordinate, with no root ID or
 # hard vertex-group boundary. Material weight merely darkens existing
 # mature bark nearby and never alters alpha, geometric exposure or scale.
 h=P[:,2].astype(float)-grade(P[:,0].astype(float),P[:,1].astype(float))
 t=np.clip((h+.002)/.014,0,1);w=1-t*t*(3-2*t)
 return np.column_stack((h,w)).astype('<f4')
def load(source):
 need(H(source)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','exact original local source')
 data={}
 for k,(p,h) in FILES.items():
  p=D/p;need(H(p)==h,'exact original qualified source receipt');data[k]=json.loads(p.read_text())
 need(all(not r['held'] for r in data['strict']['actualRows']),'all old scoped strict source rows qualified')
 with np.load(source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));out=[];root={}
 for f in (18,28):
  P=d[f'original_raw_f{f}'];Y=P.copy()
  for key in ('roots45','root0'):
   r=next(z for z in data[key]['actualRows'] if z['actualFrame']==f);need(not r['held'],'qualified grade endpoint')
   for z in r['actualRootRecords']:
    I=np.asarray(z['actualRootOriginalIDs']);W=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4');Y[ix[I]]=W;root[z['actualRoot']]=I
  r=next(x for x in data['root01']['actualRows'] if x['actualFrame']==f);I=np.asarray(r['actualOriginalRoot01VertexIDs']);W=np.asarray(r['actualCorrectedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualCorrectedRoot01XYZSHA256'],'exact root01 prior physical source');Y[ix[I]]=W;root['root/01']=I[:816].reshape(-1,24)
  if f==18:
   r=next(x for x in data['taper']['actualRows'] if x['actualFrame']==18);I=np.concatenate([z['actualOriginalRingIDs'] for z in r['actualMaterialRingRecords']]);W=np.asarray(r['actualChangedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedRoot01XYZSHA256'],'exact taper');Y[ix[I]]=W
   for k in ('corner','f18'):
    r=data[k];I=np.asarray(r['actualChangedOriginalSourceIDs']);W=np.asarray(r['actualChangedWorldXYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedXYZSHA256'],'exact corner source');Y[ix[I]]=W
  else:
   r=data['f28'];I=np.asarray(r['actualChangedOriginalSourceIDs']);W=np.asarray(r['actualChangedWorldXYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedXYZSHA256'],'exact neighbor-plane f28 source');Y[ix[I]]=W
  need(not r['held'] and np.array_equal(P[ix[d['original_aperture_vertex_ids']]],Y[ix[d['original_aperture_vertex_ids']]]),'exact original shared stem aperture source')
  out.append(Y)
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact original triangulated grade source')
 fn=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in fn.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('exact_terrain_grid','ActualPolarGround')],type_ignores=[]),str(G),'exec'),ns);v,ff,rr=ns['exact_terrain_grid']();grade=ns['ActualPolarGround'](v,ff,rr)
 return ids,ix,out,root,grade
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists(),'fresh material source result');ids,ix,deck,roots,grade=load(a.source);rows=[];keys=[]
 for f in np.arange(18.,28.5,.5):
  W=pose(deck,(f-18)/10);M=grade_fields(W,grade);need(np.isfinite(M).all() and M[:,1].min()>=0 and M[:,1].max()<=1,'finite source material fields')
  r=[]
  for k,I in roots.items():
   s=M[ix[I]];need(s[-1,:,0].max()<0 and s[-1,:,1].min()>0,'actual original buried root cap remains physically buried')
   r.append({'root':k,'aboveGradeVertices':int(np.count_nonzero(s[:,:,0]>0)),'atOrBelowGradeVertices':int(np.count_nonzero(s[:,:,0]<=0)),'maxHeightM':float(s[:,:,0].max()),'capMaxHeightM':float(s[-1,:,0].max()),'rootMeanWetness':float(s[:,:,1].mean())})
  rows.append({'frame':float(f),'actualWorldPoseSHA256':F(W,'<f4'),'actualGradeMaterialSHA256':F(M,'<f4'),'roots':r})
  if f in (18,28):keys.append({'frame':int(f),'actualFields':M.tolist()})
 out={'kind':'Actual same qualified Copper four-root source and original terrain, source-only continuous grade-relative bark material coordinate. Material artist parameters not measured properties; no root geometry or original material clock change.','actualOriginalSourceSHA256':H(a.source),'actualRootProofPins':{k:h for k,(p,h) in FILES.items()},'actualOriginalIDs':ids.tolist(),'actualEndpointMaterialKeys':keys,'actualHalfdateSourceRecords':rows,'materialFields':['signedRelativeGradeM','gradeContactWetness'],'materialBandM':[-.002,.012],'actualNoAlphaOrGeometryChange':True,'actualOtherRootsAndNativeRemainHeld':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),len(ids))
if __name__=='__main__':main()
