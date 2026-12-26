#!/usr/bin/env python3
"""Actual reopened mature root-contact scout and optional same-ray root optic.
Uses only the independently stock-passed fresh source. No changes to the
master, no author or save. Root terminal and face witnesses use actual
evaluated Blender geometry and original terrain rays, not a source proxy.
"""
import argparse,hashlib,json,resource,sys,time,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
BASE={'rising-sun-redbud':'revision-c3-9-true-root-collar-continuity','copper-beech':'revision-c2-9-persistent-spray-wood-node-leaves'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def co(k,n):
 v=np.empty(n*3,dtype='<f4');k.foreach_get('co',v);return v.reshape(n,3)
def need(q,m):
 if not q:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def main():
 t0=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--species',choices=BASE,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--png',type=Path);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.stock)==a.stock_sha,'actual independent stock custody')
 stock=J(a.stock);need(stock['actualNativeLoaded'] and stock['sourceUnchanged'] and not stock['nativeRendered'] and stock['actualSceneSHA256']==a.master_sha and stock['species']==a.species,'fresh source stock')
 sc=bpy.context.scene;wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];ground=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground']
 sys.path.insert(0,str(ROOT/a.species/BASE[a.species]/'src'));import cambial_wood as cw
 _,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree)
 need(len(meta)==len(wood.data.vertices),'same actual original source layout')
 key=wood.data.shape_keys.key_blocks[-1];need(int(key.name.split()[0])==282,'original mature exact key')
 mature=co(key.data,len(meta));need(f(mature)==stock['wood']['coordinates']['282'],'actual mature source before evaluated root')
 # Original actual geometry at f282 (same age as user-requested closeups).
 sc.frame_set(282);dg=bpy.context.evaluated_depsgraph_get()
 W=wood.evaluated_get(dg);wm=W.to_mesh()
 G=ground.evaluated_get(dg);gm=G.to_mesh()
 # Build BVH in world space from actual evaluated terrain and sample vertical
 # rays. Include face interior samples on the root mesh, not merely vertices.
 tv=[G.matrix_world@v.co for v in gm.vertices];tri=[tuple(poly.vertices) for poly in gm.polygons];soil=BVHTree.FromPolygons(tv,tri,all_triangles=False)
 local=co(wm.vertices,len(wm.vertices));verts=np.array([tuple(W.matrix_world@Vector(x)) for x in local])
 ids=wm.attributes.get('Support axis ordinal');need(ids and ids.domain=='POINT','actual evaluated root axis field missing')
 ordinal=np.empty(len(ids.data),dtype='<f4');ids.data.foreach_get('value',ordinal)
 roots={k:i for i,(k,x) in enumerate(tree.items()) if x.get('root')}
 need(all(np.any(ordinal==i) for i in roots.values()),'every original root evaluated at mature frame')
 primary={k:i for k,i in roots.items() if tree[k].get('c1_root_class')=='primary'}
 raycache={}
 def grade(v):
  x,y=float(v[0]),float(v[1]);k=(x,y)
  if k not in raycache:
   q,normal,idx,dist=soil.ray_cast(Vector((x,y,20.)),Vector((0.,0.,-1.)),80.)
   need(q is not None,'actual source terrain ray miss');raycache[k]=float(q.z)
  return raycache[k]
 records=[];root_ord=set(roots.values());owned_faces={i:[] for i in roots.values()}
 for poly in wm.polygons:
  ix=tuple(poly.vertices);oo=ordinal[list(ix)];ii=int(oo[0])
  if ii in root_ord and np.all(oo==ii):owned_faces[ii].append(ix)
 for k,i in roots.items():
  points=np.flatnonzero(ordinal==i);v=verts[points];delta=np.asarray([x[2]-grade(x) for x in v])
  # Actual nearest evaluated terminal point, respecting zero wind below grade.
  kd=KDTree(len(points))
  for j,id0 in enumerate(points):kd.insert(Vector(verts[id0]),int(id0))
  kd.balance();b,n,tr=L[k];terminal=mature[b+(len(tr)-1)*n:b+len(tr)*n];matched=[]
  for q in terminal:
   p0,idx,distance=kd.find(wood.matrix_world@Vector(q));matched.append((float(distance),float(p0.z-grade(p0))))
  # Ground-contact samples on actual evaluated same-axis face interiors.
  cent=[]
  for ix in owned_faces[i]:
   q=verts[list(ix)];center=q.mean(0);cent.append(float(center[2]-grade(center)))
   for a0,b0 in zip(q,np.roll(q,-1,axis=0)):
    e=(a0+b0)*.5;cent.append(float(e[2]-grade(e)))
  need(cent,'evaluated root polygon contact witnesses missing '+k)
  records.append({'axis':k,'class':tree[k]['c1_root_class'],'actualEvaluatedVertices':len(points),'actualActualFaceInteriorAndMidEdgeGradeSamples':len(cent),'actualMinMaxVertexGradeM':[float(delta.min()),float(delta.max())],'actualMinMaxFaceSampleGradeM':[float(min(cent)),float(max(cent))],'actualTerrainAboveBelowFaceSampleCounts':[int(np.count_nonzero(np.asarray(cent)>0)),int(np.count_nonzero(np.asarray(cent)<=0))],'actualTerminalNearestEvaluatedMaxErrorM':max(x[0] for x in matched),'actualTerminalEvaluatedHighestGradeM':max(x[1] for x in matched)})
 W.to_mesh_clear();G.to_mesh_clear()
 # Measured contact, not automatically accepted. A misplaced tip or exposed
 # feeder is explicitly reported rather than hidden by a permissive threshold.
 terminal_issues=[r['axis'] for r in records if r['actualTerminalNearestEvaluatedMaxErrorM']>1e-5 or r['actualTerminalEvaluatedHighestGradeM']>0.0005]
 receipt={'species':a.species,'actualStockSHA256':a.stock_sha,'actualSceneSHA256':a.master_sha,'actualNativeFrame':282,'actualEvaluatedWoodRootAxisCount':len(roots),'actualPrimaryAxes':list(primary),'actualTerrainRayCount':len(raycache),'rootAxes':records,'actualTerminalPlacementIssues':terminal_issues,'nativeRendered':False,'visualAcceptance':False}
 if a.png:
  contact=a.report.with_name('actual-mature-root-physical-before-raw-optic.json');need(not contact.exists(),'fresh physical-only receipt before raw optic');contact.write_text(json.dumps({**receipt,'sourceUnchangedAtContactCheckpoint':H(a.master)==a.master_sha,'contactCheckpointOnly':True,'nativeRendered':False},sort_keys=True,indent=2)+'\n')
  need(not a.png.exists() and not a.png.is_symlink(),'fresh optic output')
  sc.camera=bpy.data.objects['C2 root plate close'];cam=sc.camera
  sc.render.resolution_x=360;sc.render.resolution_y=640;sc.render.resolution_percentage=100
  # Literal original lens rays (not reframing): crop existing full render.
  sc.render.use_border=True;sc.render.use_crop_to_border=True;sc.render.border_min_x=.10;sc.render.border_max_x=.95;sc.render.border_min_y=.25;sc.render.border_max_y=.75
  sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_stamp=False;sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.denoising_use_gpu=False
  sc.render.filepath=str(a.png)
  bpy.ops.render.render(write_still=True)
  need(a.png.is_file(),'actual same-ray PNG missing')
  receipt.update({'nativeRendered':True,'imageSHA256':H(a.png),'imageBytes':a.png.stat().st_size,'rayCameraMatrix':[list(x) for x in cam.matrix_world],'rayCameraLensMM':cam.data.lens,'originalFullRaster':[360,640],'rayBorder':[.10,.95,.25,.75],'cpuSamples':8,'rawCyclesNoDenoising':True,'actualOpticLimit':'Raw eight-sample native Cycles image, no denoising because actual OIDN exceeded original resource cap; diagnostic noise possible; no quality claim','sameRayImageMustBeVisuallyReviewed':True})
 need(H(a.master)==a.master_sha and H(a.stock)==a.stock_sha,'original files changed')
 receipt.update({'sourceUnchanged':True,'actualRootContactMeasurementsAreNotArtAcceptance':True,'wallSeconds':round(time.monotonic()-t0,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 need(not a.report.exists(),'fresh receipt');a.report.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print('RECONSTRUCTED_ROOT_PHYSICAL',json.dumps({'species':a.species,'rays':len(raycache),'terminal_issues':terminal_issues,'actual_receipt_sha256':H(a.report),'rendered':bool(a.png)}),flush=True)
if __name__=='__main__':main()
