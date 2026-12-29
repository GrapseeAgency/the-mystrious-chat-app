#!/usr/bin/env python3
"""Actual source branch/organ atlas at f193,282,506: one old held distal junction,
its true ancestry and immediate daughters; actual source ages, no extrapolation.
Previous f166 raw cache anchor must be byte-identical wherever it exists.
Distinct source schema: old actual distal unsupported socket lookup held for Copper daughter; ordinary distal overlap shaft cap has original L.axis_birth clock but no socket switch. Never fabricate welded collar.
Root-owned guarded source lane; no native, no new geometry correction declared.
"""
import argparse,ast,inspect,json,sys
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
HERE=Path(__file__).resolve().parent
SPECS={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity',99506,93591,'arm/03/00/00',166,'7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3'),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves',221272,205257,'arm/00/02/03',165,'9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc')}
class Layout(dict):pass

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=SPECS);p.add_argument('young',type=Path);p.add_argument('out',type=Path);p.add_argument('--permit',required=True);a=p.parse_args();rev,nv,nf,target,switch,sha=SPECS[a.species];bundle=a.out.with_suffix('.npz')
 need(a.permit=='ROOT_COORDINATED_CERCIS_FAGUS_LOCAL_INTERMEDIATE_BRANCH_SCHEMA_SOURCE_ONLY' and a.out.is_absolute() and not a.out.exists() and not bundle.exists() and H(a.young)==sha,'exact original f166 anchor and distinct output')
 pins=HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(pins)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','exact source manifest')
 for k,h in json.loads(pins.read_text())[a.species].items():need(H(HERE.parent/k)==h,'actual original source pin')
 sys.path.insert(0,str(HERE.parent/a.species/rev/'src'));import cambial_wood as cw
 from true_host_seats import TrueHostSeats
 sp,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);need(L.vertex_count==nv and len(faces)==nf and L.sockets[target]['switch']==switch,'exact original distal branch geometry topology clock')
 ancestry=set();k=target
 while k is not None:ancestry.add(k);k=tree[k]['host']
 daughters={k for k in tree if tree[k]['host']==target and not tree[k]['root']};selected=ancestry|daughters;need(len(selected)<=32,'bounded exact local architecture scope')
 ids=[]
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];ids.extend(range(b,b+n*len(t)))
  if k in L.sockets:
   for rr in L.sockets[k]['transitionRings']:ids.extend(rr)
 ids=np.asarray(sorted(set(ids)),int);ix=np.full(nv,-1,int);ix[ids]=np.arange(len(ids));C=Layout();C.sockets={};C.axis_birth={};C.vertex_count=len(ids)
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];v=ix[b:b+n*len(t)];need(np.array_equal(v,np.arange(v[0],v[0]+len(v))),'exact original local shaft identity')
  C[k]=(int(v[0]),n,t);C.axis_birth[k]=L.axis_birth[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];rr=[ix[z] for z in s['transitionRings']];need((bd>=0).all() and all((z>=0).all() for z in rr),'actual local ancestry aperture closure');C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[z.tolist() for z in rr]}
 sub={k:tree[k] for k in tree if k in selected};G=TrueHostSeats(sub,C,[meta[i] for i in ids]);G.rotations=np.repeat(np.eye(3)[None,:,:],len(sub),axis=0)
 m=ast.parse(inspect.getsource(cw.wood_at));body=m.body[0].body;loop=[v for v in body if isinstance(v,ast.For) and isinstance(v.iter,ast.Call) and isinstance(v.iter.func,ast.Name) and v.iter.func.id=='enumerate'];need(len(loop)==1,'original axis enumeration');loop[0].body.insert(0,ast.parse('if k not in _SELECTED: continue').body[0]);alloc=[i for i,v in enumerate(body) if isinstance(v,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='out' for t in v.targets)];need(len(alloc)==1,'original source allocation');body.insert(alloc[0]+1,ast.parse('out.fill(float("nan"))').body[0]);ast.fix_missing_locations(m);ns=dict(vars(cw));ns['_SELECTED']=selected;exec(compile(m,cw.__file__,'exec'),ns)
 def sample(f):
  st=cw.roots_at(tree,f);x=ns['wood_at'](tree,L,f,st);need(np.isfinite(x[ids]).all() and np.isnan(x[ix<0]).all(),'exact original local source closure');return x[ids],st
 with np.load(a.young,allow_pickle=False) as d:youngids=d['original_row_ids'];youngxyz=d['source_xyz']
 common=np.intersect1d(ids,youngids);yx,_=sample(166);need(len(common)>0 and np.array_equal(yx[np.searchsorted(ids,common)],youngxyz[np.searchsorted(youngids,common)]),'all actual common f166 anchor rows exactly unchanged')
 b,n,t=L[target];need(np.isin(np.arange(b,b+n*len(t)),common).all(),'complete held target anchor included')
 groups=cw.org(a.species,sp,tree);observed=set(daughters)|{target,tree[target]['host']};organrows=[(name,i,r) for name,rows in groups.items() for i,r in enumerate(rows) if r['owner'] in observed and not name.startswith('falling leaf ') and name!='young detached leaf'];need(len(organrows)<=1500,'bounded actual local organ identities')
 # Source metadata is deliberately distinct for true welded and original
 # capped overlapping distal axes. Both use original L.axis_birth; only
 # actual welded sockets have original socket-switch. Capture exact old
 # fallback reason and exact actual base-cap source face.
 cap_by={tuple(faces[i][:-1]):i for i in range(len(faces)) if len(faces[i])>5}
 skip=dict(L.skipped);junction={}
 for k in sorted(observed):
  b,n,t=L[k];birth=int(L.axis_birth[k]);need(birth==cw.birth_switch(tree[k]),'actual original axis birth clock')
  if k in L.sockets:
   ss=L.sockets[k];need(ss['host']==tree[k]['host'] and ss['switch']==max(birth,L.axis_birth[ss['host']]),'actual true welded socket clock')
   junction[k]={'actualOriginalAxisBirth':birth,'actualOriginalSocketSwitch':int(ss['switch']),'actualOriginalJunctionSchema':'original welded cambial socket','actualOriginalBaseCapFaceID':None,'actualOriginalBaseCapFaceInterval':None}
  else:
   f0=cap_by.get(tuple(b+j for j in reversed(range(n))));need(f0 is not None and L.face_start[f0]==birth,'actual uncoupled original distal base-cap face and clock')
   eligible=cw.eligible(tree,k,tree[k]);why=skip.get(k);need((eligible and isinstance(why,str)) or (not eligible and why is None),'actual original eligibility or recorded fallback reason')
   junction[k]={'actualOriginalAxisBirth':birth,'actualOriginalSocketSwitch':None,'actualOriginalJunctionSchema':'original capped overlapping distal shaft; no socket' if not eligible else 'original eligible skipped collar; capped overlapping shaft','actualOriginalEligibility':bool(eligible),'actualOriginalSkippedReason':why,'actualOriginalBaseCapFaceID':int(f0),'actualOriginalBaseCapFaceInterval':[int(L.face_start[f0]),int(L.face_end[f0])]}
 val={'original_ids':ids.astype('<i8')};reports={};all_faces=np.asarray([i for i,z in enumerate(faces) if (ix[np.asarray(z[:-1],int)]>=0).all()],int)
 for f in (193,226,254,282,506):
  x,st=sample(f);active=[i for i in all_faces if L.face_start[i]<=f<L.face_end[i]];offset=np.r_[0,np.cumsum([len(faces[i])-1 for i in active])].astype('<i8');flat=np.concatenate([np.asarray(faces[i][:-1],int) for i in active]);val.update({f'raw_{f}':x,f'face_ids_{f}':np.asarray(active,dtype='<i8'),f'polygon_offsets_{f}':offset,f'polygon_vertices_{f}':flat.astype('<i8')})
  arcs=[]
  for k in sorted(observed):
   b,n,t=L[k];P=x[ix[b:b+n*len(t)]].reshape(len(t),n,3).astype(float);c=P.mean(1);r=np.linalg.norm(P-c[:,None,:],axis=2).mean(1)
   arcs.append({'owner':k,**junction[k],'actualOriginalBaseCapActiveAtFrame':junction[k]['actualOriginalBaseCapFaceID'] in active if junction[k]['actualOriginalBaseCapFaceID'] is not None else None,'actualReach':float(st.reach[k]),'actualBaseRadius':float(st.base[k]),'actualMaterialStationCenters':c.tolist(),'actualMaterialStationRadii':r.tolist()})
  alive=[(name,i,r) for name,i,r in organrows if r['birth']<=f<r['end'] and f<r['drop']]
  if alive:
   own=np.asarray([G.ord[r['owner']] for _,_,r in alive],int);seats=np.asarray([r['seat'] for _,_,r in alive],float);normal=np.asarray([r['normal'] for _,_,r in alive],float);points=G.station_points(x,st,own,seats,normal);need(np.isfinite(points).all(),'actual source host station');
  else:points=np.empty((0,3))
  val[f'organ_seat_{f}']=points;org=[]
  for (name,i,r),point in zip(alive,points):
   a0,a1=cw.phenology_spans(name,r);u=float(np.clip((f-r['birth'])/a0,0,1));v=float(np.clip((r['end']-f)/a1,0,1));org.append({'group':name,'index':i,'originalRow':r,'physicalSeat':point.tolist(),'actualOpeningFraction':u,'actualOriginalScale':float(r['scale']*u*u*(3-2*u)*v*v*(3-2*v)),'actualOpeningSpan':a0,'actualExitSpan':a1})
  reports[str(f)]={'actualOriginalLocalActiveFaces':len(active),'actualOriginalLocalSourceXYZSHA256':F(x,'<f4'),'actualBranchStationGeometry':arcs,'actualAttachedOriginalActors':org};print('ACTUAL_LOCAL_BRANCH_ORGANS',a.species,f,len(active),len(org),flush=True)
 # Prior actual original atlas is immutable and must match old source
 # geometry, source face IDs, organ seats, original clocks, and station
 # material geometry before any new intermediate source is accepted.
 olddir=a.out.parent.parent/(a.species+'-dec29-actual-later-local-branch-organs-schema-v2');old=olddir/'receipt.npz';oldq=olddir/'receipt.json'
 pq,pb={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5')}[a.species]
 need(H(oldq)==pq and H(old)==pb,'exact earlier actual original later-age local atlas')
 with np.load(old,allow_pickle=False) as z:need(all(np.array_equal(z[k],val[k]) for k in z.files),'every prior original source array retained byte identical')
 prior=json.loads(oldq.read_text());need(all(reports[k]==prior['actualAgeRows'][k] for k in prior['actualAgeRows']),'every earlier original actor and material station record preserved')
 np.savez_compressed(bundle,**val)
 report={'kind':'Actual original bounded later local branch and original individual attached organs, not full crown or detached/winter acceptance','species':a.species,'target':target,'actualOriginalTargetSwitch':switch,'actualOldCopperSchemaHoldGuardSHA256':'12fb944c80863301133ae12145e3f8d478bcdc06fcc69cc5e9621711fc1659ab','actualOldCopperSchemaHoldLogSHA256':'2a21ba0361a0a23147ee55aa165b8e415331b75e4b889f1e42ebfbe8a4c7018a','actualOriginalJunctionSchemaByAxis':junction,'originalAncestry':sorted(ancestry),'actualOriginalDaughters':sorted(daughters),'actualF166CommonAnchorRows':len(common),'originalRows':len(ids),'originalOrganRecords':len(organrows),'actualAgeRows':reports,'actualExactPriorAtlasReceiptSHA256':pq,'actualExactPriorAtlasBundleSHA256':pb,'actualAllEarlierSourceArraysAndActorRowsByteExact':True,'sourceBundleSHA256':H(bundle),'sourceBundleBytes':bundle.stat().st_size,'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in val.items()},'originalHeldCorrectionsNotApplied':True,'fullNativeAndStrictPending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('ACTUAL_LOCAL_BRANCH_ORGAN_RECEIPT',H(a.out),H(bundle),flush=True)
if __name__=='__main__':main()
