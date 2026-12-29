"""Actual original C2.9 Copper juvenile root-host next f28/f38 source extraction only, root-owned serial guard. Exact previous f28 raw and V2 endpoint rechecked. Original source root IDs, complete local face identities and clocks, actual grade; no corrected f38 material or native claim."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent
PINS={'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py':'8c4d24614ba1596357d50988b55ff08c8906cc40c98467d1064c977a81514b60','copper_fagus_juvenile_root_descent_reconstruction_dec28_v1.py':'ffcb729f259e52c571af6e077a853664908df0cc55dc2daaa6535451bb712fd4','copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2.py':'4ed31f0482bab7e1eb4dfb83b2c99884048c0669b3350396477b0f04ffb2d0b3','copper_fagus_cold_root_only_original_index_kernel_dec28_v1.py':'5de66475a2ab75dd376a20276a1455ff15f8c702b5164428623e3e3c9243a4b5','COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json':'83fe61089ad27d4b6bbc464c411f30adb137f77810977b8985067a6be7eb50f5','COPPER-ACTUAL-ROOT01-F18-F28-CONTINUOUS-CONTACT-RELATIVE-PRUNE-V1-DEC29.json':'21f379d85ec607ae5c51171c9595f6ee062cf87fcc7c44466d1826f3e929c965','COPPER-ACTUAL-ROOT00-04-05-CONTINUOUS-CONTACT-RELATIVE-PRUNE-V3-DEC29.json':'06f496960e262441c3ce1bb6d84bcc0e42f00be9a374136284dcf0e9a34e3e96'}
def main():
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('out',type=Path);p.add_argument('--permit',required=True);a=p.parse_args();bundle=a.out.with_suffix('.npz')
 need(a.permit=='ROOT_COORDINATED_COPPER_F28_F38_COMPACT_SOURCE_ONLY' and H(a.old)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4' and a.out.is_absolute() and not a.out.exists() and not bundle.exists(),'one root-coordinated new actual compact root source')
 for k,h in PINS.items():need(H(D/k)==h,'exact saved source pin '+k)
 manifest=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(manifest)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','exact original model pin manifest')
 for rel,h in json.loads(manifest.read_text())['copper-beech'].items():need(H(D.parent/rel)==h,'original model source '+rel)
 P=D/'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py';src=P.read_text();env={'__file__':str(P),'__name__':'source_setup'};exec(compile(src[:src.index('records=[];held=[]')],str(P),'exec'),env)
 cw,g,L,faces,meta,grade,roots=(env[k] for k in ('cw','g','L','faces','meta','grade','roots'))
 from copper_fagus_cold_root_only_original_index_kernel_dec28_v1 import prepare
 from copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2 import apply_weights
 from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import shaft_ids
 fn,sub,C,ids,remap=prepare(cw,g,L);need(L.vertex_count==221272 and len(faces)==205257,'exact source original full model topology')
 with np.load(a.old,allow_pickle=False) as z:old={k:z[k] for k in z.files}
 need(np.array_equal(ids,old['original_source_ids']),'exact previous compact original vertex roster')
 w=json.loads((D/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json').read_text())['actualStableWeights'];deck={};rows=[]
 capids={k:shaft_ids(L,k)[-1] for k in roots};aps={k:np.asarray(L.sockets[k]['boundary'],int) for k in roots}
 for f in (28,38):
  x=fn(f);y,moves=apply_weights(sub,C,x,grade,f,w)
  if f==28:need(np.array_equal(x,old['original_raw_f28']) and np.array_equal(y,old['original_v2_f28']),'literal original raw/V2 f28 anchor exact')
  need(np.array_equal(x[:,:2],y[:,:2]) and all(np.array_equal(x[remap[v]],y[remap[v]]) for v in aps.values()),'original source grade-only prior V2 reference')
  rootrows=[]
  for k in roots:
   I=shaft_ids(L,k);X=x[remap[I]].astype(float);Y=y[remap[I]].astype(float);q0=X[:,:,2]-grade(X[:,:,0],X[:,:,1]);q1=Y[:,:,2]-grade(Y[:,:,0],Y[:,:,1]);rootrows.append({'actualRoot':k,'actualOriginalRingIDs':I.tolist(),'actualOriginalRootCentersM':X.mean(1).tolist(),'actualOriginalRootRingCrestM':q0.max(1).tolist(),'actualPriorV2RootRingCrestM':q1.max(1).tolist(),'actualOriginalCapMaxAboveGradeM':float(q0[-1].max()),'actualPriorV2CapMaxAboveGradeM':float(q1[-1].max()),'actualEarliestChildBirth':min((float(z['birth']) for z in g.values() if z['host']==k),default=None)})
  deck[f]=(x,y);rows.append({'frame':f,'actualOriginalSHA256':F(x,'<f4'),'actualPreviousV2SHA256':F(y,'<f4'),'actualChangedPreviousRows':int(np.any(x!=y,axis=1).sum()),'actualRootRows':rootrows})
  print('COPPER_ROOT_NEXT_ACTUAL_KEY',f,len(ids),rows[-1]['actualChangedPreviousRows'],flush=True)
 # Full compact original root/host source faces and physical clock arrays,
 # not just changed V2 scope, preserving all existing original topology.
 fids=[];fans=[[],[]];faceid=[[],[]];start=[[],[]];end=[[],[]]
 for i,p0 in enumerate(faces):
  v=p0[:-1]
  if not (remap[np.asarray(v,int)]>=0).all():continue
  fids.append(i)
  for d,w in enumerate((v,v[1:]+v[:1])):
   for j in range(1,len(w)-1):fans[d].append((w[0],w[j],w[j+1]));faceid[d].append(i);start[d].append(L.face_start[i]);end[d].append(L.face_end[i])
 fans=np.asarray(fans,dtype='<i8');faceid=np.asarray(faceid,dtype='<i8');start=np.asarray(start,dtype='<f8');end=np.asarray(end,dtype='<f8')
 # Every prior original changed-face identity and exact clock reproduced.
 for d in (0,1):
  by={(int(i),*map(int,v)):(float(a0),float(b0)) for i,v,a0,b0 in zip(faceid[d],fans[d],start[d],end[d])};need(all(by[(int(i),*map(int,v))]==(float(a0),float(b0)) for i,v,a0,b0 in zip(old['original_fan_face_ids'][d],old['original_fan_vertex_ids'][d],old['original_fan_start'][d],old['original_fan_end'][d])),'previous exact original face identities/clock source parity')
 names=sorted(roots);caps=np.concatenate([capids[k] for k in names]);off=np.r_[0,np.cumsum([len(capids[k]) for k in names])];values={'original_source_ids':ids.astype('<i8'),'original_raw_f28':deck[28][0],'original_raw_f38':deck[38][0],'original_v2_f28':deck[28][1],'original_v2_f38':deck[38][1],'original_fan_vertex_ids':fans,'original_fan_face_ids':faceid,'original_fan_start':start,'original_fan_end':end,'original_cap_row_offsets':off.astype('<i8'),'original_cap_vertex_ids':caps.astype('<i8'),'original_root_names':np.asarray(names),'original_aperture_vertex_ids':np.concatenate([aps[k] for k in roots]).astype('<i8')}
 need(np.array_equal(values['original_aperture_vertex_ids'],old['original_aperture_vertex_ids']) and np.array_equal(caps,old['original_cap_vertex_ids']),'exact earlier root cap and aperture IDs')
 np.savez_compressed(bundle,**values);out={'kind':'Actual original next Copper compact root-host source keys f28/f38; no newer correction or lifecycle/native claim. Previous exact source and four-root continuous proof anchored.','pins':PINS,'actualEarlierRootSourceSHA256':H(a.old),'actualFrame28RawAndPriorV2Exact':True,'actualPriorOriginalFaceAndClockParity':True,'actualRootRows':rows,'actualFullOriginalRows':len(ids),'actualCompleteLocalFaceCount':len(fids),'actualNPZSHA256':H(bundle),'actualNPZBytes':bundle.stat().st_size,'nativeStarted':False,'actualF38MaterialCorrectionPending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),H(bundle),flush=True)
if __name__=='__main__':main()
