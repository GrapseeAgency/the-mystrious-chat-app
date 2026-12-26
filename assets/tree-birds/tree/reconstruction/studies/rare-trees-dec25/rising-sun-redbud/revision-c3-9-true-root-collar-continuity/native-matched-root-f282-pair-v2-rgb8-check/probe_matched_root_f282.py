#!/usr/bin/env python3
"""Actual immediate parent/current native f282 root camera proof only."""
from pathlib import Path
import argparse,sys,time,resource,json,hashlib,struct,zlib,os
import bpy,_cycles,numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
SCOPE='ab7266e221f1924b0d91052dda9248f357aa79a0a7777b4c8380444e5e4aff04'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular source file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def clean_png(raw):
 sig=bytes((137,80,78,71,13,10,26,10));need(len(raw)<8*1024**2 and raw.startswith(sig),'native PNG');pos=8;safe=bytearray(sig);ID=bytearray();types=[]
 while pos<len(raw):
  n=struct.unpack_from('>I',raw,pos)[0];k=raw[pos+4:pos+8];e=pos+12+n;need(e<=len(raw) and zlib.crc32(raw[pos+4:e-4])==struct.unpack_from('>I',raw,e-4)[0],'native PNG valid CRC')
  if not types:
   need(k==b'IHDR' and n==13,'actual native PNG IHDR');actual=struct.unpack_from('>IIBBBBB',raw,pos+8)
   if actual!=(360,640,8,2,0,0,0):print(json.dumps({'actualNativePNG_IHDR':list(actual),'expectedNativePNG_IHDR':[360,640,8,2,0,0,0],'actualRawNativePNGSHA256':hashlib.sha256(raw).hexdigest()}),flush=True)
   need(actual==(360,640,8,2,0,0,0),'exact seven-field native RGB8 portrait')
  types.append(k)
  if k in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[pos:e])
  if k==b'IDAT':ID.extend(raw[pos+8:e-4])
  pos=e
  if k==b'IEND':break
 raster=zlib.decompress(ID);need(pos==len(raw) and types[-1]==b'IEND' and len(raster)==640*1081 and all(v<=4 for v in raster[::1081]),'exact native filtered raster')
 return bytes(safe),hashlib.sha256(ID).hexdigest(),hashlib.sha256(raster).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--phase',choices=('before','after'),required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--execution',choices=('BOUNDED_REDBUD_C39_MATCHED_ROOT_F282_RGB8_V2_SIDE',),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);start=time.monotonic()
 sc=Q/'SCOPE.json';need(H(sc)==SCOPE,'exact matched root physical source scope');s=J(sc);q=s['beforeAfterSource'][a.phase];R=D.parent/q['edition'];V=R/q['sourceBindingFolder'];ep=V/q['sourceExpectedBasename'];b=V/q['sourceBindingBasename'];ip=R/q['actualOldOrNewSuccessfulStockFolder']/(q['actualNativeFileStem']+'.compact.inspect.json')
 need(H(ep)==q['sourceExpectedSHA256'] and H(b)==q['actualBindingSHA256'] and H(ip)==q['actualNativeStockSHA256'],'actual exact prior independent native status for this side')
 file=Path(bpy.data.filepath);need(file==R/'compressed-portable-v1'/(q['actualNativeFileStem']+'.portable.blend') and H(file)==q['actualCompactSHA256'] and bpy.app.version[:3]==(4,3,2),'exact immediate parent/current local native scene')
 out=D/'proof-native-matched-root-f282-pair-v2-rgb8-check'/a.phase;need(a.output.parent==a.report.parent==out and not a.report.exists() and not a.output.exists(),'fresh distinct optical output')
 scene=bpy.context.scene;need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'same original scene and no external textures')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];k=[v for v in wood.data.shape_keys.key_blocks if v.name.startswith('0282 ')];need(len(k)==1,'exact stored mature physical root pose')
 v=np.empty(len(wood.data.vertices)*3,dtype='<f4');k[0].data.foreach_get('co',v);need(hashlib.sha256(v.tobytes()).hexdigest()==q['actualRootGeometrySourceSHA256'],'exact actual prior/current mature source shape')
 scene.frame_set(282);bpy.context.view_layer.update();cam=bpy.data.objects['C2 root plate close'];c=cam.data;r=q['actualExactRootCameraSourceWitness']
 need(max(abs(float(v)-w) for v,w in zip(cam.location,r['eye']))<1e-5 and abs(c.lens-r['lensMM'])<1e-5,'exact original physical matched root camera, no refit')
 scene.camera=cam;bpy.context.view_layer.update()
 camcheck={'name':cam.name,'actualCameraWorldMatrix':[list(row) for row in cam.matrix_world],'actualLensMM':float(c.lens),'actualSensorHeightMM':float(c.sensor_height),'actualSensorFit':c.sensor_fit,'actualShiftXY':[float(c.shift_x),float(c.shift_y)],'actualClipStart':float(c.clip_start),'actualClipEnd':float(c.clip_end),'actualDOF':bool(c.dof.use_dof),'actualFocusDistanceM':float(c.dof.focus_distance),'actualApertureFStop':float(c.dof.aperture_fstop),'originalSourceRootCameraWitness':r}
 need(_cycles.with_openimagedenoise and scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL','same original stock CPU OIDN')
 scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.pixel_aspect_x=1.;scene.render.pixel_aspect_y=1.;scene.render.use_border=False;scene.render.use_crop_to_border=False;scene.render.use_multiview=False;scene.render.film_transparent=False;scene.render.use_stamp=False
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
 need(not scene.use_nodes and scene.node_tree is None and (scene.sequence_editor is None or len(scene.sequence_editor.sequences_all)==0),'actual source has no compositor or replacement sequences');scene.render.use_compositing=False;scene.render.use_sequencer=False
 scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.cycles.denoising_use_gpu=False;scene.cycles.denoiser='OPENIMAGEDENOISE'
 quality={'engine':scene.render.engine,'device':scene.cycles.device,'samples':16,'resolution':[int(scene.render.resolution_x),int(scene.render.resolution_y)],'resolutionPercentage':int(scene.render.resolution_percentage),'pixelAspect':[float(scene.render.pixel_aspect_x),float(scene.render.pixel_aspect_y)],'actualOutputPNG':[scene.render.image_settings.file_format,scene.render.image_settings.color_mode,scene.render.image_settings.color_depth],'actualFullFrameBorderCropping':[bool(scene.render.use_border),bool(scene.render.use_crop_to_border)],'denoiser':scene.cycles.denoiser,'exposure':float(scene.view_settings.exposure),'gamma':float(scene.view_settings.gamma),'viewTransform':scene.view_settings.view_transform,'look':scene.view_settings.look}
 tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'original guarded private scratch');rawfile=tmp/'native-root-pair.png';scene.render.filepath=str(rawfile);bpy.ops.render.render(write_still=True);raw=rawfile.read_bytes();safe,idat,raster=clean_png(raw)
 with a.output.open('xb') as h:h.write(safe)
 need(H(file)==q['actualCompactSHA256'],'original exact current side source unchanged')
 report={'kind':'Actual original physical root macro matched immediate parent/current native source','phase':a.phase,'sourceSHA256':q['actualCompactSHA256'],'actualPriorIndependentStockSHA256':q['actualNativeStockSHA256'],'sourceUnchanged':True,'actualRendered':True,'renderedFrame':282,'actualCameraWitness':camcheck,'actualMatchedOpticalQuality':quality,'actualOriginalMatureRootGeometrySourceSHA256':q['actualRootGeometrySourceSHA256'],'noNewCameraNoSourceSaveNoGeometryHiding':True,'pngSHA256':H(a.output),'rawNativePNGSHA256':hashlib.sha256(raw).hexdigest(),'criticalOnlyPreservedIDATSHA256':idat,'exactInflatedFilteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True,'actualNativePNG_IHDR':list(struct.unpack_from('>IIBBBBB',raw,16)),'wallSeconds':round(time.monotonic()-start,3),'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'notWholeTreeAcceptance':True}
 with a.report.open('x') as h:json.dump(report,h,indent=2,sort_keys=True);h.write(chr(10))
if __name__=='__main__':main()
