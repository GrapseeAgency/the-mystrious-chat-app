#!/usr/bin/env python3
"""One actual native isolated existing bough. Never save scene; never rerun full failed portrait."""
from pathlib import Path
import argparse,hashlib,json,importlib.util,os,resource,sys,time
from collections import Counter,defaultdict
import numpy as np
import bpy,_cycles
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent;stockdir=D/'native-open-lamina-readiness-v3'
STEM='Copper-Beech-Cambial-Rootplate-C2-5-1-Open-Lamina'
COMPACT='1858eb36be8ba20019ec936afd24c0f2cfbf7fc221187dedf4003821fbca4a18'
BIND='92c83a1822c4cfac45173fbaa789b16b648256efdda3e047b1d07305e8b3dcd3'
INSPECT='ced6dcd6f53f68165a09772879a8b8f7d0b3384aa3f13e3daf898b9e8f420b9e'
SOURCE='3f3b7df32ae857cea3858225edc912156bc37f37695f27ff1ca22f77d9cdaf2e'
SELECTION='54b961475271567acd1266d6385673ded58ebcc811e757c024033f724633ef2d'
FAIL='3d999d177ab0e55a6a465a05aa40b0ce0f3f66525946716b20fa0291d030cba1'
def need(x,m):
 if not x:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
I=lambda x:hashlib.sha256(np.asarray(x,dtype='<i4').tobytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('--detail-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--execution',choices=('BOUNDED_COPPER_ISOLATED_EXISTING_BOUGH_F470_ONLY',),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);t=time.monotonic()
 source=D/'SOURCE-CHECKPOINT-C2-5-1.json';binding=stockdir/'NATIVE-REOPEN-PINS.json';stock=D/'proof-native-seasonal'/(STEM+'.compact.inspect.json');oldfail=D/'proof-native-seasonal'/(STEM+'.compact.f0470.whole.log');selected=Q/'EXACT-BOUGH-SOURCE-SELECTION.json';detail=Q/'EXACT-BOUGH-LOCAL-DETAIL.json';file=Path(bpy.data.filepath)
 need(bpy.app.version[:3]==(4,3,2) and _cycles.with_openimagedenoise and file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==COMPACT,'exact actual prior compact/stock')
 need(H(source)==SOURCE and H(binding)==BIND and H(stock)==INSPECT and H(oldfail)==FAIL and not (D/'proof-native-seasonal'/(STEM+'.compact.f0470.whole.png')).exists(),'original failed whole scope and actual stock intact')
 need(H(selected)==SELECTION and H(detail)==a.detail_sha256,'exact actual source bough and nearer detail plans');plan=J(selected);local=J(detail);ij=J(stock)
 need(plan['actualIndependentStockSHA256']==INSPECT and local['unchangedBoughSelectionSHA256']==SELECTION and plan['actualLocalCompactSHA256']==COMPACT and ij['sourceSHA256']==COMPACT and ij['sourceUnchanged'] and not ij['actualRendered'],'actual independently proven source and selection')
 need({x['frame'] for x in ij['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651},'actual corrected leaf geometry proof')
 need(a.report.parent==Q/'output' and a.out.parent==Q/'output' and a.out.suffix=='.png' and all(not q.exists() and not q.is_symlink() for q in (a.report,a.out)),'fresh isolated study output only')
 oldprobe=stockdir/'probe_seasonal_stock.py';need(H(oldprobe)=='b3aa941aa5e34954bb60f6b9fdf1eb348ebbe65546500ab48b97750880711fd6','reuse exact earlier proven native numerical and metadata-safe code')
 spec=importlib.util.spec_from_file_location('exact_stock_native_helper',oldprobe);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 scene=bpy.context.scene;need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'actual current original clock and camera')
 need(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'portable native source')
 scene.frame_set(470);bpy.context.view_layer.update()
 ids=np.asarray(plan['sourceActualSupportOrdinals'],dtype='<i4');need(I(ids)==plan['sourceActualSupportOrdinalsSHA256'] and len(set(ids))==plan['sourceSubtreeActualAxisCount'],'exact complete existing subtree')
 proof={};clones={};originals=set();groupfields=[];twig_owner=None
 for name,q in plan['groups'].items():
  ob=bpy.data.objects['Attachment cloud • '+name];m=ob.data
  need(name.startswith('adult spray ') and ob.type=='MESH' and m.shape_keys is None and len(m.vertices)==q['oldAllRowCount'] and np.allclose(np.asarray(ob.matrix_world),np.eye(4),rtol=0,atol=1e-7),'same original native mature point cloud')
  ordinals=old.point_attr(m,'Support axis ordinal','FLOAT');need(np.all(ordinals==np.floor(ordinals)),'actual exact saved support ordinals')
  mask=np.isin(ordinals,ids);idx=np.flatnonzero(mask);xyz=old.native_cloud_xyz(ob)
  need(len(idx)==q['actualSourceSelectedRows'] and I(idx)==q['selectedOriginalRowIndicesSHA256'] and F(xyz[idx])==q['selectedActualOldNativeStoragePointSHA256'],'actual exact saved source physical bough point selection')
  if name==local['actualPriorMatureLeafSprayGroup']:
   i=local['actualPriorMatureLeafSprayRow'];need(mask[i] and np.array_equal(xyz[i],np.asarray(local['actualSourceSpraySeatWorldM'],dtype='<f4')),'actual native local visible twig leaf source point')
   twig_owner=int(ordinals[i])
  start=old.point_attr(m,'Start frame','FLOAT');ex=old.point_attr(m,'Exit frame','FLOAT');size=old.point_attr(m,'Specimen scale','FLOAT');op=old.point_attr(m,'Open span','FLOAT');close=old.point_attr(m,'Senescence span','FLOAT')
  need(np.all(470>=start[idx]+op[idx]) and np.all(470<=ex[idx]-close[idx]),'actual selected previous full open nondemise tissue')
  # New transient clone and mesh; no original datablock geometry changed.
  # The original object is disabled only in this unsaved view and clone
  # retains its exact transform and node graph plus input point filtering.
  clone=ob.copy();clone.data=m.copy();clone.name='Isolated source bough | '+name;scene.collection.objects.link(clone)
  at=clone.data.attributes.new(name='Proof exact isolated bough keep',type='BOOLEAN',domain='POINT');need(len(at.data)==len(mask),'actual transient input selection attribute')
  at.data.foreach_set('value',mask)
  mod=[x for x in clone.modifiers if x.type=='NODES'];need(len(mod)==1,'actual existing original tissue GN modifier')
  tree=mod[0].node_group.copy();mod[0].node_group=tree
  setpos=[n for n in tree.nodes if n.bl_idname=='GeometryNodeSetPosition' and n.label=='Shared current-year wind field'];need(len(setpos)==1 and len(setpos[0].inputs['Geometry'].links)==1,'same existing untouched wind path')
  sock=setpos[0].inputs['Geometry'];ln=sock.links[0];fromsock=ln.from_socket;need(fromsock.node.bl_idname=='NodeGroupInput','original pre-instance raw point geometry path')
  tree.links.remove(ln);attr=tree.nodes.new('GeometryNodeInputNamedAttribute');attr.data_type='BOOLEAN';attr.inputs['Name'].default_value='Proof exact isolated bough keep'
  inv=tree.nodes.new('FunctionNodeBooleanMath');inv.operation='NOT';delete=tree.nodes.new('GeometryNodeDeleteGeometry');delete.domain='POINT';delete.mode='ALL'
  tree.links.new(attr.outputs['Attribute'],inv.inputs[0]);tree.links.new(inv.outputs[0],delete.inputs['Selection']);tree.links.new(fromsock,delete.inputs['Geometry']);tree.links.new(delete.outputs['Geometry'],sock)
  originals.add(ob.name);ob.hide_render=True;ob.hide_viewport=True
  clone.hide_viewport=False;clone.hide_render=False
  clones[clone.name]=name
  w=old.mature_expected_wind_position(xyz[idx],470,21.6);grid=defaultdict(list);tol=.00030
  for ii,row in enumerate(w):grid[tuple(np.floor(row/tol).astype(int))].append(ii)
  proof[name]={'xyz':w,'stage':np.full(len(w),10,int),'scale':size[idx],'grid':grid,'used':set(),'counts':Counter(),'expectedCounts':Counter({10:len(idx)}),'maxPositionErrorM':0.}
  groupfields.append({'realGroup':name,'actualSourceSelectedExistingSprayPoints':len(idx),'actualExcludedPriorSprayPoints':len(xyz)-len(idx),'actualOriginalNativeSelectedPointSHA256':F(xyz[idx]),'actualOriginalIndicesSHA256':I(idx)})
 need(twig_owner is not None and twig_owner in ids,'actual local leaf owner in same physical subtree')
 # Source twig collar must be near actual independently verified mature
 # native wood vertices. Raw mature shape data, not a fabricated model.
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];need(not wood.hide_render and wood.data.shape_keys,'all original native wood remains present')
 wm=wood.data;wg=old.point_attr(wm,'Support axis ordinal','FLOAT');pp=np.empty(len(wm.vertices)*3,dtype='<f4');wm.shape_keys.key_blocks[-1].data.foreach_get('co',pp);p0=pp.reshape(-1,3)[wg==twig_owner]
 need(len(p0)>0,'actual selected physical native twig vertices')
 dist=float(np.min(np.linalg.norm(p0-np.asarray(local['actualWitnessTwigRootWorldM'],float),axis=1)))
 need(dist<max(.15,2.8*local['actualSourceTwigRootRadiusM']),'actual selected twig origin close to actual native wood surface')
 # Actual evaluated native instances in filtered scene; must be exact
 # selected full previous donor shape, scale and original wind location.
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for inst in dg.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  pn=inst.parent.original.name
  need(pn not in originals,'original unfiltered old adult cloud still evaluated')
  if pn not in clones:continue
  old.retention_match_actual(inst,clones[pn],proof)
 matches=old.retention_finish(proof);n=sum(x['actualMatchedLiveOriginalPoints'] for x in matches.values())
 need(n==plan['sourceSelectedSprayPoints']==349 and sum(v['actualExcludedPriorSprayPoints'] for v in groupfields)==26606,'actual exact complete isolated one real bough leaf set')
 # New unsaved macro view of same actual twig and real attached spray.
 cam=local['temporaryDistinctNearPhysicalCamera'];aim=Vector(cam['aimM']);eye=Vector(cam['eyeM']);data=bpy.data.cameras.new('Temporary isolated source bough detail');o=bpy.data.objects.new('Temporary exact physical bough camera, not main',data);scene.collection.objects.link(o);o.location=eye;o.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();data.lens=cam['lensMM'];data.sensor_fit='VERTICAL';data.sensor_height=cam['sensorHeightMM'];data.clip_start=.005;data.dof.use_dof=True;data.dof.aperture_fstop=9.;data.dof.focus_distance=(aim-eye).length;scene.camera=o
 need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8','same original CPU OIDN quality')
 scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.use_border=False;scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
 tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==a.out.parent and tmp.is_dir(),'original guarded private temp')
 rawpath=tmp/'isolated-bough-native.png';scene.render.filepath=str(rawpath)
 bpy.ops.render.render(write_still=True)
 raw=rawpath.read_bytes();safe,idat,raster=old.clean_png(raw)
 with a.out.open('xb') as h:h.write(safe)
 need(H(file)==COMPACT and H(stock)==INSPECT and H(oldfail)==FAIL,'unchanged actual original native and failed whole evidence')
 report={'kind':'actual isolated existing bough native close study only, not whole','sourceSHA256':COMPACT,'sourceUnchanged':True,'originalFullWholeFailureSHA256':FAIL,'priorActualStockSHA256':INSPECT,'actualSourceSelectionSHA256':SELECTION,'actualDetailPlanSHA256':a.detail_sha256,'actualBough':plan['actualSourceSelectedBough'],'actualTwig':local['actualWitnessTwig'],'actualTwigOwnerAxisOrdinal':twig_owner,'actualNearestNativeWoodVertexToSourceTwigOriginM':dist,'actualSelectedNativeSprayPoints':n,'actualSelectedTrueNativeFullSizedBlades':10*n,'actualHiddenOutsideBoughAdultSprayPoints':26606,'actualNativeNoScaleOrTopologySubstitution':True,'actualOriginalMainWoodVisible':True,'actualFilteredGroups':groupfields,'actualNativeSelectedInstanceMatches':matches,'actualRendered':True,'renderedFrame':470,'shot':'isolated-bough-local-detail','resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN RGB_ALBEDO_NORMAL','temporaryCameraNotSaved':cam,'pngSHA256':H(a.out),'pngCriticalOnlyRGB8':True,'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'wallSeconds':round(time.monotonic()-t,3),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'notWholeTreeOrCameraEquivalence':True,'nonselectedMatureCanopyDeliberatelyHiddenAndLightingOcclusionDiffer':True,'noSaveOfScene':True}
 with a.report.open('x') as h:json.dump(report,h,indent=2,sort_keys=True);h.write('\n')
if __name__=='__main__':main()
