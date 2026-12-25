#!/usr/bin/env python3
"""Stock C2.2.1 actual native topology and bark field reopen OR one shot."""
import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib
from collections import Counter
from pathlib import Path
import bpy,_cycles
import numpy as np
from mathutils import Vector
R=Path(__file__).resolve().parents[1];N='Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author'
TOKEN='BOUNDED_COPPER_C221_NEUTRAL_PROBE'
PREFIX='Bark '
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact pinned file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def fields(m,hashes):
 out={}
 for name,h in hashes.items():
  need(name in m.attributes,'actual bark mesh attribute missing '+name)
  a=m.attributes[name];need(a.domain=='POINT' and a.data_type=='FLOAT' and len(a.data)==len(m.vertices),'actual native point attribute contract '+name)
  v=np.zeros(len(m.vertices),dtype='<f4');a.data.foreach_get('value',v);need(np.isfinite(v).all(),'nonfinite bark field for '+name)
  d=hashlib.sha256(v.tobytes()).hexdigest();need(d==h,'actual native point attribute byte hash differs '+name)
  out[name]={'sha256':d,'count':len(v),'valueRange':[float(v.min()),float(v.max())]}
 return out
def materials(wood,hashes):
 out=[]
 need(len(wood.data.materials)==2,'native original bark material slots missing')
 for mat in wood.data.materials:
  need(mat and mat.use_nodes and mat.node_tree,'native bark tree missing')
  ns=mat.node_tree.nodes
  found={n.attribute_name for n in ns if n.bl_idname=='ShaderNodeAttribute'}
  need(set(hashes)<=found,'native shader actually missing bark field attributes')
  clocks=[n for n in ns if n.bl_idname=='ShaderNodeValue' and n.label.startswith('Local cambial age clock')]
  need(len(clocks)==1,'actual material age clock missing')
  ad=mat.node_tree.animation_data;need(ad and ad.action,'native material clock animation missing')
  curves=[c for c in ad.action.fcurves if 'default_value' in c.data_path and clocks[0].name in c.data_path]
  need(len(curves)==1,'native exact clock curve missing')
  keys=[(int(k.co.x),float(k.co.y),k.interpolation) for k in curves[0].keyframe_points]
  need(keys==[(1,1.,'LINEAR'),(282,282.,'LINEAR'),(672,282.,'LINEAR')],'actual juvenile bark native clock differs')
  out.append((mat.name,clocks[0],curves[0],keys))
 return out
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
def verify_mesh(wood,scene,f,birth,end,hashes,mats):
 scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ob=wood.evaluated_get(dep)
 m=ob.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  expected=int(np.count_nonzero((birth<=f)&(f<end)))
  need(len(m.polygons)==expected,'actual evaluated native face mismatch f'+str(f))
  need(len(m.vertices)==len(wood.data.vertices),'native ONLY_FACE operation changed vertex roster; do not infer bark identities')
  evaluated_fields=fields(m,hashes)
  ec=Counter();orientation=Counter();min_area=float('inf');zero=0
  for p in m.polygons:
   vs=tuple(p.vertices);need(len(vs)>=3 and len(vs)==len(set(vs)),'duplicate native face vertex')
   area=float(p.area);need(math.isfinite(area),'nonfinite native area');min_area=min(min_area,area);zero+=area<=1e-17
   for i,u in enumerate(vs):
    v=vs[(i+1)%len(vs)];k=(min(u,v),max(u,v));ec[k]+=1;orientation[k]+=1 if u<v else -1
  bad=sum(v!=2 for v in ec.values());bo=sum(v!=0 for v in orientation.values())
  xyz=np.zeros(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',xyz)
  need(np.isfinite(xyz).all() and bad==0 and bo==0 and zero==0,'actual native topology finite/closure failed f'+str(f))
  clock=[]
  for name,node,curve,keys in mats:
   v=float(curve.evaluate(f));observed=float(node.outputs[0].default_value)
   need(abs(v-min(282.,float(f)))<1e-5 and abs(observed-v)<1e-5,'native material age animation actual evaluation mismatch')
   clock.append({'material':name,'evaluatedCurve':v,'actualNodeSocketValue':observed})
  return {'frame':f,'expectedActiveFaces':expected,'actualEvaluatedPolygonCount':len(m.polygons),'evaluatedVertexCount':len(m.vertices),'activeFaceEdgeCount':len(ec),'boundaryOrNonmanifoldEdges':bad,'orientationErrors':bo,'essentiallyZeroAreaFaces':zero,'minimumNativePolygonAreaM2':min_area,'finiteCoordinates':True,'actualEvaluatedBarkPointFieldsExact':evaluated_fields,'actualMaterialAgeClock':clock}
 finally:ob.to_mesh_clear()
def main():
 p=argparse.ArgumentParser();p.add_argument('kind',choices=('inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('root','fork','whole','juvenile-root'));p.add_argument('--execution',choices=[TOKEN],required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 t=time.monotonic();scene=bpy.context.scene;file=Path(bpy.data.filepath);out=R/'proof-native-c221';bp=R/'portable-preparation-v1/NATIVE-REOPEN-PINS.json'
 need(sha(bp)==a.pins_sha256,'exact actual author-bound reopen pin receipt');b=json.loads(bp.read_text())
 need(R.name=='revision-c2-2-1-exact-fast-author' and R.parent.name=='copper-beech' and bpy.app.version[:3]==(4,3,2),'stock native actual edition')
 need(file==R/'compressed-portable-v1'/(N+'.portable.blend') and sha(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'],'actual exact neutral stock source')
 need(a.report.parent==out and out.is_dir() and not out.is_symlink() and not a.report.exists() and not a.report.is_symlink(),'fresh proof')
 need(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'self-contained native source')
 need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'native saved optics/clock')
 need(scene['taxon']=="Fagus sylvatica 'Purpurea' (Purple-leaved Group)",'wrong actual native specimen')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data
 need(len(m.vertices)==221272 and len(m.polygons)==205257 and m.shape_keys and len(m.shape_keys.key_blocks)==23,'exact native wood roster')
 hashes=b['expectedBarkFieldsFloat32SHA256'];saved=fields(m,hashes);mats=materials(wood,hashes)
 for label in ('Cambial face start','Cambial face end'):
  x=m.attributes[label];need(x.domain=='FACE' and x.data_type=='FLOAT' and len(x.data)==len(m.polygons),'saved actual face windows')
 birth=np.zeros(len(m.polygons),np.float32);end=np.zeros_like(birth);m.attributes['Cambial face start'].data.foreach_get('value',birth);m.attributes['Cambial face end'].data.foreach_get('value',end)
 need(np.isfinite(birth).all() and np.isfinite(end).all() and np.all(birth<end),'native face interval bounds')
 cam=bpy.data.objects['C2 root plate close'];loc=list(cam.location);rp=b['matureRootSourceOptics']
 need(max(abs(x-y) for x,y in zip(loc,rp['eye']))<1e-5 and abs(cam.data.lens-39.)<1e-5 and 'C2 shared fork close' in bpy.data.objects,'saved mature root or fork camera mismatch')
 ndc=list(cam['source root witness NDC']);need(len(ndc)==4 and max(abs(x-y) for x,y in zip(ndc,rp['rootPlateVisibleNDC']))<1e-5,'native saved root source witness differs')
 r={'species':'copper-beech','kind':a.kind,'actualNativeLoaded':True,'nativeLoaded':True,'sourceSHA256':b['compactSHA256'],'sourceBytes':file.stat().st_size,'decodedNeutralRawSHA256':b['neutralRawSHA256'],'privateOriginalSHA256':b['originalNativeSHA256'],'actualBindingReceiptSHA256':a.pins_sha256,'metadataOnlyReceiptSHA256':b['metadataOnlyReceiptSHA256'],'stockBlender':'4.3.2','savedWoodVertices':len(m.vertices),'savedWoodPolygons':len(m.polygons),'savedWoodPoseCount':len(m.shape_keys.key_blocks),'actualNativeSavedBarkFields':saved,'actualNativeBarkClockKeyframes':[{'material':x[0],'keys':x[3]} for x in mats],'sourceRootProjectionWitnessNotPixels':ndc,'nativeMatureRootCameraLocationM':loc,'nativeMatureRootCameraLensMM':float(cam.data.lens),'selfContained':True}
 if a.kind=='inspect':
  need(a.out is None and a.frame is None and a.shot is None,'inspect does not render')
  # Include first scaffold immediately before/at actual face activation,
  # juvenile and mature plus dormant full-year clock witness. No render.
  r['actualEvaluatedWood']=[verify_mesh(wood,scene,f,birth,end,hashes,mats) for f in (1,18,58,95,96,132,226,270,282)];r['actualRendered']=False
 else:
  need(_cycles.with_openimagedenoise and a.out and a.out.parent==out and a.out.suffix=='.png' and not a.out.exists() and not a.out.is_symlink(),'one stock OIDN proof')
  need((a.shot in ('root','fork') and a.frame==282) or (a.shot=='juvenile-root' and a.frame in (18,132)) or (a.shot=='whole' and a.frame in (1,18,132,282,365,470,583,651)),'one bounded actual reviewed shot')
  native=verify_mesh(wood,scene,a.frame,birth,end,hashes,mats);r['actualEvaluatedWood']=[native]
  if a.shot=='juvenile-root':
   opt=b['juvenileRootSourceOptics'][str(a.frame)];d=cam.data.copy();d.name='Temporary exact juvenile proof camera data';cp=bpy.data.objects.new('Temporary exact juvenile proof camera',d);scene.collection.objects.link(cp)
   cp.location=Vector(opt['eye']);aim=Vector(opt['aim']);cp.rotation_euler=(aim-cp.location).to_track_quat('-Z','Y').to_euler();d.lens=39.;d.sensor_fit='VERTICAL';d.sensor_height=24.;d.clip_start=.005;d.dof.use_dof=True;d.dof.aperture_fstop=10.;d.dof.focus_distance=(aim-cp.location).length
   scene.camera=cp;r['temporaryJuvenileSourceOptics']=opt;r['temporaryCameraNotSaved']=True
  elif a.shot!='whole':scene.camera=bpy.data.objects['C2 root plate close' if a.shot=='root' else 'C2 shared fork close']
  need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8','saved native CPU RGB')
  scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2
  scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
  tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'private bounded scratch')
  rawpath=tmp/'native-actual-c221.png';scene.render.filepath=str(rawpath);bpy.ops.render.render(write_still=True);raw=rawpath.read_bytes();safe,idat,raster=clean_png(raw)
  with a.out.open('xb') as h:h.write(safe)
  r.update({'actualRendered':True,'renderedFrame':a.frame,'shot':a.shot,'camera':scene.camera.name,'resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN','pngSHA256':sha(a.out),'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True})
 need(sha(file)==b['compactSHA256'],'sealed native source modified')
 r.update({'sourceUnchanged':True,'wallSeconds':round(time.monotonic()-t,3),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 with a.report.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
if __name__=='__main__':main()
