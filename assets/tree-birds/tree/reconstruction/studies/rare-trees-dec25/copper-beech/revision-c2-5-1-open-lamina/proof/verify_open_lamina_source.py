#!/usr/bin/env python3
"""Exact old/new real donor surface, timing and guard closure checks, no bpy/native."""
from pathlib import Path
import ast,json,hashlib,sys,math,random,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];R=D.parents[1];bee=D.parent.name=='copper-beech';P=D.parent/('revision-c2-5-staged-blade-shedding' if bee else 'revision-c3-5-fruit-node-continuity')
B=R/'copper-beech/revision-c2-5-staged-blade-shedding'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def F(o):return hashlib.sha256(json.dumps(o,separators=(',',':')).encode()).hexdigest()
def need(q,m):
 if not q:raise ValueError(m)
m=P/('SOURCE-CHECKPOINT-C2-5.json' if bee else 'SOURCE-CHECKPOINT-C3-5.json')
need(H(m)==('dbfde4efa828babfb329e1caaf62e387236fe2c017d8843fc8741d90d9d9fa31' if bee else '9d8c12e0c14a9c3557b5491c871e0df10dd3bb46eebe1de8b522bb113fbb9db8'),'exact parent source manifest')
need(all(H(P/n)==x['sha256'] for n,x in J(m)['files'].items()),'all parent files immutable')
for p in (P/'src').glob('*.py'):
 if p.name not in ('build_species.py','bounded_native_entry.py','probe_species.py','species_anatomy.py'):need(H(p)==H(D/'src'/p.name),'no unrelated prior source geometry or clock change')
pins=J(D/'EXECUTION-PINS.json');need(all(H(D/n)==x for n,x in pins.items()),'exact new execution closure')
for p in (D/'src').glob('*.py'):ast.parse(p.read_text(),filename=p.name)
old=ast.parse((P/'src/species_anatomy.py').read_text());new=ast.parse((D/'src/species_anatomy.py').read_text())
def functions(a):return {v.name:ast.dump(v,include_attributes=False) for v in a.body if isinstance(v,ast.FunctionDef)}
o,n=functions(old),functions(new);need(set(n)==set(o)|{'assign_leaf_fold'} and all(o[k]==n[k] for k in o if k!='leaf'),'all old anatomy/material/fruit/flower and apex functions unchanged; only leaf() schedule')
p=D/'proof/ACTUAL-LEAF-FOLD-SOURCE-AUDIT.json';need(H(p)=='9220687060c93fef03b0624cf0d0a6a596cdd5ab4f8e70cb1c47f3035eb9ec29','exact actual geometry & old image audit')
audit=J(p);proof=next(x for x in audit['species'] if x['species']==D.parent.name)
sys.path.insert(0,str(B/'src'));import spray_shedding as S
h=B/'proof/verify_staged_blade_shedding.py';need(H(h)==J(B/'SOURCE-CHECKPOINT-C2-5.json')['files'][h.relative_to(B).as_posix()]['sha256'],'exact prior source vector mesh harness')
ast0=ast.parse(h.read_text());nodes=[x for x in ast0.body if (isinstance(x,ast.ClassDef) and x.name in ('V','Mesh')) or (isinstance(x,ast.FunctionDef) and x.name=='snippets')]
ctx={'math':math,'random':random,'ast':ast,'S':S,'need':need};exec(compile(ast.Module(body=nodes,type_ignores=[]),'exact preserved source extraction','exec'),ctx)
O=ctx['snippets'](P);N=ctx['snippets'](D)
spec=importlib.util.spec_from_file_location('new_leaf_fold',D/'src/leaf_fold_clock.py');L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
N['assign_leaf_fold']=lambda key,bee,g,kind:N['assign_key'](key,L.leaf_fold_keys(bee,g,kind))
def geometry(q):return (q.p.v,q.p.alt,q.p.cols,q.p.faces,q.p.m,q.materials,q.shape)
def plateau(keys,f):
 before=[v for k,v in keys if k<=f];after=[v for k,v in keys if k>=f]
 if not after:return before[-1]
 if not before:return after[0]
 need(before[-1]==after[0],'expected verified flat segment at exact witness frame')
 return before[-1]
r=[]
for g in range(4):
 kind='spray' if bee else 'single';a=[];b=[]
 if bee:O['leaf'](None,'same exact tissue',bee,g,'same',kind,a);N['leaf'](None,'same exact tissue',bee,g,'same',kind,b)
 else:a=[O['leaf'](None,'same exact tissue',bee,g,'same',kind)];b=[N['leaf'](None,'same exact tissue',bee,g,'same',kind)]
 need(len(a)==len(b)==(6 if bee else 1),'same exact original full/retained donors')
 for i,(x,y) in enumerate(zip(a,b)):
  need(geometry(x)==geometry(y),'actual old/new basis, alt, face, tint, materials exact')
  need(tuple(y.keys)==L.leaf_fold_keys(bee,g,kind),'actual source called corrected key schedule')
  need(plateau(x.keys,470)==1. and plateau(y.keys,470)==0. and plateau(x.keys,651)==plateau(y.keys,651)==.65,'actual real mature basis opened, late held donor shape preserved')
  need(all(u<v for (u,_),(v,_) in zip(y.keys,y.keys[1:])) and all(0<=q<=1 for _,q in y.keys),'valid bounded native shape range')
  r.append({'cohort':g,'retainedDonorOrdinal':i,'geometrySourceSHA256':F(geometry(y)),'nativeSourceBasisAltColorsTopologyExactlyUnchanged':True,'oldKeys':x.keys,'newKeys':y.keys,'oldF470':1.,'newF470':0.,'oldAndNewWinterF651':.65})
 if bee:
  x=O['leaf'](None,'single detachment',True,g,'same','single');y=N['leaf'](None,'single detachment',True,g,'same','single')
  need(geometry(x)==geometry(y) and plateau(x.keys,651)==plateau(y.keys,651)==.65,'same individual fallen source blade, old late state retained')
for kind in (('nursery','nursery spray') if bee else ('nursery',)):
 x=O['leaf'](None,'same juvenile',bee,1,'same',kind);y=N['leaf'](None,'same juvenile',bee,1,'same',kind)
 need(geometry(x)==geometry(y) and tuple(y.keys)==L.leaf_fold_keys(bee,1,kind),'same real juvenile model and current trajectory')
 need(plateau(y.keys,51)==0. and plateau(y.keys,245)==0. and plateau(x.keys,282)==plateau(y.keys,282)==1.,'fully open actual prior living juvenile stages; exact prior late root/litter donor shape f282')
 r.append({'nurseryKind':kind,'geometrySourceSHA256':F(geometry(y)),'originalNativeSourceBasisAltColorsTopologyExactlyUnchanged':True,'oldKeys':x.keys,'newKeys':y.keys,'newF51F245':0.,'oldAndNewF282':1.})
rows={'Copper':{'actualAdultSprayBirthMedianPercentileF':[355.6,355.4,355.5,355.7],'actualAdultFullUpperQuartileF':[381.8,381.9,381.8,381.9],'actualYoungAttachedF245':8768,'actualYoungAttachedReleasedF267':[3519,3437],'actualYoungAttachedReleasedF282':[0,3889]},'Redbud':{'actualAdultLeafBirthMedianPercentileF':[390.9,402.2,411.4,415.5],'actualAdultFullUpperQuartileF':[424.4,431.4,437.2,440.8],'actualYoungAttachedF245':5567,'actualYoungAttachedReleasedF267':[705,5274],'actualYoungAttachedReleasedF282':[0,5968]}}['Copper' if bee else 'Redbud']
report={'kind':'Exact old/current actual source mesh & new relative fold-key correction. No bpy or native output.','sourceParentSHA256':H(m),'oldActualSourceFoldAuditSHA256':H(p),'newExecutionClosureSHA256':H(D/'EXECUTION-PINS.json'),'currentExactPreviousAllWoodAndOrganRosterSourceUnchanged':True,'oldActualFullyFoldedMatureChordRatio':.51,'newMatureF470RelativeShapeWeight':0.0,'sameExactEarlierF282LitterAndF651WinterDonorShape':True,'actualEarlierSourceOrganTimingSurvey':rows,'allSourceCurrentDonorGeometryKeyComparisons':r,'sourceGeometryAndMaterialsUnchanged':True,'RNAReviewPrimarySources':['https://docs.blender.org/manual/en/4.3/animation/shape_keys/introduction.html','https://docs.blender.org/api/4.3/bpy.types.Key.html','https://docs.blender.org/api/4.3/bpy.types.Keyframe.html','https://docs.blender.org/api/4.3/bpy_types_enum_items/keyframe_handle_type_items.html','https://github.com/blender/blender/blob/v4.3.2/source/blender/nodes/geometry/nodes/node_geo_object_info.cc','https://github.com/blender/blender/blob/v4.3.2/source/blender/depsgraph/intern/depsgraph_query_iter.cc','https://github.com/blender/blender/blob/v4.3.2/source/blender/nodes/geometry/nodes/node_geo_input_scene_time.cc'],'limits':['Shared donor seasonal unfold clock is not individually keyed per leaf age.','Earlier optic images show stylization/sparsity, not causal per-pixel isolation of fold state.','No new native stock reopen, author, OIDN memory improvement or rendered quality proof.']}
out=D/'proof/OPEN-LAMINA-SOURCE-CHECK.json'
with out.open('x') as h:json.dump(report,h,indent=2,sort_keys=True);h.write('\n')
print(D.name,len(r),H(out))
