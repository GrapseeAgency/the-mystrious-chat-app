#!/usr/bin/env python3
"""Original actual mature Copper Beech f506 full source baseline.
Distinct cold original source, never recovered historical Blender geometry.
No branch corrections injected: retains earlier holds and creates the exact
later active source geometry necessary for true branch/leaf comparison.
Root-coordinated bounded source-only execution; no native.
"""
import argparse, ast, hashlib, inspect, json, sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
F=506
SPECS={'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves',221272,205257)}
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x,t):return hashlib.sha256(np.asarray(x,dtype=t).tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
class Layout(dict):pass
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('copper-beech',));p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',required=True);a=p.parse_args()
 bundle=a.out.with_suffix('.npz');need(a.permit=='ROOT_COORDINATED_COPPER_MATURE_F506_FULL_SOURCE_ONLY' and a.out.is_absolute() and not a.out.exists() and not bundle.exists(),'explicit root coordinated new source-only output')
 rev,nverts,nfaces=SPECS[a.species];B=HERE.parent/a.species/rev/'src'
 pins=json.loads((HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json').read_text())[a.species]
 for rel,h in pins.items():need(H(HERE.parent/rel)==h,'source pin '+rel)
 sys.path.insert(0,str(B))
 import cambial_wood as cw
 from true_host_seats import TrueHostSeats
 sp,tree=cw.grow_tree(a.species)
 faces,meta,L=cw.wood_geom(tree)
 need(L.vertex_count==nverts and len(faces)==nfaces,'exact original topology')
 starts=np.asarray(L.face_start);ends=np.asarray(L.face_end)
 active=np.flatnonzero((starts<=F)&(F<ends));required=np.unique(np.concatenate([np.asarray(faces[i][:-1],int) for i in active]))
 # All still attached nursery actors including actual second flush, not
 # invented replacements or interpolation between two existing captures.
 groups=cw.org(a.species,sp,tree)
 selectedactors=[(name,i,r) for name,rows in groups.items() if not name.startswith('falling leaf ') and name!='young detached leaf' for i,r in enumerate(rows) if r['birth']<=F<r['end'] and F<r['drop']]
 owners={str(meta[i][0]) for i in required}|{r['owner'] for _,_,r in selectedactors};selected=set(owners)
 for v in tuple(owners):
  while tree[v]['host'] is not None:
   v=tree[v]['host'];selected.add(v)
 ids=[]
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];ids.extend(range(b,b+n*len(t)))
  if k in L.sockets:
   for ring in L.sockets[k]['transitionRings']:ids.extend(ring)
 ids=np.asarray(sorted(set(ids)),int);ix=np.full(nverts,-1,int);ix[ids]=np.arange(len(ids));need((ix[required]>=0).all(),'original active vertex closure')
 # Original exact wood_at arithmetic and full state, only dormant loops
 # omitted. Explicit NaN for all uncomputed original rows.
 m=ast.parse(inspect.getsource(cw.wood_at));body=m.body[0].body
 loops=[x for x in body if isinstance(x,ast.For) and isinstance(x.iter,ast.Call) and isinstance(x.iter.func,ast.Name) and x.iter.func.id=='enumerate']
 need(len(loops)==1,'original source axis loop')
 loops[0].body.insert(0,ast.parse('if k not in _SELECTED: continue').body[0])
 alloc=[i for i,v in enumerate(body) if isinstance(v,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='out' for t in v.targets)]
 need(len(alloc)==1,'original source allocation');body.insert(alloc[0]+1,ast.parse('out.fill(float("nan"))').body[0])
 ast.fix_missing_locations(m);ns=dict(vars(cw));ns['_SELECTED']=selected;exec(compile(m,cw.__file__,'exec'),ns);st=cw.roots_at(tree,F);raw=ns['wood_at'](tree,L,F,st)
 need(np.isfinite(raw[ids]).all() and np.isnan(raw[ix<0]).all(),'exact compact original source closure')
 workspace=a.out.parent.parent;atlas=workspace/'copper-beech-dec29-actual-later-local-branch-organs-schema-v2'/'receipt.npz';proof=HERE/'COPPER-ACTUAL-PRIMARY-DISTAL00-COMPOUND-V1-DEC29.json'
 need(H(atlas)=='02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5' and H(proof)=='0f900875e505a874a201fd54be6c7d6c8a1e75d4efcae25e6b944db599a1eb7d','exact qualified mature local atlas anchor')
 with np.load(atlas,allow_pickle=False) as d:
  oldids=d['original_ids'];old=d['raw_506'];oldfaces=d['face_ids_506'];need(np.array_equal(raw[oldids],old) and np.isin(oldfaces,active).all(),'all actual mature local original anchor positions/face clocks exact')

 C=Layout();C.sockets={};C.axis_birth={};C.vertex_count=len(ids)
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];v=ix[b:b+n*len(t)];need(np.array_equal(v,np.arange(v[0],v[0]+len(v))),'original shaft compact continuity')
  C[k]=(int(v[0]),n,t);C.axis_birth[k]=L.axis_birth[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];rr=[ix[z] for z in s['transitionRings']]
   need((bd>=0).all() and all((z>=0).all() for z in rr),'actual original aperture ancestry closure')
   C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[z.tolist() for z in rr]}
 sub={k:tree[k] for k in tree if k in selected}
 G=TrueHostSeats(sub,C,[meta[i] for i in ids]);G.rotations=np.repeat(np.eye(3)[None,:,:],len(sub),axis=0)
 st=cw.roots_at(tree,F)
 if selectedactors:
  own=np.asarray([G.ord[r['owner']] for _,_,r in selectedactors],int);seat=np.asarray([r['seat'] for _,_,r in selectedactors],float);normal=np.asarray([r['normal'] for _,_,r in selectedactors],float)
  points=G.station_points(raw[ids],st,own,seat,normal)
 else:points=np.zeros((0,3))
 need(np.isfinite(points).all(),'actual original source station points')
 actors=[]
 for (name,i,r),point in zip(selectedactors,points):
  open_span,exit_span=cw.phenology_spans(name,r)
  u=float(np.clip((F-r['birth'])/open_span,0,1));v=float(np.clip((r['end']-F)/exit_span,0,1));scale=r['scale']*u*u*(3-2*u)*v*v*(3-2*v)
  actors.append({'group':name,'index':i,'originalRow':r,'physicalSeat':point.tolist(),'originalScale':float(scale),'actualOwnerReach':float(st.reach[r['owner']]),'localOpeningFraction':u,'openSpan':open_span,'exitSpan':exit_span})
 branches=[]
 for k in sub:
  if k not in L.sockets or tree[k]['root']:continue
  socket=L.sockets[k];b,n,t=L[k];bd=raw[socket['boundary']].astype(float);shaft=raw[b:b+n].astype(float);center=bd.mean(0);sv=np.linalg.svd(bd-center,full_matrices=False)[2];span=np.ptp((bd-center)@sv[:2].T,axis=0);rad=np.mean(np.linalg.norm(shaft-shaft.mean(0),axis=1))
  branches.append({'owner':k,'originalSwitch':float(socket['switch']),'currentlySwitched':bool(socket['switch']<=F),'originalBoundaryIDs':list(map(int,socket['boundary'])),'originalTransitionIDs':np.asarray(socket['transitionRings'],int).tolist(),'originalFirstShaftIDs':list(range(b,b+n)),'actualApertureFullSpanM':span.tolist(),'actualShaftRadiusM':float(rad)})
 offset=np.r_[0,np.cumsum([len(faces[i])-1 for i in active])].astype('<i8');flat=np.concatenate([np.asarray(faces[i][:-1],int) for i in active])
 np.savez_compressed(bundle,original_row_ids=ids.astype('<i8'),source_xyz=raw[ids],source_active_face_ids=active.astype('<i8'),source_polygon_offsets=offset,source_original_polygon_vertices=flat.astype('<i8'),actor_seat_xyz=points)
 localq=json.loads(atlas.with_name('receipt.json').read_text());need(H(atlas.with_name('receipt.json'))=='3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','actual local original seasonal source roster')
 actual={(v['group'],v['index']):v for v in actors};old=localq['actualAgeRows'][str(F)]['actualAttachedOriginalActors'];need(all((v['group'],v['index']) in actual and actual[v['group'],v['index']]['originalRow']==v['originalRow'] and actual[v['group'],v['index']]['physicalSeat']==v['physicalSeat'] and actual[v['group'],v['index']]['originalScale']==v['actualOriginalScale'] for v in old),'actual mature source local seasonal organ identity, seats and scale parity')
 report={'kind':'Actual mature Copper Beech full original source baseline; exact local qualified compound ancestor anchor, not yet applied or native','species':a.species,'frame':F,'computedAxes':len(selected),'uncomputedDormantAxes':len(tree)-len(selected),'computedRows':len(ids),'activeOriginalFaces':len(active),'originalSourceXYZSHA256':digest(raw[ids],'<f4'),'originalRowIDsSHA256':digest(ids,'<i8'),'originalBranchesAndMaterialApertureRows':branches,'actualAttachedOrganRows':actors,'actualAttachedLeafRows':[v for v in actors if 'leaf' in v['group']],'actualMatureLocalAtlasSHA256':H(atlas),'actualQualifiedLocalCompoundProofSHA256':H(proof),'actualLocalSeasonalAnchorActorCount':len(old),'secondGrowthBirth152OrLaterPositiveActors':sum(r['originalRow']['birth']>=152 and r['originalScale']>0 for r in actors),'bundleSHA256':H(bundle),'bundleBytes':bundle.stat().st_size,'priorHeldGeometryNotApplied':True,'allContactAndNativePending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('COPPER_MATURE_F506_FULL_ACTUAL_SOURCE',a.species,H(a.out),len(actors),len(branches),flush=True)
if __name__=='__main__':main()
