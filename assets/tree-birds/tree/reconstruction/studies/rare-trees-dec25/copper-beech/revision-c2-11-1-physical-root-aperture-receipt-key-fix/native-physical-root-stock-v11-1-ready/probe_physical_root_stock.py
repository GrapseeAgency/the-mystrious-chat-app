#!/usr/bin/env python3
"""Independent stock readback of the exact unchanged entire native source and
current real local root geometry. Eight bounded actual evaluated native
dates, actual native triangles and old independently read native-derived
reference source. No render, source/camera mutation or save."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,resource,sys,time
import numpy as np
import bpy
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent;STEM='Copper-Beech-Cambial-Rootplate-C2-11-1-Physical-Root-Aperture-Receipt-Key-Fix'
ANCESTOR=D.parent/'revision-c2-11-physical-root-aperture-local-continuity';WQ=ANCESTOR/'native-physical-root-stock-v11-ready'
EX='BOUNDED_EXACT_C2111_PHYSICAL_ROOT_STOCK_INSPECT_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 spec=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def coords(seq):
 x=np.empty(len(seq)*3,dtype='<f4');seq.foreach_get('co',x);return x.reshape(-1,3)
def maxabs(x):return float(np.max(np.abs(x)))
def contact_pairs(v,T,local,S):
 # Each candidate is an actual loop triangle, not guessed triangulation.
 # Adjacent shared vertices are expected physical union, exactly as source.
 a=v[T];mi=a.min(1);ma=a.max(1);ll=mi[local].min(0);hh=ma[local].max(0);near=np.flatnonzero(((mi<=hh+1e-9)&(ma>=ll-1e-9)).all(1))
 P=[]
 for i in range(0,len(local),48):
  l=local[i:i+48];u,q=np.nonzero(((mi[l,None]<=ma[near][None]+1e-9)&(ma[l,None]>=mi[near][None]-1e-9)).all(2));u=l[u];q=near[q];keep=~np.any(T[u,:,None]==T[q,None,:],axis=(1,2))
  if keep.any():P.append(np.sort(np.column_stack((u[keep],q[keep])),axis=1))
 if not P:return np.empty((0,2),dtype=int),set()
 p=np.unique(np.concatenate(P),axis=0);k=S.exact_sat(a[p[:,0]].astype('f8'),a[p[:,1]].astype('f8'),eps=1e-9);return p,set(map(tuple,p[k].tolist()))
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(EX,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 bind=Q/'NATIVE-PHYSICAL-ROOT-PINS.json';need(H(bind)==a.pins_sha256,'exact actual local source binding');b=J(bind)
 file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==b['compactSHA256'] and bpy.app.version[:3]==(4,3,2) and a.report.parent==D/'proof-native-physical-root-v11-1' and not a.report.exists(),'fresh actual exact native stock source')
 pol=D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json';W=WQ/'EXACT-ACTUAL-ROOT-EVALUATION-WITNESSES.json';need(H(pol)==b['actualRootPolicySHA256'] and H(W)==b['sourceNativeEvalWitnessesSHA256'],'exact original source physics and sample closure');R=J(pol);X=J(W)
 sys.path.insert(0,str(D/'src'));import parent_scene_source_inventory as I
 S=mod(ANCESTOR/'proof/root_collar_fairing.py');need(H(ANCESTOR/'proof/root_collar_fairing.py')==b['sourceNativeEvalSATScriptSHA256'],'same original native-derived strict triangle SAT')
 sc=bpy.context.scene;need(sc.camera.name=='Main lifecycle portrait' and sc.frame_start==1 and sc.frame_end==672 and sc.frame_current==1 and sc.render.fps==24 and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images),'same exact original camera/clock and all self-contained')
 au=D/'deliver'/(STEM+'.author.json');need(H(au)==b['actualAuthorReceiptSHA256'],'actual native author');A=J(au);z=A['model']['actualCurrentThreePhysicalRootApertureContinuity']
 whole=I.snapshot();wholehash=I.jhash(whole);need(wholehash==b['expectedCurrentNativeInventorySHA256']==z['actualCurrentExpectedPhysicalRootNativeInventorySHA256'],'actual independent reopened whole Blender scene mesh fields, every shape key, actions/objects/source node graphs/material/camera exact');del whole
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;idx=np.asarray(R['actualSourceLocalOriginalVertexIndices'],int);N=221272
 need(len(m.vertices)==N and len(idx)==708 and len(m.shape_keys.key_blocks)==23 and np.allclose(np.asarray(wood.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual original indexed wood retained, world source coordinates')
 dates=R['actualOriginalDates'];rd={str(d):F(coords(k.data)) for d,k in zip(dates,m.shape_keys.key_blocks)};need(rd==R['actualNewFullSourceGeometrySHA256ByDate'],'actual independently reopened 23 full current native source geometry hashes exact')
 terra=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];tm=terra.data;need(F(coords(tm.vertices))==R['actualExactPriorNativeTerrainVerticesSHA256'],'actual unchanged real native triangulated garden grade')
 need(np.allclose(np.asarray(terra.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual original terrain source world transform')
 res=[]
 for frame,x in sorted(X['actualSourceDateWitnesses'].items(),key=lambda q:float(q[0])):
  f=float(frame);p=WQ/x['file'];need(H(p)==x['sha256'],'exact original actual-native-derived old/current vertex fixture');table=np.loadtxt(p,dtype='f8',delimiter=',',ndmin=2);ids=table[:,0].astype(int);old=table[:,1:4].astype('<f4');want=table[:,4:7].astype('<f4');need(len(ids)==x['actualSourceVertices'] and len(set(ids))==len(ids) and F(old)==x['actualOldCoordinatesSHA256'] and F(want)==x['actualNewCoordinatesSHA256'],'exact sampled source wind/geometry coordinates')
  sc.frame_set(int(math.floor(f)),subframe=float(f-math.floor(f)));bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();need(abs(float(sc.frame_current_final)-f)<.00012,'actual fractional source clock')
  ob=wood.evaluated_get(dep);me=ob.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
  try:
   need(me and len(me.vertices)==N,'actual native original indexed physical wood points')
   V=coords(me.vertices);err=float(np.max(np.linalg.norm(V[ids].astype('f8')-want.astype('f8'),axis=1)));need(err<X['actualNativeSourceCoordinateToleranceM'],'actual native physical windy wood agrees with independently reconstructed true source coordinates');me.calc_loop_triangles()
   tt=np.empty(len(me.loop_triangles)*3,dtype='i4');me.loop_triangles.foreach_get('vertices',tt);tt=tt.reshape(-1,3);loc=np.flatnonzero(np.isin(tt,idx).any(1));need(len(loc)>0,'actual local welded root indexed triangles exist')
   # Conservative actual old/new bounding of local native triangles. Actual
   # native current coordinates for every unchanged source row: no source
   # approximation is used for common old vertices. For changed local rows,
   # prior positions are independently derived exact native source + wind.
   oldV=V.copy();changed=np.any(old!=want,axis=1);oldV[ids[changed]]=old[changed]
   cur,now=contact_pairs(V,tt,loc,S);prior,prev=contact_pairs(oldV,tt,loc,S)
   paired=np.unique(np.r_[tt[cur.ravel()].ravel(),tt[prior.ravel()].ravel(),tt[loc].ravel()]);need(np.isin(paired,ids).all(),'actual old/new native evaluated triangle contact candidates are contained by conservative source witness geometry')
   bad=now-prev;need(not bad,'actual new native local triangle crossing vs exact original native-derived prior reference: '+str(sorted(bad)[:4]))
   # Actual terrain polygon rays, including original terminal root occlusion.
   ground=terra.evaluated_get(dep);rays={}
   for name,r in X['actualRootSourceVertices'].items():
    i=np.asarray(r['actualLocalCollarAndShaftSourceVertices'],int);k=np.asarray(r['actualOriginalTerminalSourceVertices'],int);clear=[];term=[]
    for target,ls in ((i,clear),(k,term)):
     for vx,vy,vz in V[target]:
      hit,q,_,ix=ground.ray_cast(Vector((float(vx),float(vy),40.)),Vector((0.,0.,-1.)),distance=80.);need(hit and ix>=0,'actual native original root grade ray');ls.append(float(vz-q.z))
    prevgrade=x['actualNewSourceRootGrade'][name];mi=min(clear);ma=max(clear);mt=max(term);need(abs(mi-prevgrade['newSourceMinimumTrueGradeM'])<.0005 and abs(ma-prevgrade['newSourceMaximumTrueGradeM'])<.0005 and abs(mt-prevgrade['originalTerminalMaxTrueGradeM'])<.0005 and mt<0,'actual native true grade matches prior exact native source terrain, terminal still buried')
    if prevgrade['oldSourceExposedVertexCount'] and prevgrade['oldSourceBuriedVertexCount']:need(mi<0<ma,'actual original exposed-embedded material root transition retained')
    rays[name]={'actualNativeExposedPointCount':sum(v>0 for v in clear),'actualNativeBuriedPointCount':sum(v<0 for v in clear),'actualNativeLocalTrueSoilMinimumM':mi,'actualNativeLocalTrueSoilMaximumM':ma,'actualNativeBuriedOriginalTerminalMaximumM':mt,'actualNativeOriginalTerrainVertexRays':len(clear)+len(term)}
   res.append({'actualFrame':f,'actualLocalNativeTriangleCount':len(loc),'actualNativeFullIndexedTriangleCount':len(tt),'actualOriginalOldReferenceContactPairs':len(prev),'actualCurrentNativeContactPairs':len(now),'actualNewUnintendedNativeContactCountComparedToOldSource':len(bad),'actualComparedChangedLocalSourceRows':int(changed.sum()),'actualNativeWindSourceMaxPositionErrorM':err,'actualNativeRootGradeRays':rays})
   print('actual independent native root triangle and grade frame',f,err,len(prev),len(now),flush=True)
  finally:ob.to_mesh_clear()
 need(H(file)==b['compactSHA256'],'actual original source file unchanged')
 result={'kind':'Exact independent stock of complete current rooted native source; actual eight-date original-index native windy triangle contacts vs exact old native-derived source and real soil rays, not artistic optics','nativeLoaded':True,'nativeRendered':False,'sourceUnchanged':True,'sourceSHA256':H(file),'actualBindingSHA256':a.pins_sha256,'actualCurrentCompleteSceneInventorySHA256':wholehash,'actualAll23NewSourceWoodKeyHashesExact':True,'actualNewStoredShapeHashesByDate':rd,'actualCurrentInheritedOrganGraphsMaterialsClockExact':True,'actualPriorIndependentWholeNativeStockSHA256':b['actualPriorNativeParentStockSHA256'],'actualOriginalAllLifeContinuousRootSourceProofSHA256':b['rootProofSHA256'],'actualNativePhysicalRootDateWitnesses':res,'actualNativeArtOpticsPending':True,'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'wallSeconds':round(time.monotonic()-t,3)}
 with a.report.open('x') as h:json.dump(result,h,indent=2,sort_keys=True);h.write('\n')
if __name__=='__main__':main()
