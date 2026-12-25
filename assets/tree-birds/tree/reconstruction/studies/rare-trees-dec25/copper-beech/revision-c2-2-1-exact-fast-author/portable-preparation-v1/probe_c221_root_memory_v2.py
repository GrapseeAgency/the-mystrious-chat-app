#!/usr/bin/env python3
"""Fresh exact matched f282 root render, reuses actual identical stock inspect.
No source, camera, OIDN quality, native limits or texture changes."""
import argparse,hashlib,importlib.util,json,math,os,resource,sys,time
from pathlib import Path
import bpy,_cycles
R=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
N='Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author'
BIND='e7b283e07c42e0c663775438965683b20df988ae1a563689e12e475d37c1d67e'
INSPECT='085101bfa262a6df6325749a86ce92c6c89392e36d38683317705c56e52fdbe1'
COMPACT='be3f342a32344d413b06f466ef852dcf9d1600d0cad136410bd9a64a56832314'
FAILURE='98328e3e4433f570f3f8728150e6a55665a9986cc7a47b256f78ae91397469c4'
TOKEN='BOUNDED_COPPER_C221_ROOT_MEMORY_V2'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact pinned file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def proc_memory():
 try:
  rows=Path('/proc/self/status').read_text().splitlines()
  return {k:int(x.split()[1]) for x in rows for k in ('VmPeak','VmSize','VmHWM','VmRSS') if x.startswith(k+':')}
 except (OSError,ValueError,IndexError):return {}
def main():
 a0=argparse.ArgumentParser();a0.add_argument('--report',type=Path,required=True);a0.add_argument('--out',type=Path,required=True);a0.add_argument('--execution',choices=[TOKEN],required=True);a=a0.parse_args(sys.argv[sys.argv.index('--')+1:])
 t=time.monotonic();out=R/'proof-native-c221';stem=N+'.compact.f0282.root.memory-v2';expected_png=out/(stem+'.png');expected_report=out/(stem+'.json')
 need(a.out==expected_png and a.report==expected_report and out.is_dir() and not out.is_symlink() and all(not q.exists() and not q.is_symlink() for q in (a.out,a.report)),'fresh separate one-shot memory proposal')
 bp=Q/'NATIVE-REOPEN-PINS.json';ip=out/(N+'.compact.inspect.json');ep=Q/'C221-ROOT-OIDN-FAILURE-MEMORY-EVIDENCE.json'
 need(sha(bp)==BIND and sha(ip)==INSPECT and sha(ep)==FAILURE,'exact actual portable/independent prior inspect/failure proof')
 b=json.loads(bp.read_text());i=json.loads(ip.read_text());file=Path(bpy.data.filepath);need(file==R/'compressed-portable-v1'/(N+'.portable.blend') and sha(file)==COMPACT and file.stat().st_size==b['compactBytes'],'same exact stock native source as actual prior inspect')
 need(bpy.app.version[:3]==(4,3,2) and _cycles.with_openimagedenoise,'same official native renderer and CPU denoiser')
 need(i['sourceSHA256']==COMPACT and i['actualBindingReceiptSHA256']==BIND and i['actualRendered'] is False and i['nativeLoaded'] and i['sourceUnchanged'],'prior actual stock proof did not inspect this exact native source')
 matches=[x for x in i['actualEvaluatedWood'] if x['frame']==282];need(len(matches)==1,'actual independently inspected f282 required')
 pr=matches[0];need(pr['actualEvaluatedPolygonCount']==202816 and pr['evaluatedVertexCount']==221272 and pr['activeFaceEdgeCount']==413840 and pr['boundaryOrNonmanifoldEdges']==pr['orientationErrors']==pr['essentiallyZeroAreaFaces']==0 and {k:v['sha256'] for k,v in pr['actualEvaluatedBarkPointFieldsExact'].items()}==b['expectedBarkFieldsFloat32SHA256'],'actual independently verified matched frame topology/bark proof not exact')
 # Existing exact native helper source only for small saved-data checks
 # and identical output PNG sanitation. Never calls its verify_mesh.
 prior=Q/'probe_c221_neutral_compact.py';need(sha(prior)=='2670795be2f220c98e0574f4fe6eac167d7c8af95c36c00b3ff09bd5624150ee','prior source helper mismatch')
 spec=importlib.util.spec_from_file_location('exact_prior_native_helpers',prior);lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
 scene=bpy.context.scene;need(not bpy.data.libraries and not any(im.source=='FILE' for im in bpy.data.images),'same exact independent native source assets')
 need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'saved original source optics/clock')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data
 need(len(m.vertices)==221272 and len(m.polygons)==205257 and m.shape_keys and len(m.shape_keys.key_blocks)==23,'same saved actual wood roster')
 saved=lib.fields(m,b['expectedBarkFieldsFloat32SHA256']);mats=lib.materials(wood,b['expectedBarkFieldsFloat32SHA256'])
 cam=bpy.data.objects['C2 root plate close'];loc=list(cam.location)
 need(max(abs(x-y) for x,y in zip(loc,i['nativeMatureRootCameraLocationM']))<1e-6 and abs(cam.data.lens-i['nativeMatureRootCameraLensMM'])<1e-6,'exact saved prior actual root camera')
 need(list(cam['source root witness NDC'])==i['sourceRootProjectionWitnessNotPixels'],'same exact prior saved witness')
 # Same frame and camera as originally attempted. No to_mesh, no point
 # propagation duplication, no edge Counters: actual exact source+frame
 # independently stock re-opened and fully verified before this render.
 # Rendering still evaluates the unchanged native scene normally.
 scene.frame_set(282);scene.camera=cam
 actual_clock=[{'material':name,'evaluatedCurve':float(curve.evaluate(282)),'actualNodeSocketValue':float(node.outputs[0].default_value)} for name,node,curve,_ in mats]
 need(all(v['evaluatedCurve']==282. and v['actualNodeSocketValue']==282. for v in actual_clock),'actual native bark curve f282 not correct')
 need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL','same original saved render source quality')
 # EXACT original one-root proof settings, no tiling or seed change.
 scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2
 scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
 tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'private bounded scratch')
 rawpath=tmp/'root-memory-v2.png';scene.render.filepath=str(rawpath);pre=proc_memory()
 print('COPPER_ROOT_MEMORY_V2 '+json.dumps({'stage':'before_actual_render','processMemoryKiB':pre,'priorExactNativeInspectSHA256':INSPECT,'duplicateEvaluatedMeshAuditInThisProcess':False},sort_keys=True),flush=True)
 bpy.ops.render.render(write_still=True);raw=rawpath.read_bytes();safe,idat,raster=lib.clean_png(raw)
 with a.out.open('xb') as h:h.write(safe)
 need(sha(file)==COMPACT,'native source changed')
 report={'kind':'root-memory-v2-one-actual-beauty','actualRendered':True,'nativeLoaded':True,'sourceUnchanged':True,'sourceSHA256':COMPACT,'actualBindingReceiptSHA256':BIND,'actualPriorSeparateNativeF282InspectSHA256':INSPECT,'actualPriorStockF282TopologyProof':{'activeFaces':pr['actualEvaluatedPolygonCount'],'activeEdges':pr['activeFaceEdgeCount'],'vertices':pr['evaluatedVertexCount'],'errorCounts':[pr['boundaryOrNonmanifoldEdges'],pr['orientationErrors'],pr['essentiallyZeroAreaFaces']]},'actualPreviousFailedRootEvidenceSHA256':FAILURE,'duplicateEvaluatedMeshAuditInThisRenderProcess':False,'nativeAgeClockThisProcess':actual_clock,'actualSavedBarkFieldsThisProcess':saved,'sameNativeCameraSource':True,'camera':scene.camera.name,'renderedFrame':282,'resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN','denoisingInputPasses':scene.cycles.denoising_input_passes,'sameOriginalRenderSettingsNoTileOrQualityChange':True,'pngSHA256':sha(a.out),'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True,'beforeRenderProcessMemoryKiB':pre,'afterRenderProcessMemoryKiB':proc_memory(),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'wallSeconds':round(time.monotonic()-t,3)}
 with a.report.open('x') as h:json.dump(report,h,sort_keys=True,indent=2);h.write('\n')
if __name__=='__main__':main()
