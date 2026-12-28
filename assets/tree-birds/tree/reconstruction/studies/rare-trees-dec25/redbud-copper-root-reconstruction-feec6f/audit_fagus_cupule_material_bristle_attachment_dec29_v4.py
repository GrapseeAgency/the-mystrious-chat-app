#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from fagus_cupule_material_bristle_attachment_dec29_v1 import attachment as v1
from fagus_cupule_material_bristle_attachment_dec29_v2 import attachment,checks
from fagus_cupule_material_bristle_attachment_dec29_v3 import solve
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
 base=HERE/'FAGUS-CUPULE-MATERIAL-BRISTLE-ATTACHMENT-V2-DEC29.json';assert H(base)=='d6c0f5136eae152b913828611a54cfe057b1f70369814aa66069bb3939a61900' and not a.out.exists()
 q=json.loads(base.read_text());held={v[1] for v in q['heldBristles'] if v[0]==0};assert len(held)==7 and {tuple(v) for v in q['heldBristles']}=={(j,k) for j in range(4) for k in held}
 # All four source valves are rigid rotational variants, preserve exact
 # per-valve geometry and validate full analytic expressions independently.
 stations,search=solve(held)
 if stations is None:
  a.out.write_text(json.dumps({'kind':'No finite physically compatible rooted bristle assignment from original projected material edges','priorHeldReceiptSHA256':H(base),'actualSearch':search,'held':True},sort_keys=True,indent=2)+'\n');print('FAGUS_CUPULE_BRISTLE_V4_NO_ASSIGNMENT',H(a.out));return
 rows=[];fault=[];oldpeers=[];newpeers=[]
 for j in range(4):
  CC=[];OO=[];oldC=[];oldO=[]
  for i in range(35):
   C,O,r=attachment(j,i,held,stations);C=np.asarray(C);O=np.asarray(O);x,y,_=v1(j,i);x=np.asarray(x);y=np.asarray(y)
   if i not in held:assert np.array_equal(C,x) and np.array_equal(O,y)
   tests=checks(j,C,O,r);assert len(tests)==4
   if not all(v[0]>0 and v[1]>0 for v in tests):fault.append([j,i])
   L=r['originalLengthM'];w=r['baseInsetAlongAxisM']/L;err=max(np.linalg.norm(C[0]+w*(C[1]-C[0])-r['anchorClosed']),np.linalg.norm(O[0]+w*(O[1]-O[0])-r['anchorOpen']))
   assert err<1e-14 and abs(np.linalg.norm(C[1]-C[0])-L)<1e-15 and abs(np.linalg.norm(O[1]-O[0])-L)<1e-15
   rows.append({'valve':j,'bristle':i,'priorHeld':i in held,'materialEdge':[r['row'],r['edge'],r['fraction']],'analyticMinimumRadialM3':min(v[0] for v in tests),'analyticMinimumAxisM3':min(v[1] for v in tests),'anchorErrorM':float(err),'oldBaseToTrueAnchorClosedM':r['originalClosedBaseToNewAnchorM'],'oldBaseToTrueAnchorOpenM':r['originalOpenBaseToNewAnchorM']})
   CC.append(C[0]);OO.append(O[0]);oldC.append(x[0]);oldO.append(y[0])
  # Exact continuous moving root-center sphere proximity only, purely
  # diagnostic before true tube wall/peer clearance. Same original .74mm root radius.
  def pairs(P,Q):
   P=np.asarray(P);Q=np.asarray(Q);out=[]
   for i in range(35):
    for k in range(i):
     u=P[i]-P[k];v=Q[i]-Q[k]-u;t=float(np.clip(-(u@v)/(v@v),0,1)) if v@v>0 else 0.
     d=float(np.linalg.norm(u+t*v))
     if d<2*.00074:out.append([j,k,i,d])
   return out
  oldpeers.extend(pairs(oldC,oldO));newpeers.extend(pairs(CC,OO))
 oldids={tuple(v[:3]) for v in oldpeers};newids={tuple(v[:3]) for v in newpeers}
 report={'kind':'Original held 28 Fagus bristles nearest true compatible material station, unchanged other112; analytical both adjacent fans, full shape interval, not native','priorHeldReceiptSHA256':H(base),'actualHeldBristleIndicesPerValve':sorted(held),'originalSourceMaterialStations':{str(k):list(v) for k,v in stations.items()},'actualRows':rows,'actualSearch':search,'actualContinuousOutwardHoldRows':fault,'oldRootCenterProximityRows':oldpeers,'newRootCenterProximityRows':newpeers,'introducedRootCenterProximityRows':[v for v in newpeers if tuple(v[:3]) not in oldids],'wholeTubeClearancePending':True,'held':bool(fault or newids-oldids),'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_CUPULE_BRISTLE_V4',H(a.out),len(fault),len(oldids),len(newids),len(newids-oldids))
if __name__=='__main__':main()
