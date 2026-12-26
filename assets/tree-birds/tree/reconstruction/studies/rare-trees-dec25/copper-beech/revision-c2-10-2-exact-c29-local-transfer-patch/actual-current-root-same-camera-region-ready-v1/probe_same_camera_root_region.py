#!/usr/bin/env python3
"""Single distinct source crop at exact existing camera and native quality.
The original full 360x640 pixel grid stays the same; output is a contiguous
272x240 native render region, not a scaled or full-tree image. No source
material, geometry, visibility, wind, camera or render quality change.
"""
from pathlib import Path
import argparse,hashlib,json,struct,zlib,sys,time,resource
import bpy
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent
STEM='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch'
TOKEN='BOUNDED_C2102_CURRENT_ROOT_SAME_CAMERA_REGION_ONLY'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 P=J(Q/'ROOT-SAME-CAMERA-REGION-POLICY.json');assert P['actualNoGeometryOrMaterialOrCameraChangesOrImageResizing'] and P['actualOpticalSourceCropNotEquivalentFullRender'] and not P['nativeStarted']
 file=Path(bpy.data.filepath);stock=D/'proof-native-local-transfer-patch-v10'/(STEM+'.compact.inspect.json')
 assert file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==P['actualCurrentC2102NativeCompactSHA256'] and H(stock)==P['actualCurrentIndependentNativeStockSHA256'] and bpy.app.version[:3]==(4,3,2)
 assert a.out.parent==a.report.parent==D/'proof-native-current-root-camera-region-v1' and all(not x.exists() and not x.is_symlink() for x in (a.out,a.report))
 z=J(stock);assert z['nativeLoaded'] and z['sourceUnchanged'] and z['actualAllNewSourceTransferClockFieldsAndExactRealNativeDonorGraphs'] and not z['nativeRendered']
 sc=bpy.context.scene;cam=bpy.data.objects[P['actualOriginalCameraName']];assert sc.camera.name=='Main lifecycle portrait' and cam.type=='CAMERA' and sc.frame_start==1 and sc.frame_end==672 and sc.render.fps==24
 eye=Vector(P['actualOriginalNativeRootCameraEyeM']);aim=Vector(P['actualOriginalNativeRootCameraAimM']);assert (cam.location-eye).length<1e-5 and abs(cam.data.lens-P['actualOriginalNativeRootCameraLensMM'])<1e-6 and cam.data.sensor_fit=='VERTICAL'
 direction=cam.matrix_world.to_quaternion()@Vector((0.,0.,-1.));assert direction.normalized().dot((aim-eye).normalized())>1.-1e-6
 assert not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images)
 sc.camera=cam;sc.frame_set(P['actualFrame'])
 assert sc.render.engine=='CYCLES' and sc.cycles.device=='CPU' and sc.cycles.denoiser=='OPENIMAGEDENOISE' and sc.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL' and sc.cycles.use_denoising and not sc.cycles.denoising_use_gpu
 sc.render.resolution_x=360;sc.render.resolution_y=640;sc.render.resolution_percentage=100
 sc.render.use_border=True;sc.render.use_crop_to_border=True
 b=P['actualNormalizedBorder'];sc.render.border_min_x=b[0];sc.render.border_max_x=b[1];sc.render.border_min_y=b[2];sc.render.border_max_y=b[3]
 assert sc.render.border_min_x<P['actualSourceRootPlateVisibleNDCMinMax'][0] and sc.render.border_max_x>P['actualSourceRootPlateVisibleNDCMinMax'][1] and sc.render.border_min_y<P['actualSourceRootPlateVisibleNDCMinMax'][2] and sc.render.border_max_y>P['actualSourceRootPlateVisibleNDCMinMax'][3]
 sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.samples=P['actualUnchangedCPUOIDNSamples']
 sc.render.use_stamp=False;assert sc.render.image_settings.file_format=='PNG' and sc.render.image_settings.color_mode=='RGB' and sc.render.image_settings.color_depth=='8'
 # Native render border changes only the requested area; all original
 # source visibility, geometry, floor, tree, source colors and camera
 # remain fully present. Do not silently substitute a different renderer.
 sc.render.filepath=str(a.out)+'.internal';internal=Path(str(a.out)+'.internal.png');assert not internal.exists()
 bpy.ops.render.render(write_still=True)
 raw=internal.read_bytes();assert len(raw)<8*1024**2 and raw.startswith(bytes.fromhex('89504e470d0a1a0a'))
 off=8;safe=bytearray(raw[:8]);data=bytearray();W,H0=P['actualCropNativePixelDimensions']
 while off<len(raw):
  n=struct.unpack_from('>I',raw,off)[0];k=raw[off+4:off+8];end=off+12+n
  assert end<=len(raw) and zlib.crc32(raw[off+4:end-4])==struct.unpack_from('>I',raw,end-4)[0]
  if off==8:assert k==b'IHDR' and struct.unpack_from('>IIBBBBB',raw,off+8)==(W,H0,8,2,0,0,0),'exact cropped native original same camera pixel area'
  if k in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[off:end])
  if k==b'IDAT':data.extend(raw[off+8:end-4])
  off=end
  if k==b'IEND':break
 assert off==len(raw) and len(zlib.decompress(data))==H0*(1+3*W)
 with a.out.open('xb') as f:f.write(safe)
 internal.unlink()
 assert H(file)==P['actualCurrentC2102NativeCompactSHA256']
 r={'kind':'Actual current same-camera native crop, not a full tree render or acceptance','actualNativeSourceSHA256':H(file),'actualParentIndependentStockSHA256':H(stock),'actualRenderedNativeSourceFrame':P['actualFrame'],'actualOriginalCameraName':cam.name,'actualNativeOriginalCameraEyeM':list(cam.location),'actualOriginalCameraLensMM':float(cam.data.lens),'actualOriginalCameraDOFFStop':cam.data.dof.aperture_fstop,'actualOriginalFullPixelGrid':[360,640],'actualNativeOriginalPixelCropBoundsBottomOrigin':P['actualCropOriginalPixelBoundsBottomOrigin'],'actualNativeCropPixels':[W,H0],'actualNativeCPUOIDNSpp':sc.cycles.samples,'actualNoSourceVisibilityGeometryMaterialOrCameraChange':True,'actualSourceUnchanged':True,'actualNativeRendered':True,'actualNativeCropNotEquivalentFullRender':True,'actualRawPNGSHA256':hashlib.sha256(raw).hexdigest(),'actualSafePNGSHA256':H(a.out),'actualOriginalFilteredIDATPreserved':True,'actualCriticalOnlyMetadataSafeRGB':True,'actualProcessRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'actualWallSeconds':round(time.monotonic()-start,3)}
 with a.report.open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write(chr(10))
if __name__=='__main__':main()
