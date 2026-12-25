#!/usr/bin/env python3
"""Evaluate the exact old/new source geometry in a plain tuple harness. No Blender import, no native evaluation."""
from pathlib import Path
from collections import Counter
import ast,hashlib,json,math,random,sys
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c2-4-seasonal-handoff'
def need(b,m):
 if not b:raise ValueError(m)
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
m=P/'SOURCE-CHECKPOINT-C2-4.json';need(H(m)=='fcf534f7790f9021c8b445ae8ee326f39f06e5712dec1ae34cc21fc6eea7e947','exact parent')
need(all(H(P/n)==v['sha256'] and (P/n).stat().st_size==v['bytes'] for n,v in J(m)['files'].items()),'exact parent files')
for p in (P/'src').glob('*.py'):
 if p.name not in ('bounded_native_entry.py','build_species.py','probe_species.py','species_anatomy.py'):
  need(H(p)==H(D/'src'/p.name),'unrelated old source changed '+p.name)
pins=J(D/'EXECUTION-PINS.json')
need(all(H(D/n)==v for n,v in pins.items()),'new execution closure')
for p in (D/'src').glob('*.py'):ast.parse(p.read_text(),filename=p.name)
sys.path.insert(0,str(D/'src'));import cambial_wood as C
import spray_shedding as S
# The real source calls the Blender Vector API for positions. All geometry
# below is computed by the source functions, with this small independent
# mathematical substitute for the used vector operations, and Soup.object
# intercepted just before the Blender datablock creation. This does NOT
# certify Blender normals, native evaluated node output or rendering.
class V:
 def __init__(self,a):self.a=tuple(float(x) for x in a)
 def __iter__(self):return iter(self.a)
 def __getitem__(self,i):return self.a[i]
 @property
 def z(self):return self.a[2]
 @property
 def length(self):return math.sqrt(sum(x*x for x in self))
 def __add__(self,b):return V(x+y for x,y in zip(self,b))
 def __sub__(self,b):return V(x-y for x,y in zip(self,b))
 def __mul__(self,v):return V(x*v for x in self)
 __rmul__=__mul__
 def cross(self,b):
  x,y,z=self.a;a,b,c=b;return V((y*c-z*b,z*a-x*c,x*b-y*a))
 def normalize(self):
  n=self.length;need(n>0,'zero vector');self.a=tuple(x/n for x in self)
 def normalized(self):
  v=V(self);v.normalize();return v
 def lerp(self,b,t):return V(x+(y-x)*t for x,y in zip(self,b))
class Mesh:
 def __init__(self,p,name):
  self.name=name;self.p=p;self.tags={};self.keys=None
 def __setitem__(self,k,v):self.tags[k]=v
def snippets(root):
 ns={'Vector':V,'random':random,'math':math,'pi':math.pi,'sin':math.sin,'cos':math.cos,'COUNTS':S.COUNTS,'live_blades':S.live_blades,'retained_mesh_indices':S.retained_mesh_indices}
 p=ast.parse((root/'src/botanical_primitives.py').read_text())
 n=[n for n in p.body if isinstance(n,ast.FunctionDef) and n.name=='lin']+[n for n in p.body if isinstance(n,ast.ClassDef) and n.name=='Soup']
 exec(compile(ast.Module(body=n,type_ignores=[]),'source primitives','exec'),ns)
 def object0(self,name,col,mats,shape=None):
  o=Mesh(self,name);o.materials=mats;o.shape=shape;return (o,o) if shape else o
 ns['Soup'].object=object0
 def assign(key,seq):key.keys=seq
 ns['assign_key']=assign
 s=ast.parse((root/'src/species_anatomy.py').read_text())
 n=[n for n in s.body if isinstance(n,ast.FunctionDef) and n.name in ('slightly','blade_into','leaf')]
 exec(compile(ast.Module(body=n,type_ignores=[]),'species source','exec'),ns)
 return ns
O=snippets(P);N=snippets(D)
def membership(p):
 return [tuple((p.v[i],p.alt[i],p.cols[i]) for i in q)+(p.m[j],) for j,q in enumerate(p.faces)]
def shaobj(obj):return hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()
meshproof=[]
for g in range(4):
 old=O['leaf'](None,'Original full',True,g,'same material','spray')
 vs=[];new=N['leaf'](None,'Exact full',True,g,'same material','spray',vs)
 need(new is vs[0] and len(vs)==6,'exact six reference variants')
 need((old.p.v,old.p.alt,old.p.cols,old.p.faces,old.p.m,old.keys,old.shape)==(new.p.v,new.p.alt,new.p.cols,new.p.faces,new.p.m,new.keys,new.shape),'full original source donor changed')
 oldf=membership(old.p);sets=[];rows=[]
 for count,alive,v in zip(S.COUNTS,S.live_blades(g),vs):
  ff=membership(v.p);need(v.keys==old.keys and v.shape==old.shape and v.materials==old.materials,'same real shape-key, pigmentation, full-size leaf geometry')
  need(len(alive)==count,'actual nested blade count')
  own=Counter(ff);need(not (own-Counter(oldf)),'extra, transformed, new or material-changed face')
  if sets:need(not (own-sets[-1]),'nonmonotonic retained geometry')
  sets.append(own)
  # Original source donor tube has 12 faces, each existing actual blade
  # contributes 48 lamina quads + 12 petiole faces. No different leaf mesh.
  need(len(ff)==12+count*60,'retained actual 10-blade source partition')
  rows.append({'count':count,'oldOriginalBladeIndices':alive,'points':len(v.p.v),'faces':len(ff),'exactSubsetSourceSHA256':shaobj(ff)})
 need(all(len(set(S.live_blades(g)[i])-set(S.live_blades(g)[i+1]))==S.COUNTS[i]-S.COUNTS[i+1] for i in range(5)),'actual masks nested')
 meshproof.append({'cohort':g,'originalFullGeometrySHA256':shaobj(oldf),'oldGeometryExactlyEqualsNewFull':True,'subsets':rows})
sp,a=C.grow_tree('copper-beech');groups=C.org('copper-beech',sp,a)
rr=[(q,C.phenology_spans(k,q)) for k,v in groups.items() if k.startswith('adult spray ') for q in v]
need(len(rr)==26955 and sum(map(len,groups.values()))==54505,'same old and leader actual source roster')
need(all(q['drop']>=C.MAX_FRAME for q,_ in rr),'only attached adult spray actors')
z=np.asarray([(q['birth'],q['end'],q['scale'],u,d) for q,(u,d) in rr],float);b,e,s,u,d=z.T
den=float((10*s*s).sum());rows=[]
for f in (347,385,470,520,560,574,583,590,600,615,626,651,671):
 on=C.smooth((f-b)/u);dm=C.smooth((e-f)/d);visible=(f>b-.01)&(f<e)
 area=dm*dm;n=np.array([S.COUNTS[S.stage_index(x)] for x in area]);n[~visible]=0
 prior=10*s*s*on*on*area*visible;new=n*s*s*on*on
 stage=Counter(n[visible]);retained=Counter(n[visible&(e==721)])
 selections=np.zeros(len(z),dtype=int)
 for i in range(len(S.COUNTS)):
  lo=(area>S.LOWERS[i]) if i<len(S.COUNTS)-1 else np.ones(len(z),bool)
  hi=~(area>S.LOWERS[i-1]) if i else np.ones(len(z),bool);active=visible&lo&hi
  selections+=active.astype(int);need(np.all(n[active]==S.COUNTS[i]),'threshold selection exact')
 need(np.all(selections==visible.astype(int)),'exactly one subset for each actual live spray')
 if f==470:
  need(np.all(n==10) and np.all(dm==1.) and np.all(on==1.),'original full summer geometry and transform')
 if f>=470:need(not any(k!=10 and v for k,v in retained.items()),'already retained end721 spray unchanged')
 part=(n>0)&(n<10);shrunk=visible&(dm<1.)&(on==1.)
 rows.append({'frame':f,'liveActors':int(visible.sum()),'oldUniformlyReducedClosedSprays':int(shrunk.sum()),'newPartialActualFullSizeBladeSprays':int(part.sum()),'liveDonorCounts':{str(k):int(v) for k,v in sorted(stage.items())},'originalLinearSizeMedianOfPartialActors':float(np.median((on*dm)[part])) if part.any() else None,'newLinearSizeMedianOfPartialActors':float(np.median(on[part])) if part.any() else None,'priorNormalizedAreaProxy':float(prior.sum()/den),'newNormalizedAreaProxy':float(new.sum()/den),'newMinusPriorAreaProxy':float((new.sum()-prior.sum())/den),'retainedOldEnd721Counts':{str(k):int(v) for k,v in sorted(retained.items())}})
need(any(x['newPartialActualFullSizeBladeSprays']>100 and x['newLinearSizeMedianOfPartialActors']>.99 and x['originalLinearSizeMedianOfPartialActors']<.9 for x in rows),'substantive actual autumn correction')
need(max(abs(x['newMinusPriorAreaProxy']) for x in rows)<.03,'canopy area proxy substantially retained')
doc={'kind':'Exact source geometry subset and old station temporal comparison, not Blender-native evaluation or pixels','parentSourceManifestSHA256':H(m),'newExecutionClosureSHA256':H(D/'EXECUTION-PINS.json'),'oldRosterSHA256':shaobj(groups),'oldFullAdultSprayExactSourceGeometryAndTransformsAtF470':True,'adultSprayStations':len(rr),'allOriginalAndNewLeaderStationsUnchanged':sum(map(len,groups.values())),'originalMarcescentEnd721Sprays':int((e==721).sum()),'oldIndependentFallingLeafStationsUnchanged':sum(len(v) for k,v in groups.items() if k.startswith('falling leaf ')),'newVariants':S.COUNTS,'exactDonorSourceComparisons':meshproof,'dates':rows,'limits':['Old independent falling-leaf representatives still do not correspond one-to-one to individual lost canopy blades.','Temporary fine green spray donor support remains until the same old actor exit; permanent woody graph remains exact.','No Blender process or revised optics; exact stock geometry nodes, instance matrices, leaf silhouettes and autumn motion remain to prove.','Previous Copper original full root OIDN failures remain held; no render-memory claim.']}
out=D/'proof/STAGED-BLADE-SHEDDING-SOURCE-CHECK.json'
with out.open('x') as fp:json.dump(doc,fp,indent=2,sort_keys=True);fp.write('\n')
print(json.dumps({'adultSprays':len(rr),'marcescent':int((e==721).sum()),'dates':rows,'proofSHA256':H(out)},default=float))
