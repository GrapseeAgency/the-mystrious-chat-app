#!/usr/bin/env python3
"""Read exact current authored donor meshes and relative-key schedule, no bpy/native."""
from pathlib import Path
import ast,json,hashlib,sys,math,random
import numpy as np
R=next(p for p in Path(__file__).resolve().parents if p.name=='rare-trees-dec25')
B=R/'copper-beech/revision-c2-5-staged-blade-shedding';A=R/'rising-sun-redbud/revision-c3-5-fruit-node-continuity'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise ValueError(m)
M={B:'dbfde4efa828babfb329e1caaf62e387236fe2c017d8843fc8741d90d9d9fa31',A:'9d8c12e0c14a9c3557b5491c871e0df10dd3bb46eebe1de8b522bb113fbb9db8'}
for d,h in M.items():
 m=d/('SOURCE-CHECKPOINT-C2-5.json' if d==B else 'SOURCE-CHECKPOINT-C3-5.json')
 need(H(m)==h and all(H(d/n)==v['sha256'] and (d/n).stat().st_size==v['bytes'] for n,v in J(m)['files'].items()),'exact current source manifest')
sys.path.insert(0,str(B/'src'));import spray_shedding as S
p=B/'proof/verify_staged_blade_shedding.py';need(H(p)==J(B/'SOURCE-CHECKPOINT-C2-5.json')['files'][p.relative_to(B).as_posix()]['sha256'],'exact preserved source geometry harness')
# Execute only actual lightweight mathematical vector/mesh extraction helpers,
# not the original proof program or Blender database operations.
old=ast.parse(p.read_text())
nodes=[n for n in old.body if (isinstance(n,ast.ClassDef) and n.name in ('V','Mesh')) or (isinstance(n,ast.FunctionDef) and n.name=='snippets')]
ns={'math':math,'random':random,'ast':ast,'S':S,'need':need};exec(compile(ast.Module(body=nodes,type_ignores=[]),'exact prior source mesh extraction','exec'),ns)
def area(x,nx,ny):
 s=np.asarray(x,float).reshape(nx,ny,3);a=s[:-1,:-1];b=s[:-1,1:];c=s[1:,1:];d=s[1:,:-1]
 return .5*float(np.linalg.norm(np.cross(b-a,c-a),axis=-1).sum()+np.linalg.norm(np.cross(c-a,d-a),axis=-1).sum())
def grids_for(o,bee,kind):
 x=np.asarray(o.p.v);y=np.asarray(o.p.alt)
 if bee and kind=='spray':
  return [(x[15+i*78:15+i*78+63],y[15+i*78:15+i*78+63],9,7) for i in range(10)]
 return [(x[:176],y[:176],16,11)]
def palette(root,bee,g,nursery=False):
 d=ast.parse((root/'src/species_anatomy.py').read_text());f=next(x for x in d.body if isinstance(x,ast.FunctionDef) and x.name=='leaf_shader')
 # Actual source assignments before any Blender calls.
 body=f.body[:2];n={'bee':bee,'g':g,'nursery':nursery}
 exec(compile(ast.Module(body=body,type_ignores=[]),'source palette only','exec'),n);return n['stops']
out=[]
for root in (A,B):
 bee=root==B;mesh=ns['snippets'](root);adult=[]
 for g in range(4):
  o=mesh['leaf'](None,'whole donor',bee,g,'same material','spray' if bee else 'single')
  keys=list(o.keys);need(dict(keys)[593]==1. and dict(keys)[644]==.65 and keys[-3][1]==1.,'actual inherited fold maximum through maturity')
  widths=[];ratios=[];areas=[]
  for x,y,nx,ny in grids_for(o,bee,'spray' if bee else 'single'):
   i=(nx//2)*ny;j=i+ny-1
   b=float(np.linalg.norm(x[j]-x[i]));c=float(np.linalg.norm(y[j]-y[i]));widths.append((b,c))
   ratios.append(c/b);areas.append((area(x,nx,ny),area(y,nx,ny)))
  need(all(abs(v-.51)<1e-11 for v in ratios),'actual opposite blade margin source folded chord width exactly .51 of basis')
  adult.append({'donor':g,'basisIsOpen':True,'alternateIsFolded':True,'actualShapeKeys':keys,'actualMatureF470ShapeValue':1.,'sourceBladeCount':len(widths),'basisOpenMiddleChordWidthMM':[1000*x for x,y in widths],'actualMatureFoldedMiddleChordWidthMM':[1000*y for x,y in widths],'actualFoldedChordsToBasisRatio':ratios,'nativeSourceFoldedSurfaceAreaToBasisRatio':[y/x for x,y in areas],'sourceSeasonalPigmentKeys':palette(root,bee,g)})
 o=mesh['leaf'](None,'nursery donor',bee,1,'same material','nursery');need(dict(o.keys)[30]==1 and dict(o.keys)[278]==1,'actual nursery also fully folded')
 x,y,nx,ny=grids_for(o,bee,'nursery')[0];i=nx//2*ny;j=i+ny-1;basis=float(np.linalg.norm(x[j]-x[i]));fold=float(np.linalg.norm(y[j]-y[i]))
 out.append({'species':root.parent.name,'sourceManifestSHA256':M[root],'sourceGeometryFromActualLeafFunction':True,'adultDonors':adult,'juvenileDonor':{'actualShapeKeys':o.keys,'trueMiddleChordBasisWidthMM':1000*basis,'foldedMiddleChordWidthMM':1000*fold,'sourcePigmentKeys':palette(root,bee,1,True)},'nativeOpticsNotCausallyAttributed':True})
imgs=[B.parent/'revision-b2/scout-b2/Copper-Beech-Crown-Continuity-B2.portable.f0470.whole.png',A.parent/'revision-b2/film-21s-b2/frames/native-0234.png',A.parent/'revision-c3-1-2-seated-growth/proof-native-c312/Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth.compact.f0282.root.png']
sources=[{'label':'Copper B2 actual mature f470 portrait','visual':'Sparse small reddish-burgundy wisps rather than broad coherent blade silhouettes.'},{'label':'Redbud B2 actual mature f470 film sample234','visual':'Small narrow, pointed and golden-green patches rather than the full broad-heart shape at this scale.'},{'label':'Redbud C312 actual root f282','visual':'Earlier many cupped brown leaves clutter and obscure the basal root plate; later C3.3 source specifically improves the flight/grade; preserve the old f282 donor shape in a corrective patch.'}]
for p,s in zip(imgs,sources):
 s['actualExistingPNG_SHA256']=H(p)
report={'kind':'Pure source relative shape-key direction and actual blade geometry audit, no native execution','species':out,'actualOlderVisualWitnesses':sources,'sourceFruitPhase':{'redbud':'Existing green phase .82 f400, .72 f450, .52 f478, 0 f522 then original brown tint; no inverted progression in preserved C3.5 fruit donor.','copper':'Existing four-valved source husk valve schedule f536:0, f561:.20, f581:.96, f626:1; verify actual old topology/valve and pigment on future reopen, no change here.'},'conclusion':'Basis uses fold argument 1.0, Alternate uses .51. Blender relative shape-key value 1 is alternate, not full open. Current fully-grown donor retains only 51% middle width, even though row scale reaches 1. Earlier juveniles also reach alternate at f30. Source evidence supports a focused leaf fold timing correction without enlarging true geometry, moving old seats or changing material/color.'}
with (Path(__file__).resolve().parent/'ACTUAL-LEAF-FOLD-SOURCE-AUDIT.json').open('x') as h:json.dump(report,h,indent=2,sort_keys=True);h.write('\n')
for r in out:
 a=r['adultDonors'];rr=[v for q in a for v in q['nativeSourceFoldedSurfaceAreaToBasisRatio']];print(r['species'],'old full width',a[0]['basisOpenMiddleChordWidthMM'][:2],'old folded width',a[0]['actualMatureFoldedMiddleChordWidthMM'][:2],'surface ratios',min(rr),max(rr),'juvenile',r['juvenileDonor']['trueMiddleChordBasisWidthMM'],r['juvenileDonor']['foldedMiddleChordWidthMM'])
print(H(Path(__file__).resolve().parent/'ACTUAL-LEAF-FOLD-SOURCE-AUDIT.json'))
