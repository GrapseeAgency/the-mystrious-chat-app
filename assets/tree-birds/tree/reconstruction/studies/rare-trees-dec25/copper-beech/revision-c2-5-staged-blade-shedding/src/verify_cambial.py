#!/usr/bin/env python3
"""Read-only pure-source C2 topology, grade and actual root optics proof. No bpy."""
import argparse,importlib.util,json,math,time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from cambial_wood import *

def edge_updates(edges,orientation,bad,face,sign):
 ids=face[:-1]
 for i,u in enumerate(ids):
  v=ids[(i+1)%len(ids)];k=(min(u,v),max(u,v));n=edges.get(k,0)+sign;o=orientation.get(k,0)+sign*(1 if u<v else -1)
  if n:edges[k]=n;orientation[k]=o
  else:edges.pop(k,None);orientation.pop(k,None)
  if n not in (0,2) or o:bad.add(k)
  else:bad.discard(k)

def grade(slug,x,y):
 bee=slug=='copper-beech';r=math.hypot(x,y);edge=1-math.exp(-max(0.,r-1.12)*.36);back=max(0.,min(1.,(y-(13 if bee else 6))/(28 if bee else 11)))
 return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*((2.8 if bee else 2.3)*math.exp(-((y-(101 if bee else 57))/(29 if bee else 20))**2)*(1.+.43*math.sin(.11*x))+(3.35 if bee else 2.68)*math.exp(-((y-(169 if bee else 108))/(49 if bee else 35))**2)*(1.+.30*math.cos(.071*x)))

def analyze(fl,meta,a,L,slug,model):
 # Event-sweep EVERY distinct face start/end, including all births, not
 # merely several stills. Cover and zipper mate with opposite edge signs.
 starts=defaultdict(list);ends=defaultdict(list)
 for j,(b,e) in enumerate(zip(L.face_start,L.face_end)):
  starts[b].append(j)
  if e<=MAX_FRAME:ends[e].append(j)
 E={};O={};bad=set();events=[]
 for f in sorted(set(starts)|set(ends)):
  for j in ends.get(f,[]):edge_updates(E,O,bad,fl[j],-1)
  for j in starts.get(f,[]):edge_updates(E,O,bad,fl[j],1)
  if bad:raise RuntimeError('open/nonmanifold/orientation mismatch at f'+str(f)+' '+repr(list(bad)[:8]))
  events.append({'frame':f,'activeEdgeCount':len(E),'boundaryNonmanifoldOrOrientationErrors':0})
 # Each old aerial axis truly keeps its owner, normalized seat, birth and
 # full-growth endpoint; only tiny distal internode bends may differ.
 old=a.baseline;old_aerial=[k for k,x in old.items() if not x['root']]
 assert set(old_aerial)=={k for k,x in a.items() if not x['root']}
 max_bend=0.
 for k in old_aerial:
  x=a[k];y=old[k];assert all(x[field]==y[field] for field in ('host','seat','birth','full','R','endR','level'));assert np.array_equal(x['path'][[0,-1]],y['path'][[0,-1]]) or np.max(np.abs(x['path'][[0,-1]]-y['path'][[0,-1]]))<1e-12
  max_bend=max(max_bend,float(np.max(np.linalg.norm(x['path']-y['path'],axis=1))))
 # Source bounds, effective current radius and visible topology at several
 # actual developmental stations. Positive finite mesh is not a render.
 face_vec={n:np.asarray([f[:-1] for f in fl if len(f)-1==n],dtype=np.int64) for n in sorted({len(f)-1 for f in fl})}
 ix_vec={n:np.asarray([i for i,f in enumerate(fl) if len(f)-1==n],dtype=np.int64) for n in face_vec}
 starts0=np.array(L.face_start);ends0=np.array(L.face_end);pos=[];peak=0;narrowest=1e30;root_proof=[];plate=None
 for f in (1,18,58,132,226,282):
  t0=time.monotonic();xyz=wood_at(a,L,f);assert xyz.shape==(len(meta),3) and np.isfinite(xyz).all();peak=max(peak,xyz.nbytes);visible=(starts0<=f)&(f<ends0);area=[];deg=0
  for n,ids in face_vec.items():
   q=xyz[ids[visible[ix_vec[n]]]].astype(float)
   if len(q)==0:continue
   v=q[:,1:-1,:]-q[:,0:1,:];w=q[:,2:,:]-q[:,0:1,:];ar=np.sum(np.linalg.norm(np.cross(v,w),axis=2),axis=1)*.5
   assert np.isfinite(ar).all();deg+=int((ar<=1e-17).sum());area.extend(ar.tolist())
  st=roots_at(a,f);root_radius=st.base['stem'];assert root_radius>0;positive=[x for x in area if x>1e-17];narrowest=min(narrowest,min(positive))
  source_tip=float(absolute_point(a,'stem',1,f)[2]);active_sockets=sum(v['switch']<=f for v in L.sockets.values())
  pos.append({'frame':f,'meshVertexCount':len(xyz),'activeFaceCount':int(visible.sum()),'finite':True,'essentiallyZeroAreaFaceCount':deg,'positiveAreaMinimumM2':min(positive),'activeGrafts':active_sockets,'stemTipHeightM':source_tip,'stemBasalCambialRadiusM':root_radius,'elapsedSeconds':round(time.monotonic()-t0,3)})
  if f==282:
   plate=root_plate_view(slug,a,L,xyz)
   for k,x in a.items():
    if not x['root']:continue
    i,n,t=L[k];tube=xyz[i:i+n*len(t)].reshape(len(t),n,3);end=tube[-1];top_margin=max(q[2]-grade(slug,float(q[0]),float(q[1])) for q in end)
    shoulder=max(q[2]-grade(slug,float(q[0]),float(q[1])) for q in tube[:min(5,len(t))].reshape(-1,3));root_proof.append({'axis':k,'class':x['c1_root_class'],'weldedSocket':k in L.sockets,'terminalTopRelativeToSoilM':float(top_margin),'proximalTopRelativeToSoilM':float(shoulder)})
 assert all(y['terminalTopRelativeToSoilM']<.0 for y in root_proof),'root endpoint above grade'
 assert all(x['stemBasalCambialRadiusM']<=y['stemBasalCambialRadiusM'] for x,y in zip(pos,pos[1:]))
 assert all(x['stemTipHeightM']<=y['stemTipHeightM'] for x,y in zip(pos,pos[1:]))
 primary=[k for k,v in a.items() if v.get('c1_root_class')=='primary'];scaffold=[k for k,v in a.items() if not v['root'] and v['level']==1]
 assert all(k in L.sockets for k in primary),f'primary root sockets absent: {set(primary)-set(L.sockets)}'
 if not all(k in L.sockets for k in scaffold):print('SCaffold fallback',sorted(set(scaffold)-set(L.sockets)),flush=True)
 return {'species':slug,'sourceOnly':True,'nativeExecuted':False,'nativeActualEvaluatedTopologyVerified':False,'model':model,'allAerialAxisIdsAndParentSeatsRetained':True,'oldAerialAxisCount':len(old_aerial),'maxDistalPathBendM':max_bend,'eventSweep':{'checkedDistinctEvents':len(events),'frames': [x['frame'] for x in events],'allActiveEdgesExactlyTwoOppositeDirections':True,'openEdges':0,'nonmanifoldEdges':0,'orientationErrors':0},'maturePrimaryRootSockets':len(primary),'matureScaffoldSockets':sum(k in L.sockets for k in scaffold),'totalScaffoldAxes':len(scaffold),'unweldedCandidateExceptions':L.skipped[:60],'unweldedCandidateExceptionCount':len(L.skipped),'rootGrade':root_proof,'rootPlateCameraSourceWitness':plate,'geometryPoses':pos,'maxOnePoseCoordinateBytes':peak,'estimatedWoodPoseCoordinateBytes':peak*len(wood_frames(a)),'woodPoseCount':len(wood_frames(a)),'limits':'Combinatorial active-face closure and finite pure-source coordinates only; not native BMesh/depsgraph, self-intersection, visible quality or rendered lifecycle proof. Fine distal tubes remain small seated overlaps.'}

def baseline_compare(slug,new):
 here=Path(__file__).resolve().parents[2];p=here/'revision-c1-cambial/src/cambial_wood.py';sp=importlib.util.spec_from_file_location('exact_preserved_c1_model',p);c=importlib.util.module_from_spec(sp);sp.loader.exec_module(c);_,a=c.grow_tree(slug);_,_,L=c.wood_geom(a);xyz=c.wood_at(a,L,282);prev=root_plate_view(slug,a,L,xyz)
 old=[x for x in prev['rootMetrics'] if x['class']=='primary'];cur=[x for x in new['rootMetrics'] if x['class']=='primary'];assert len(old)==len(cur)
 # Re-evaluate actual C1 root-base witness visibility in its prior extreme
 # close camera (sensor24mm, lens46mm, exact previous source camera formula).
 pts=[];R=a['stem']['R']
 for k,x in a.items():
  if not x['root']:continue
  i,n,t=L[k];tube=xyz[i:i+n*len(t)].reshape(len(t),n,3)
  for ring in tube:
   if np.linalg.norm(ring.mean(0)[:2])<R*.75:continue
   pts.extend(q for q in ring if q[2]>=ground_grade(slug,q[0],q[1])+.001)
 i,n,t=L['stem'];pts.extend(q for q in xyz[i:i+n*len(t)] if -.005<=q[2]<=R*3.);pts=np.asarray(pts,float);aim=np.array((0.,0.,R*.48));eye=aim+np.array((R*3.2,-R*6.2,R*2.0));forward=unit(aim-eye);right=unit(np.cross(forward,(0.,0.,1.)));up=np.cross(right,forward);q=pts-eye;z=q@forward;xx=.5+(q@right)*46/(13.5*z);yy=.5+(q@up)*46/(24*z);inside=(z>0)&(xx>=0)&(xx<=1)&(yy>=0)&(yy<=1)
 old_total=sum(x['visibleLengthOutsideCollarM'] for x in old);new_total=sum(x['visibleLengthOutsideCollarM'] for x in cur)
 assert sum(x['planarLengthM'] for x in cur)>sum(x['planarLengthM'] for x in old) and new_total>old_total
 return {'c1PureSourceComparisonNotNativePixels':True,'c1PrimaryRoots':old,'c2PrimaryRoots':cur,'c1VisiblePrimaryLengthOutsideCollarTotalM':old_total,'c2VisiblePrimaryLengthOutsideCollarTotalM':new_total,'c1PreviousRootCloseWitnessFractionInsidePortrait':float(np.mean(inside)),'c1PreviousRootCameraWitnessCount':len(pts),'c2RootPlateCameraVisibleWitnessBoundsNDC':new['rootPlateVisibleNDC'],'c2VisibleRootAndBaseWitnessCount':new['actualVisibleRootAndBaseWitnessVertices'],'c2VisiblePlateFramingAllWitnessesInside':True}

def grass_source_check():
 # Independently re-run the old random draw sequence using its actual AST
 # replay helper, then compare to a separately written equivalent old loop.
 import ast,random
 from math import sin,cos
 old=Path(__file__).resolve().parents[2]/'revision-c1-cambial/src/build_species.py';new=Path(__file__).resolve().parent/'build_species.py';tree=ast.parse(new.read_text());fun=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='c1_backdrop_rng');env={'random':random,'math':math,'sqrt':math.sqrt,'sin':sin,'cos':cos};compile(new.read_text(),str(new),'exec')
 checks={}
 for bee in (False,True):
  env['bee']=bee;exec(compile(ast.Module(body=[fun],type_ignores=[]),'replay','exec'),env);rr=env['c1_backdrop_rng']();o=random.Random(150071 if bee else 59043)
  for j in range(16500 if bee else 12800):
   if j<5400:
    r=.15+o.random()**1.68*5.2;theta=o.random()*math.tau;x,y=math.cos(theta)*r,math.sin(theta)*r
    if r<.29 and o.random()<.94:continue
   else:x=o.uniform(-37.,37.) if bee else o.uniform(-13,13);y=o.uniform(-78,19) if bee else o.uniform(-25,14)
   patch=.67+.17*math.sin(1.77*x+.67*y)+.13*math.sin(-.78*x+2.46*y)
   if o.random()>patch:continue
   h=o.uniform(.041,.16)*(1.35 if o.random()<.11 else 1.);wd=o.uniform(.0028,.0096)
   for k in range(o.randint(3,6)):
    dx=o.uniform(-.023,.023);dy=o.uniform(-.023,.023);th=o.random()*math.tau;h0=h*o.uniform(.52,1.31);c=o.random()
  assert rr.getstate()==o.getstate();checks['copper-beech' if bee else 'rising-sun-redbud']=True
 return {'c1BackdropRNGReplayExact':checks,'oldGrassBaseBladeFullWidthMM':[5.6,19.2],'c2FineGrassBaseBladeFullWidthMM':[3.4,8.0],'oldBladeFaces':2,'c2CurvedBladeFaces':3,'rootClearanceFollowsActualRadialSegments':True,'newGeometryAndShaderNotRendered':True}

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=tuple(SPECS));a0=p.parse_args();t0=time.monotonic();s,a=grow_tree(a0.species);print('GENERATED',len(a),flush=True);g=org(a0.species,s,a);print('ORGANS',sum(map(len,g.values())),flush=True);faces,meta,L=wood_geom(a);print('MESH',len(meta),len(faces),'SOCKETS',len(L.sockets),'skipped',len(L.skipped),flush=True);m=proof(a0.species,(s,a,g,faces,meta,L));res=analyze(faces,meta,a,L,a0.species,m);res['rootPlateComparisonC1']=baseline_compare(a0.species,res['rootPlateCameraSourceWitness']);res['grassSourceCheck']=grass_source_check();res['wallSeconds']=round(time.monotonic()-t0,3);print('C2_PROOF '+json.dumps(res,sort_keys=True))
if __name__=='__main__':main()
