#!/usr/bin/env python3
"""Actual stock C2 neutral reopen: independent native face closure OR one shot."""
import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib
from collections import Counter
from pathlib import Path
import bpy,_cycles
import numpy as np
R=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Rootplate-C2'
COMPACT='85c5493747c46a8d25e226f472c817892035e353c48eeb784b631b7b39f7ab21'
CLEAN='1635d6f53bfe5959e70c788e096673175401cdc9ba437880874a4ce2127a5f3f'
ORIGINAL='79dd64aa6644eff305a08b245cf63ee6da8c473b6ced61319555dcce14ccb914'
META='cef5bd3680aebcb86654f5e7474668ee3387ad17728cb0860f4d45c5589e4477'
TOKEN='BOUNDED_REDBUD_C2_NEUTRAL_PROBE'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular file required')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def clean_png(raw):
 sig=b'\x89PNG\r\n\x1a\n';need(len(raw)<8*1024**2 and raw.startswith(sig),'native PNG')
 pos=8;safe=bytearray(sig);idat=bytearray();types=[]
 while pos<len(raw):
  n=struct.unpack_from('>I',raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+n
  need(end<=len(raw) and zlib.crc32(raw[pos+4:end-4])==struct.unpack_from('>I',raw,end-4)[0],'PNG CRC/block')
  if not types:need(kind==b'IHDR' and struct.unpack_from('>IIBBBBB',raw,pos+8)==(360,640,8,2,0,0,0),'exact RGB8 portrait')
  types.append(kind)
  if kind in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[pos:end])
  if kind==b'IDAT':idat.extend(raw[pos+8:end-4])
  pos=end
  if kind==b'IEND':break
 data=zlib.decompress(idat);need(pos==len(raw) and types[-1]==b'IEND' and len(data)==640*(1+3*360) and all(x<=4 for x in data[::1081]),'native PNG raster mismatch')
 return bytes(safe),hashlib.sha256(idat).hexdigest(),hashlib.sha256(data).hexdigest()
def verify_mesh(wood,scene,f,birth,end):
 scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ob=wood.evaluated_get(dep);m=ob.to_mesh()
 try:
  expected=int(np.count_nonzero((birth<=f)&(f<end)));need(len(m.polygons)==expected,f'native frame {f} active face mismatch: expected {expected}, actual {len(m.polygons)}')
  ec=Counter();orientation=Counter();min_area=float('inf');zero=0
  for p in m.polygons:
   vs=tuple(p.vertices);need(len(vs)>=3 and len(vs)==len(set(vs)),'duplicate face index')
   area=float(p.area);need(math.isfinite(area),'nonfinite native area');min_area=min(min_area,area);zero+=area<=1e-17
   for i,u in enumerate(vs):
    v=vs[(i+1)%len(vs)];key=(min(u,v),max(u,v));ec[key]+=1;orientation[key]+=1 if u<v else -1
  bad=sum(v!=2 for v in ec.values());bad_or=sum(v!=0 for v in orientation.values())
  xyz=np.zeros(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',xyz);need(np.isfinite(xyz).all(),'nonfinite actual evaluated native wood')
  need(bad==0 and bad_or==0 and zero==0,f'native frame {f} bad edges {bad}, orientation {bad_or}, zero-area faces {zero}')
  return {'frame':f,'expectedActiveFaceCountFromSavedFaceIntervals':expected,'actualEvaluatedPolygonCount':len(m.polygons),'evaluatedVertexCount':len(m.vertices),'activeFaceEdgeCount':len(ec),'boundaryOrNonmanifoldEdges':bad,'orientationErrors':bad_or,'essentiallyZeroAreaFaces':zero,'minimumNativePolygonAreaM2':min_area,'finiteCoordinates':True}
 finally:ob.to_mesh_clear()

def main():
 p=argparse.ArgumentParser();p.add_argument('kind',choices=('inspect','beauty'));p.add_argument('--sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('root','fork','whole'));p.add_argument('--execution',choices=[TOKEN],required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);t=time.monotonic();scene=bpy.context.scene;file=Path(bpy.data.filepath);out=R/'proof-native-c2'
 need(R.name=='revision-c2-rootplate' and R.parent.name=='rising-sun-redbud' and bpy.app.version[:3]==(4,3,2),'exact source and Blender')
 need(file==R/'compressed-portable-v1'/(N+'.portable.blend') and a.sha256==COMPACT and sha(file)==COMPACT and file.stat().st_size==29760102,'exact neutral Redbud source')
 need(a.report.parent==out and out.is_dir() and not out.is_symlink() and not a.report.exists() and not a.report.is_symlink(),'fresh exact proof receipt')
 need(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'self-contained native source')
 need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'saved authored camera/clock')
 need(scene['taxon']=="Cercis canadensis 'JN2'", 'wrong species');wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data
 need(len(m.vertices)==99506 and len(m.polygons)==93591 and m.shape_keys and len(m.shape_keys.key_blocks)==23,'native saved mesh or age topology mismatch')
 for label in ('Cambial face start','Cambial face end'):
  x=m.attributes[label];need(x.domain=='FACE' and x.data_type=='FLOAT' and len(x.data)==len(m.polygons),'saved face windows missing')
 birth=np.zeros(len(m.polygons),np.float32);end=np.zeros_like(birth);m.attributes['Cambial face start'].data.foreach_get('value',birth);m.attributes['Cambial face end'].data.foreach_get('value',end)
 need(np.isfinite(birth).all() and np.isfinite(end).all() and np.all(birth<end),'saved face intervals invalid')
 need('C2 root plate close' in bpy.data.objects and 'C2 shared fork close' in bpy.data.objects,'native close cameras missing')
 cam=bpy.data.objects['C2 root plate close'];loc=list(cam.location);expected=[2.097205533076046,-2.985851945396405,2.511838241511376];need(max(abs(a-b) for a,b in zip(loc,expected))<1e-5 and abs(cam.data.lens-39.)<1e-5,'native saved C2 root plate camera differs')
 ndc=list(cam['source root witness NDC']);need(len(ndc)==4 and ndc[0]>.08 and ndc[1]<.92 and ndc[2]>.09 and ndc[3]<.92,'saved source projection witness missing')
 r={'species':'rising-sun-redbud','kind':a.kind,'sourceSHA256':COMPACT,'decodedNeutralRawSHA256':CLEAN,'sourceBytes':file.stat().st_size,'privateOriginalSHA256':ORIGINAL,'metadataOnlyReceiptSHA256':META,'blender':'4.3.2','nativeLoaded':True,'savedWoodVertices':len(m.vertices),'savedWoodPolygons':len(m.polygons),'savedWoodPoseCount':len(m.shape_keys.key_blocks),'selfContained':True,'nativeGeometryOrOpticsActual':True,'nativeRootPlateCameraLocationM':loc,'nativeRootPlateCameraLensMM':float(cam.data.lens),'savedSourceWitnessNDCNotRenderedPixels':ndc}
 if a.kind=='inspect':
  need(a.out is None and a.frame is None and a.shot is None,'inspect must not render')
  # Includes a genuine first scaffold before/at switch and six growth dates.
  r['actualEvaluatedWood']=[verify_mesh(wood,scene,f,birth,end) for f in (1,18,36,37,38,58,132,226,282)];r['actualRendered']=False
 else:
  need(_cycles.with_openimagedenoise and a.out and a.out.parent==out and a.out.suffix=='.png' and not a.out.exists() and not a.out.is_symlink(),'one fresh stock OIDN proof')
  need((a.shot in ('root','fork') and a.frame==282) or (a.shot=='whole' and a.frame in (1,18,132,282,347,470,651)),'reviewed age/optical scope')
  if a.shot!='whole':scene.camera=bpy.data.objects['C2 root plate close' if a.shot=='root' else 'C2 shared fork close']
  native=verify_mesh(wood,scene,a.frame,birth,end);r['actualEvaluatedWood']=[native]
  # Exact original author/movie optical overrides; no tile, cap, guide or
  # resolution change. Stop actual native OIDN refusal without retry.
  need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8','saved CPU RGB')
  scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100
  scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2
  scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
  tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'private bounded render scratch')
  rawpath=tmp/'native-c1.png';scene.render.filepath=str(rawpath);bpy.ops.render.render(write_still=True);raw=rawpath.read_bytes();safe,idat,raster=clean_png(raw)
  with a.out.open('xb') as h:h.write(safe)
  r.update({'actualRendered':True,'renderedFrame':a.frame,'shot':a.shot,'camera':scene.camera.name,'resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN','pngSHA256':sha(a.out),'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True})
 need(sha(file)==COMPACT,'source edited in native process');r['sourceUnchanged']=True;r['wallSeconds']=round(time.monotonic()-t,3);r['processRSSPeakKiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 with a.report.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
if __name__=='__main__':main()
