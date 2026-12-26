#!/usr/bin/env python3
"""Current actual evaluated source root and terrain triangle excerpt, with one exact temporary mature source pose edit,
original current camera projection, separate clear clay diagnostic.
No OIDN, no original environment materials or optics acceptance.
Input original source is read-only; only a transient reduced native scene
is rendered. No full source visibility/image rerun.
"""
from pathlib import Path
import argparse,hashlib,json,struct,zlib,time,resource,sys
import numpy as np
import bpy
from mathutils import Vector,Matrix
Q=Path(__file__).resolve().parent;D=Q.parent
STEM='Copper-Beech-Cambial-Rootplate-C2-11-1-Physical-Root-Aperture-Receipt-Key-Fix'
TOKEN='BOUNDED_C2111_MATURE_INTEGRATED_BASAL_F282_LITERAL_AFTER_ONLY'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x,dtype='<f4'):return hashlib.sha256(np.asarray(x,dtype=dtype).tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def extract(o,dep,rad,height):
 ev=o.evaluated_get(dep);m=ev.to_mesh()
 try:
  assert np.allclose(np.asarray(ev.matrix_world),np.eye(4),rtol=0,atol=1e-7),'exact old native world source geometry frame'
  V=np.empty(3*len(m.vertices),dtype='<f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3);m.calc_loop_triangles();T=np.fromiter((j for t in m.loop_triangles for j in t.vertices),dtype='<i4',count=3*len(m.loop_triangles)).reshape(-1,3)
  # Copy only intact actual original evaluated native triangles, never
  # reconstruct or approximate root/soil surfaces. The camera crop is
  # smaller than this deliberately padded physical excerpt.
  W=V[T];radial=np.linalg.norm(W[:,:,:2],axis=2);ok=(radial.max(1)<=rad)
  if height is not None:ok &= (W[:,:,2].max(1)<=height)
  row=np.flatnonzero(ok);ids=np.unique(T[row]);A=V[ids].copy();tri=np.searchsorted(ids,T[row]);assert np.array_equal(A[tri],V[T[row]])
  # Verify boundary edges created by excerpt, not original boundaries.
  # All selected triangle vertices are from actual original native mesh.
  ed=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1)
  e0,c0=np.unique(ed,axis=0,return_counts=True)
  ed1=np.sort(np.concatenate((T[row][:,[0,1]],T[row][:,[1,2]],T[row][:,[2,0]])),axis=1)
  e1,c1=np.unique(ed1,axis=0,return_counts=True)
  code=e0[:,0].astype('<i8')*len(V)+e0[:,1].astype('<i8');c1code=e1[:,0].astype('<i8')*len(V)+e1[:,1].astype('<i8');idx=np.searchsorted(code,c1code);assert np.array_equal(code[idx],c1code);new_boundary=e1[c1<c0[idx]].astype('<i4').reshape(-1,2)
  return A,tri,ids,row,V[new_boundary],{'actualOriginalAllNativeEvaluatedVertexCount':len(V),'actualOriginalAllNativeEvaluatedTriangleCount':len(T),'actualCopiedNativeVertexCount':len(A),'actualCopiedNativeTriangleCount':len(tri),'actualOriginalNativeVertexIDsSHA256':F(ids,'<i4'),'actualOriginalNativeTriangleIDsSHA256':F(row,'<i4'),'actualCopiedNativeWorldVertexDataSHA256':F(A),'actualExactRemappedNativeTriangleDataSHA256':F(tri,'<i4'),'actualSourceExcerptNewCutEdgeCount':len(new_boundary)}
 finally:ev.to_mesh_clear()
def native_camera_data(cam):
 d=cam.data;return {'matrix':[list(v) for v in cam.matrix_world],'lens':d.lens,'sensor_width':d.sensor_width,'sensor_height':d.sensor_height,'sensor_fit':d.sensor_fit,'shift_x':d.shift_x,'shift_y':d.shift_y,'clip_start':d.clip_start,'clip_end':d.clip_end,'type':d.type}
def make_mesh(sc,name,V,T,color):
 m=bpy.data.meshes.new(name);m.from_pydata(V.tolist(),[],T.tolist());m.update()
 assert len(m.vertices)==len(V) and len(m.polygons)==len(T)
 arr=np.empty(len(V)*3,dtype='<f4');m.vertices.foreach_get('co',arr);assert F(arr.reshape(-1,3))==F(V)
 assert np.array_equal(np.asarray([tuple(p.vertices) for p in m.polygons],dtype=int),T)
 ma=bpy.data.materials.new(name+' neutral diagnostic only');ma.use_nodes=True;bs=ma.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1.);bs.inputs['Roughness'].default_value=.85;bs.inputs['Specular IOR Level'].default_value=.20;m.materials.append(ma);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);return o
def illuminate(sc,name,location,target,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=Vector(location);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 z=J(Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-POLICY.json');file=Path(bpy.data.filepath);stock=D/'proof-native-physical-root-v11-1'/(STEM+'.compact.inspect.json')
 assert file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==z['actualCurrentC2111NativeCompactSHA256'] and H(stock)==z['actualCurrentIndependentNativeStockSHA256'] and bpy.app.version[:3]==(4,3,2)
 assert a.out.parent==a.report.parent==D/'proof-native-c2111-mature-integrated-basal-f282-literal-comparison-v1' and all(not p.exists() and not p.is_symlink() for p in (a.out,a.report))
 old=bpy.context.scene;cam=bpy.data.objects[z['actualOriginalCameraName']];assert old.camera.name=='Main lifecycle portrait'
 eye=Vector(z['actualOriginalNativeRootCameraEyeM']);aim=Vector(z['actualOriginalNativeRootCameraAimM']);assert (cam.location-eye).length<1e-5 and abs(cam.data.lens-z['actualOriginalNativeRootCameraLensMM'])<1e-6
 old.frame_set(282);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();camera=native_camera_data(cam)
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];soil=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground']
 V,T,vertex_ids,_,cut,wr=extract(wood,dep,z['actualLiteralNativeWoodVertexExtractionMaxRadialM'],z['actualLiteralNativeWoodVertexExtractionMaxHeightM'])
 # Verify actual all 708 physical correction vertices are inside the literal current native excerpt. No geometry proxy.
 localpol=D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json';assert H(localpol)==z['actualCurrentRootPhysicalPolicySHA256'];rp=J(localpol);ids=np.asarray(rp['actualSourceLocalOriginalVertexIndices'],int);assert len(ids)==708 and np.isin(ids,vertex_ids).all()
 prior=D.parent/'revision-c2-11-physical-root-aperture-local-continuity/native-physical-root-stock-v11-ready';wfile=prior/'EXACT-ACTUAL-ROOT-EVALUATION-WITNESSES.json';assert H(wfile)==z['actualC211ExactMatureNativeDerivedWitnessSHA256'];w=J(wfile)['actualSourceDateWitnesses']['282.0'];csv=prior/w['file'];assert H(csv)==w['sha256']==z['actualC211ExactMatureNativeDerivedWitnessF282CSV_SHA256'];a0=np.loadtxt(csv,dtype='f8',delimiter=',',ndmin=2);ii=a0[:,0].astype(int);p0=np.searchsorted(ii,ids);p1=np.searchsorted(vertex_ids,ids);assert np.array_equal(ii[p0],ids) and np.array_equal(vertex_ids[p1],ids)
 err=float(np.max(np.linalg.norm(V[p1].astype(float)-a0[p0,4:7].astype('<f4').astype(float),axis=1)));assert err<4e-6,'actual current native excerpt corrected root coordinates match physically proven original source'
 wr.update({'actualCurrentAll708PhysicalCorrectionVerticesInLiteralExcerpt':True,'actualCurrentNativeCorrectedRootSourceMaxPositionErrorM':err,'actualCurrentCorrectedSourceVerticesSHA256':F(V[p1]),'actualCurrentCorrectedOriginalIndexedSourceRowsSHA256':F(ids,'<i4')})

 # Before geometry was actually evaluated from the exact stock and matched
 # the earlier literal source witness. Bind old published local PNG receipt;
 # only alter the exact final stored shape key in this in-memory diagnostic.
 old_receipt=D/'proof-native-c2111-current-root-literal-geometry-v2'/(STEM+'.f0282.literal-root-geometry.json')
 old_png=old_receipt.with_suffix('.png');assert H(old_receipt)==z['actualOriginalBeforeLiteralReceiptSHA256'] and H(old_png)==z['actualOriginalBeforeLiteralPNGSHA256']
 prev=J(old_receipt);assert prev['actualOriginalSourceFrame']==282 and prev['actualOriginalCameraProjectionData']==camera
 before=prev['actualLiteralCurrentNativeWoodExcerpt']
 for k in ('actualOriginalNativeVertexIDsSHA256','actualOriginalNativeTriangleIDsSHA256','actualCopiedNativeWorldVertexDataSHA256','actualExactRemappedNativeTriangleDataSHA256'):
  assert wr[k]==before[k],('exact same native before literal extraction',k)
 fixture=D/'next-basal-cambial-flare-native-source-survey-v1/MATURE-V3-F282-LITERAL-DIAGNOSTIC-FIXTURE.json'
 csv=fixture.with_name('ACTUAL-MATURE-V3-F282-BASAL-LITERAL-SOURCE-AND-WIND-FIXTURE.csv')
 assert H(fixture)==z['actualMatureCandidateDiagnosticFixtureSHA256'];p0=J(fixture);assert H(csv)==p0['actualCSVSHA256']==z['actualMatureCandidateDiagnosticCSVSHA256'] and p0['actualWholeLifeHeldOtherSourceFrames']==[169,254]
 a1=np.loadtxt(csv,delimiter=',',dtype='f8',ndmin=2);scope=a1[:,0].astype(int);assert len(scope)==len(np.unique(scope))==p0['actualScopeRows']==1416
 f0=a1[:,1:4].astype('<f4');f1=a1[:,4:7].astype('<f4');w0=a1[:,7:10].astype('<f4');w1=a1[:,10:13].astype('<f4')
 assert F(f0)==p0['actualOldOriginalScopeSHA256'] and F(f1)==p0['actualNewCandidateScopeSHA256'] and F(w0)==p0['actualOldDeformedScopeSHA256'] and F(w1)==p0['actualNewDeformedScopeSHA256']
 p2=np.searchsorted(vertex_ids,scope);assert np.array_equal(vertex_ids[p2],scope)
 e0=float(np.max(np.linalg.norm(V[p2].astype(float)-w0.astype(float),axis=1)));assert e0<4e-6,('actual current native deformed source error',e0)
 def get_key(k):
  a=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',a);return a.reshape(-1,3)
 kb=wood.data.shape_keys.key_blocks;assert len(kb)==23
 before_key_hashes=[F(get_key(k)) for k in kb]
 r=J(stock)['actualNewStoredShapeHashesByDate'];assert before_key_hashes==[r[str(f)] for f in sorted(map(int,r))]
 k=kb[-1];source=get_key(k);assert len(source)==p0['actualOriginalF282ShapeKeyCount'] and F(source)==p0['actualOriginalF282WholeKeySHA256'] and np.array_equal(source[scope],f0)
 source[scope]=f1;assert F(source)==p0['actualTemporaryMatureCandidateF282WholeKeySHA256'];k.data.foreach_set('co',source.reshape(-1));wood.data.update();wood.data.shape_keys.update_tag()
 after_key_hashes=[F(get_key(k0)) for k0 in kb];assert before_key_hashes[:-1]==after_key_hashes[:-1] and after_key_hashes[-1]==p0['actualTemporaryMatureCandidateF282WholeKeySHA256']
 old.frame_set(282);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();assert native_camera_data(cam)==camera
 V1,T1,vertex_ids1,_,cut1,wr1=extract(wood,dep,z['actualLiteralNativeWoodVertexExtractionMaxRadialM'],z['actualLiteralNativeWoodVertexExtractionMaxHeightM'])
 assert np.array_equal(vertex_ids1,vertex_ids) and np.array_equal(T1,T),'same exact original source excerpt connectivity'
 e1=float(np.max(np.linalg.norm(V1[p2].astype(float)-w1.astype(float),axis=1)));assert e1<4e-6,('actual native new mature candidate deformed host position error',e1)
 other=np.ones(len(V),bool);other[p2]=False;assert np.array_equal(V[other],V1[other]),'all nonselected original literal evaluated native positions exactly retained'
 wr1.update({'actualBeforeOriginalLiteralReceiptSHA256':H(old_receipt),'actualBeforeOriginalLiteralPNGSHA256':H(old_png),'actualOldDeformedScopeMaxPositionErrorM':e0,'actualNewMatureCandidateDeformedScopeMaxPositionErrorM':e1,'actualSelectedOriginalSourceVertexCount':len(scope),'actualAllOther22OriginalNativeShapeKeysExact':True,'actualOtherLiteralVertexPositionsExact':int(other.sum()),'actualOriginalSameSourceExcerptConnectivity':True,'actualBeforeStoredMatureSourceSHA256':before_key_hashes[-1],'actualTemporaryCandidateStoredMatureSourceSHA256':after_key_hashes[-1],'actualSourceWholeLifeStillHeldFrames':[169,254],'actualMatureOnlyNativeCandidateTemporaryPoseNotSaved':True})
 V,T,cut,wr=V1,T1,cut1,wr1
 G,U,_,_,gcut,gr=extract(soil,dep,z['actualLiteralNativeGroundExtractionMaxRadialM'],None)
 # Actual current native geometry cut edges must not be visible within
 # this original crop unless both original endpoints are truly buried.
 from bpy_extras.object_utils import world_to_camera_view
 se=soil.evaluated_get(dep);border=z['actualNormalizedBorder']
 def verify_edges(cuts,allow_buried):
  outside=buried=0
  for edge in cuts:
   v=[world_to_camera_view(old,cam,Vector(x)) for x in edge]
   inside=max(x.x for x in v)>=border[0] and min(x.x for x in v)<=border[1] and max(x.y for x in v)>=border[2] and min(x.y for x in v)<=border[3] and min(x.z for x in v)>0
   if not inside:outside+=1;continue
   assert allow_buried,'actual diagnostic ground crop should not reveal an excerpt edge'
   for x in edge:
    hit,p0,_,idx=se.ray_cast(Vector((float(x[0]),float(x[1]),40.)),Vector((0.,0.,-1.)),distance=80.);assert hit and idx>=0 and float(x[2])<p0.z-.002,'actual source wood excerpt boundary must not be visible inside original camera crop'
   buried+=1
  return {'actualExcerptCutEdgesOutsideOriginalCrop':outside,'actualExcerptCutEdgesPhysicallyBuriedUnderOriginalTerrain':buried,'actualNoExposedExcerptCutEdgeInsideCrop':True}
 wr.update(verify_edges(cut,True));gr.update(verify_edges(gcut,False))
 print('RARE_TREE_V1 '+json.dumps({'stage':'actual_native_geometry_only_source_excerpt_captured','wood':wr,'ground':gr},sort_keys=True),flush=True)
 # Release original large in-memory scene; original source file remains
 # untouched. Build a separate transient diagnostic from literal captured
 # positions/triangles, reducing actual Cycles allocation drastically.
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.name='Actual Copper mature integrated basal source pose only diagnostic'
 make_mesh(sc,'Literal current evaluated native root and lower stem triangles',V,T,(.47,.43,.39))
 make_mesh(sc,'Literal current actual native terrain excerpt',G,U,(.27,.255,.22))
 C=bpy.data.cameras.new('Original root camera projection diagnostic');o=bpy.data.objects.new('Original root camera projection diagnostic',C);sc.collection.objects.link(o);o.matrix_world=Matrix(camera['matrix'])
 for k in ('lens','sensor_width','sensor_height','sensor_fit','shift_x','shift_y','clip_start','clip_end','type'):setattr(C,k,camera[k])
 C.dof.use_dof=False;sc.camera=o
 world=bpy.data.worlds.new('Neutral geometry-only ambient');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.36,.40,.47,1.);world.node_tree.nodes['Background'].inputs[1].default_value=.45;sc.world=world
 illuminate(sc,'Soft diagnostic geometry key',(2.5,-4.8,6.2),(0.,0.,.3),1150.,4.2)
 illuminate(sc,'Gentle geometry fill',(-4.,-1.3,3.5),(0.,0.,.25),520.,3.)
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.samples=8;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1
 sc.render.resolution_x=360;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1
 sc.render.use_border=True;sc.render.use_crop_to_border=True;b=z['actualNormalizedBorder'];sc.render.border_min_x=b[0];sc.render.border_max_x=b[1];sc.render.border_min_y=b[2];sc.render.border_max_y=b[3]
 sc.render.film_transparent=False;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.use_stamp=False;sc.view_settings.view_transform='AgX'
 sc.render.filepath=str(a.out)+'.internal';internal=Path(str(a.out)+'.internal.png');assert not internal.exists()
 bpy.ops.render.render(write_still=True)
 raw=internal.read_bytes();assert len(raw)<8*1024**2 and raw.startswith(bytes.fromhex('89504e470d0a1a0a'));off=8;safe=bytearray(raw[:8]);idat=bytearray()
 while off<len(raw):
  n=struct.unpack_from('>I',raw,off)[0];k=raw[off+4:off+8];end=off+12+n;assert end<=len(raw) and zlib.crc32(raw[off+4:end-4])==struct.unpack_from('>I',raw,end-4)[0]
  if off==8:assert k==b'IHDR' and struct.unpack_from('>IIBBBBB',raw,off+8)==(272,240,8,2,0,0,0)
  if k in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[off:end])
  if k==b'IDAT':idat.extend(raw[off+8:end-4])
  off=end
  if k==b'IEND':break
 assert off==len(raw) and len(zlib.decompress(idat))==240*(1+3*272)
 with a.out.open('xb') as f:f.write(safe)
 internal.unlink();assert H(file)==z['actualCurrentC2111NativeCompactSHA256']
 out={'kind':'Actual f282 temporary mature integrated basal source pose, same-camera literal native clay diagnostic only; whole-life source held, no original material/lighting or seasonal optic','actualInputNativeSourceSHA256':H(file),'actualNativeStockSHA256':H(stock),'actualOriginalSourceFrame':282,'actualOriginalCameraProjectionData':camera,'actualLiteralCurrentNativeWoodExcerpt':wr,'actualLiteralCurrentNativeGroundExcerpt':gr,'actualTransientDiagnosticSceneNoSourceSaved':True,'actualWholeLifecycleSourceHeld':True,'actualOnlyMatureF282TemporarySourcePoseChanged':True,'actualOriginalMasterHashUnchanged':True,'actualReducedCPU8SamplesNoOIDN':True,'actualSeparateNeutralClayMaterialLightingDOFOff':True,'actualNotFullNativeTreeOrOriginalArtRender':True,'actualNativeCropPixels':[272,240],'actualSafePNGSHA256':H(a.out),'actualRawPNGSHA256':hashlib.sha256(raw).hexdigest(),'actualCriticalOnlyPNGOriginalIDAT':True,'actualProcessPeakRSSKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'actualWallSeconds':round(time.monotonic()-start,3)}
 with a.report.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write(chr(10))
if __name__=='__main__':main()
