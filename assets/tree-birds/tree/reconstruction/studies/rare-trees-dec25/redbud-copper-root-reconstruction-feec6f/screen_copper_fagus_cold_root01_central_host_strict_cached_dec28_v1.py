#!/usr/bin/env python3
"""Exact original active stem, six primary root and sinker polygon IDs at
three early dates (f18, f27.5 prior worst, f28) from cached source rows.
No plant factory replay or new geometry generation. Reconstruct numerically
only the original face loops from pinned factory's original index layout,
six saved genuine aperture boundaries, and proven early biological clocks.
Every cached active changed-root triangle must match reconstructed ID and
vertex order exactly. Strict nonadjacent SAT on the full root01 versus all
actual active finite central-host triangles, unchanged prior predicate.
"""
from pathlib import Path
import argparse,ast,json,hashlib
import numpy as np
from copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4 import proximal_descent
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
HERE=Path(__file__).resolve().parent
def polygons(ap,ids):
 # Original source graph stem first; 93x64, then six 34x24 primary
 # roots (first row IDs proven by prior crossed source and exact cap IDs).
 # Six root apertures are original 22-edge rectangular patches in rings0-4.
 aps=np.asarray(ap,int).reshape(6,22);holes=set()
 for b in aps:
  az=int(b[0]%64);first=int(b[0]//64);num=int(np.count_nonzero(b//64==first));width=num-1;hi=int(np.max(b//64))
  need(first==0 and hi==4 and width==7,'actual six original root aperture cells')
  expected=[(az+j)%64 for j in range(width+1)]
  expected += [z*64+(az+width)%64 for z in range(1,hi+1)]
  expected += [hi*64+(az+j)%64 for j in range(width-1,-1,-1)]
  expected += [z*64+az for z in range(hi-1,0,-1)]
  need(np.array_equal(b,expected),'original aperture exact polygon boundary order')
  cells={(z,(az+j)%64) for z in range(first,hi) for j in range(width)}
  need(not cells&holes,'nonoverlapping original stem holes');holes|=cells
 out={}
 def emit(i,v):need(i not in out,'duplicate original face ID');out[i]=tuple(v)
 k=0
 for z in range(92):
  for j in range(64):
   if (z,j) in holes:continue
   emit(k,(z*64+j,z*64+(j+1)%64,(z+1)*64+(j+1)%64,(z+1)*64+j));k+=1
 emit(k,tuple(reversed(range(64))));k+=1;emit(k,tuple(range(92*64,93*64)));k+=1
 need(k==5722,'actual source stem next root face index')
 for ri in range(6):
  b=5952+816*ri;tr=212736+44*ri;need(k==5722+881*ri,'exact original root axis face offset')
  for z in range(33):
   for j in range(24):
    emit(k,(b+z*24+j,b+z*24+(j+1)%24,b+(z+1)*24+(j+1)%24,b+(z+1)*24+j));k+=1
  emit(k,tuple(range(b+33*24,b+34*24)));k+=1
  prev=aps[ri].tolist()
  for ring in (list(range(tr,tr+22)),list(range(tr+22,tr+44))):
   for j in range(22):emit(k,(prev[j],prev[(j+1)%22],ring[(j+1)%22],ring[j]));k+=1
   prev=ring
  c=list(range(b,b+24));i=j=0
  while i<22 or j<24:
   x0=(i+1)*24 if i<22 else 10**6;y0=(j+1)*22 if j<24 else 10**6
   if x0==y0:v=(prev[i%22],prev[(i+1)%22],c[(j+1)%24],c[j%24]);i+=1;j+=1
   elif x0<y0:v=(prev[i%22],prev[(i+1)%22],c[j%24]);i+=1
   else:v=(prev[i%22],c[(j+1)%24],c[j%24]);j+=1
   emit(k,v);k+=1
 # Source sinker is last original axis, 9x10, no welded aperture;
 # its 82 polygon IDs are therefore the final 82 original face rows.
 need(k==11008,'actual six primary root face closure')
 k=205257-82;b=212646
 for z in range(8):
  for j in range(10):
   emit(k,(b+z*10+j,b+z*10+(j+1)%10,b+(z+1)*10+(j+1)%10,b+(z+1)*10+j));k+=1
 emit(k,tuple(b+j for j in reversed(range(10))));k+=1
 emit(k,tuple(range(b+80,b+90)));k+=1
 need(k==205257,'actual original last sinker face')
 need(set(v for p in out.values() for v in p).issubset(set(ids.tolist())),'actual active source vertices available')
 return out
def triangles(poly,d):
 rows=[];identity=[]
 for k,c in poly.items():
  v=c if d==0 else c[1:]+c[:1]
  for j in range(1,len(v)-1):rows.append((v[0],v[j],v[j+1]));identity.append((k,j-1))
 return np.asarray(rows,int),identity
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists(),'new receipt')
 need(H(a.npz)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4' and H(a.prior)=='017ab68299d09ec831fc94da01bf067193e9ba9ae3663dea1363db42cdb9417d','exact original cached source')
 v4=HERE/'COPPER-COLD-ROOT01-PROXIMAL-DESCENT-ARCLENGTH-V4-DEC28.json';oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';B=HERE.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src'
 pins={v4:'7d640872949628b67a6bf0b2f2b0d1abe01d860c8b792fbda8925b9096302343',oldscan:'450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0',sat:'5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4',B/'cambial_wood.py':'dbfef2c55b099894153bebb5cfe76841e896520ecd16c6bb5749ec11d3970a2d',B/'plant_model.py':'cd436c7d069fe4904f4cbf76b64166db2062315f079d1ac4af9ad71f636d6c69'}
 for k,h in pins.items():need(H(k)==h,'exact source pin '+str(k))
 pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as r:
  ids=r['original_source_ids'];X0=r['original_raw_f18'];X1=r['original_raw_f28'];Y0=r['original_v2_f18'];Y1=r['original_v2_f28'];fans=r['original_fan_vertex_ids'];faceid=r['original_fan_face_ids'];start=r['original_fan_start'];end=r['original_fan_end'];ap=r['original_aperture_vertex_ids'];caps=r['original_cap_vertex_ids']
 prior=json.loads(a.prior.read_text());q4=json.loads(v4.read_text());Z0,_=proximal_descent(X0,Y0,ids);Z1,_=proximal_descent(X1,Y1,ids)
 need([F(Z0,'<f4'),F(Z1,'<f4')]==q4['actualEndpointGeometrySHA256'],'actual exact V4 cached shape')
 need(len(ids)==15986 and np.array_equal(caps,np.concatenate([np.arange(6744+816*i,6768+816*i) for i in range(6)])),'exact original cap source index roster')
 poly=polygons(ap,ids);ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids))
 # All six primary roots and central stem active at source1. Earliest
 # primary aerial branch seat .170 yields birth >=67 in pinned original
 # interpolation; buried lateral u=.28 earliest root child88 from prior
 # actual receipt, feeder later. Last sinker birth1. No omitted active
 # aerial/descendant face in this narrow early source period.
 proofOnly=ast.parse((B/'plant_model.py').read_text());spec=next(n for n in proofOnly.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SPECS' for t in n.targets));arms=ast.literal_eval(spec.value)['copper-beech']['arms'];need(min(v[0] for v in arms)==.17,'exact original earliest aerial seat')
 worst=min(prior['actualHeldOriginalSpan'],key=lambda r:min(t['normalDot'] for t in r['orientationFaults']))['frame'];need(worst==27.5,'actual prior worst held source frame')
 rootscope=set(range(6768,7584))|set(range(212780,212824));records=[];retained=0
 for d in (0,1):
  T,identity=triangles(poly,d);local=ix[T];need((local>=0).all(),'finite central host source')
  roster={(k,*v):i for i,((k,j),v) in enumerate(zip(identity,T.tolist()))}
  for f in (18.,worst,28.):
   # Cross-check EVERY cached active original changed triangle. Any
   # missing/extra ordering mismatch holds the derived source topology.
   active=(start[d]<=f)&(f<end[d]);known={(int(k),*map(int,v)) for k,v in zip(faceid[d,active],fans[d,active])}
   need(known.issubset(roster),'original active fan/face/vertex identity closure does not match cached source')
   retained+=len(known);t=float((f-18.)/10.);x=((1-t)*X0+t*X1).astype('<f4');y=((1-t)*Y0+t*Y1).astype('<f4');z=((1-t)*Z0+t*Z1).astype('<f4')
   need(np.array_equal(y[ix[caps]],z[ix[caps]]) and np.array_equal(y[ix[ap]],z[ix[ap]]),'V4 tips/apertures changed')
   loc=np.flatnonzero(np.isin(T,list(rootscope)).any(1))
   def scan(g):
    h,b=pairscan(local,np.ones(len(local),bool),loc,g,exact_sat)
    return {tuple(sorted((identity[i],identity[j]))) for i,j in h},int(b)
   old,b0=scan(x);v2,b1=scan(y);v4s,b2=scan(z);rows=lambda s:[[list(a),list(b)] for a,b in sorted(s)]
   rec={'frame':f,'fan':d,'actualOriginalActiveTriangles':len(T),'actualRoot01SelectedTriangles':len(loc),'actualPriorCachedTriangleRosterExact':len(known),'actualBroadphase':[b0,b1,b2],'originalContactCount':len(old),'v2ContactCount':len(v2),'v4ContactCount':len(v4s),'v2NewVersusOriginal':rows(v2-old),'v4NewVersusOriginal':rows(v4s-old),'v4NewVersusV2':rows(v4s-v2)}
   records.append(rec);print('COPPER_FINITE_STRICT',f,d,len(old),len(v2-old),len(v4s-old),flush=True)
 report={'kind':'Actual exact cached source root01/central-host early strict nonadjacent contact, original source finite active topology at three dates and both diagonal fans','pins':{str(k.relative_to(HERE.parent)):h for k,h in pins.items()},'priorReceiptSHA256':H(a.prior),'npzSHA256':H(a.npz),'actualActiveOriginalPolygons':len(poly),'actualCrossCheckedCachedFanRows':retained,'actualRecords':records,'actualLocalStrictIntroducedTotal':sum(len(r['v4NewVersusOriginal']) for r in records),'held':any(r['v4NewVersusOriginal'] for r in records),'wholeChronologyNotChecked':True,'nativeStarted':False,'visualAcceptance':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_STRICT_SOURCE_OUT',H(a.out),report['held'],flush=True)
if __name__=='__main__':main()
