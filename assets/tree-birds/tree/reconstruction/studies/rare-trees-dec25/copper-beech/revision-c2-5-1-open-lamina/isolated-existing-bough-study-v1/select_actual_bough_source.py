#!/usr/bin/env python3
"""Pure source selection of one actual existing branch subtree for isolated native study."""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib,json,sys,math
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
I=lambda x:hashlib.sha256(np.asarray(x,dtype='<i4').tobytes()).hexdigest()
def need(b,m):
 if not b:raise ValueError(m)
m=D/'SOURCE-CHECKPOINT-C2-5-1.json';need(H(m)=='3f3b7df32ae857cea3858225edc912156bc37f37695f27ff1ca22f77d9cdaf2e' and all(H(D/n)==v['sha256'] for n,v in J(m)['files'].items()),'exact current source all files')
stem='Copper-Beech-Cambial-Rootplate-C2-5-1-Open-Lamina';stock=D/'proof-native-seasonal'/(stem+'.compact.inspect.json');binding=D/'native-open-lamina-readiness-v3/NATIVE-REOPEN-PINS.json'
need(H(stock)=='ced6dcd6f53f68165a09772879a8b8f7d0b3384aa3f13e3daf898b9e8f420b9e' and H(binding)=='92c83a1822c4cfac45173fbaa789b16b648256efdda3e047b1d07305e8b3dcd3','exact actual current stock and binding')
s=J(stock);need(s['sourceSHA256']=='1858eb36be8ba20019ec936afd24c0f2cfbf7fc221187dedf4003821fbca4a18' and not s['actualRendered'] and s['sourceUnchanged'],'actual existing current native stock not whole imagery')
failed=D/'proof-native-seasonal'/(stem+'.compact.f0470.whole.log');need(H(failed)=='3d999d177ab0e55a6a465a05aa40b0ce0f3f66525946716b20fa0291d030cba1' and not (D/'proof-native-seasonal'/(stem+'.compact.f0470.whole.png')).exists(),'preserve actual held whole failure')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from fast_exact_author import AttachmentBatch
sp,a=C.grow_tree('copper-beech');g=C.org('copper-beech',sp,a);ordinals={k:i for i,k in enumerate(a)};children=defaultdict(list)
for k,v in a.items():
 if v['host'] is not None:children[v['host']].append(k)
def subtree(k):
 out=[k]
 for ch in children[k]:out.extend(subtree(ch))
 return out
groups={k:v for k,v in g.items() if k.startswith('adult spray ')}
need(sum(map(len,groups.values()))==26955 and len(groups)==4,'actual unchanged original adult mature source roster')
counts=Counter(q['owner'] for rr in groups.values() for q in rr)
# The existing arm/02 is a lower/mid front-facing source scaffold.
# Select one genuine secondary branch rooted to this exact real scaffold,
# never selecting disconnected arbitrary rows to fabricate a plant.
cand=[]
for k in children['arm/02']:
 if a[k]['root'] or a[k]['level']!=2:continue
 keys=subtree(k);n=sum(counts[h] for h in keys);cand.append((abs(n-525),n,k,keys))
candidate=[v for v in cand if 250<=v[1]<=900];need(candidate,'bounded existing source bough with adequate genuine mature sprays')
_,count,k,keys=min(candidate);allowed=set(keys);ids=sorted(ordinals[x] for x in keys)
st=C.roots_at(a,282);rows={};xy=[]
for name,rr in groups.items():
 idx=[i for i,q in enumerate(rr) if q['owner'] in allowed]
 chosen=[rr[i] for i in idx];need(idx and all(q['drop']>=C.MAX_FRAME and q['birth']<470<q['end'] for q in chosen),'actual source mature active subset')
 pts=AttachmentBatch(a,chosen).coords(st).astype(np.float32);xy.extend((p,name,i) for p,i in zip(pts,idx))
 rows[name]={'actualSourceSelectedRows':len(idx),'selectedOriginalRowIndicesSHA256':I(idx),'selectedActualOldNativeStoragePointSHA256':F(pts),'oldAllRowCount':len(rr)}
need(sum(x['actualSourceSelectedRows'] for x in rows.values())==count,'actual count matches complete physical subtree')
root=np.asarray(C.absolute_point(a,k,0.,282),float);pos=np.asarray([v[0] for v in xy],float);dist=np.linalg.norm(pos-root,axis=1)
j=int(dist.argmin());p1=pos[j];closest=xy[j];tangent=C.tangents(a[k]['path'],.13);side=np.cross(tangent,(0.,0.,1.));side=side/np.linalg.norm(side)
if side[1]>0:side=-side
dir0=side+np.asarray((0.,0.,.16));dir0=dir0/np.linalg.norm(dir0);forward=-dir0;right=np.cross(forward,(0.,0.,1.));right=right/np.linalg.norm(right);up=np.cross(right,forward);up=up/np.linalg.norm(up)
# Fit actual bough collar and nearest existing native source seat plus
# a conservative ordinary spray envelope, not a fake camera fit label.
aim=(root+p1)*.5
box=np.array([root+v for v in ((-.14,0,0),(.14,0,0),(0,-.14,0),(0,.14,0),(0,0,-.14),(0,0,.14))]+[p1+v for v in ((-.38,0,0),(.38,0,0),(0,-.38,0),(0,.38,0),(0,0,-.38),(0,0,.38))])
lens=48.;sensor=24.;vf=sensor/(2*lens);hf=vf*(360./640);distance=2.2
while distance<=12.:
 eye=aim+dir0*distance;v=box-eye;z=v@forward;ndc=np.column_stack((.5+.5*(v@right)/(z*hf),.5+.5*(v@up)/(z*vf)))
 if z.min()>0 and ndc.min()>.10 and ndc.max()<.90:break
 distance*=1.08
else:raise ValueError('bounded source close detail camera fit')
doc={'kind':'Isolated actual existing bough native study proposal only, different from failed whole image','sourceManifestSHA256':H(m),'actualLocalCompactSHA256':s['sourceSHA256'],'actualIndependentStockSHA256':H(stock),'actualBindingSHA256':H(binding),'originalFailedWholePrivateLogSHA256':H(failed),'sourceFrame':470,'actualSourceSelectedBough':k,'actualParentBough':a[k]['host'],'actualSourceBranchHostSeat':a[k]['seat'],'sourceWholeAdultSprayPoints':26955,'sourceSelectedSprayPoints':count,'sourceOmittedOutsideBoughSprayPoints':26955-count,'sourceSelectedRealMatureBlades':10*count,'sourceSubtreeActualAxisCount':len(keys),'sourcePhysicalSubtreeAxes':keys,'sourceActualSupportOrdinals':ids,'sourceActualSupportOrdinalsSHA256':I(ids),'groups':rows,'sourceRootJunctionWorldM':root.tolist(),'sourceNearestRealMatureSprayPointWorldM':p1.tolist(),'sourceNearestMatureSprayGroup':closest[1],'sourceNearestMatureSprayRow':closest[2],'sourceNearestSprayDistanceFromJunctionM':float(dist[j]),'temporaryDistinctPhysicalCamera':{'aimM':aim.tolist(),'eyeM':eye.tolist(),'lensMM':lens,'sensorHeightMM':sensor,'cameraDistanceM':distance,'sourceProofEnvelopeNDC':ndc.tolist(),'notOriginalWholeCameraOrEquivalentPixels':True},'candidateSourceAlternativeCounts':[{'bough':x[2],'actualSprayPoints':x[1]} for x in sorted(cand)],'limitations':['Deliberately isolate actual one physical bough subtree native mature leaf points only; all actual retained donor geometry, scale, wind and per-point positions preserved. Full wood and existing garden still present; nonselected other mature leaves hidden in temporary in-memory copy, lighting and visibility differ.','Not a whole-tree image or same-camera crop. Current actual whole f470 failure retained. Actual native study and OIDN success not yet performed or guaranteed.']}
out=Q/'EXACT-BOUGH-SOURCE-SELECTION.json'
with out.open('x') as h:json.dump(doc,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps({k:doc[k] for k in ('actualSourceSelectedBough','actualParentBough','sourceSelectedSprayPoints','sourceOmittedOutsideBoughSprayPoints','sourceSubtreeActualAxisCount','sourceNearestSprayDistanceFromJunctionM','temporaryDistinctPhysicalCamera')},sort_keys=True));print(H(out))
