#!/usr/bin/env python3
"""Stock Redbud C3.1.2 independent reopen followed by separate authorized one-shot optics."""
import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib
from collections import Counter
from pathlib import Path
import bpy,_cycles
import numpy as np
from mathutils import Vector
R=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth'
TOKEN='BOUNDED_REDBUD_C312_NEUTRAL_PROBE'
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
def verify_mesh(wood,scene,f,birth,end,hashes,mats,events):
 scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ob=wood.evaluated_get(dep)
 m=ob.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  expected=int(np.count_nonzero((birth<=f)&(f<end)))
  need(len(m.polygons)==expected,'actual evaluated native face mismatch f'+str(f))
  need(len(m.vertices)==len(wood.data.vertices),'native ONLY_FACE operation changed vertex roster; do not infer bark identities')
  evaluated_fields=fields(m,hashes)
  active=set();ec=Counter();orientation=Counter();min_area=float('inf');zero=0
  for p in m.polygons:
   vs=tuple(p.vertices);active.update(vs);need(len(vs)>=3 and len(vs)==len(set(vs)),'duplicate native face vertex')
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
  branch=[]
  for event in events:
   row=next((q for q in event['sourceDates'] if q['frame']==f),None)
   if row is None:continue
   start=event['nativeWoodRingVertexStart'];nr=event['nativeWoodRingCount'];ns=event['nativeWoodRingSides'];ids=set(range(start,start+nr*ns));live=len(ids & active)
   need(live==row['activeChildRingVertices'],'actual native active child ring roster differs at event')
   q=xyz.reshape(-1,3)[start:start+nr*ns].reshape(nr,ns,3).astype(float).mean(axis=1)
   branch.append({'axis':event['axis'],'actualLiveRingVertices':live,'expectedLiveRingVertices':row['activeChildRingVertices'],'actualEvaluatedArcMWithWind':float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()),'actualHostWitnessActive':bool(set(event['nativeHostWitnessVertexIndices']) & active)})
   need(branch[-1]['actualHostWitnessActive'],'actual host witness not active')
  return {'branchEventWitnesses':branch,'frame':f,'expectedActiveFaces':expected,'actualEvaluatedPolygonCount':len(m.polygons),'evaluatedVertexCount':len(m.vertices),'activeFaceEdgeCount':len(ec),'boundaryOrNonmanifoldEdges':bad,'orientationErrors':bo,'essentiallyZeroAreaFaces':zero,'minimumNativePolygonAreaM2':min_area,'finiteCoordinates':True,'actualEvaluatedBarkPointFieldsExact':evaluated_fields,'actualMaterialAgeClock':clock}
 finally:ob.to_mesh_clear()

Q=Path(__file__).resolve().parent
PROOF='369a0c946faac16c8ca1d1a6169bcc9d32ea9a8cea9ed4ec9327715edf62ea72'
QUICK='d59e894e4e08cf6ccf6d4a2e9133297b5753d418ab05daad3b78022d066b3e1e'
FRAMES=(1,18,132,204,205,206,224,225,226,282)
def array_hash(data,n):
 v=np.empty(n*3,dtype='<f4');data.foreach_get('co',v);need(np.isfinite(v).all(),'nonfinite native shape coordinates')
 return hashlib.sha256(v.tobytes()).hexdigest()
def check_deck(ob,poses):
 dates=sorted(poses);m=ob.data;count=len(m.vertices)
 if len(set(poses.values()))==1:
  need(m.shape_keys is None,'static mature station group unexpectedly animated')
  need(array_hash(m.vertices,count)==poses[dates[0]],'native static attachment bytes')
  return {'name':ob.name,'count':count,'staticAllDatesByteExact':True}
 need(m.shape_keys and len(m.shape_keys.key_blocks)==len(dates),'actual synchronized key count')
 keys=list(m.shape_keys.key_blocks)
 for f,k in zip(dates,keys):
  need(f==1 or k.name.startswith(f'{f:04} '),'exact ordered native shape-key label')
  need(array_hash(k.data,count)==poses[f],'native shape-key coordinates differ '+ob.name+' '+str(f))
 return {'name':ob.name,'count':count,'shapeKeys':len(keys),'allStoredFloat32CoordinatesExact':True}
def main():
 p=argparse.ArgumentParser();p.add_argument('kind',choices=('inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--inspect-sha256');p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('root','fork','whole','juvenile-root','tip','arm08','arm09'));p.add_argument('--execution',choices=[TOKEN],required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 t=time.monotonic();scene=bpy.context.scene;file=Path(bpy.data.filepath);out=R/'proof-native-c312';bp=Q/'NATIVE-REOPEN-PINS.json'
 need(sha(bp)==a.pins_sha256,'exact actual local binding pin');b=json.loads(bp.read_text())
 need(R.name=='revision-c3-1-2-seated-growth' and R.parent.name=='rising-sun-redbud' and bpy.app.version[:3]==(4,3,2),'stock native actual edition')
 need(file==R/'compressed-portable-v1'/(N+'.portable.blend') and sha(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'],'exact local stock neutral source')
 need(a.report.parent==out and out.is_dir() and not out.is_symlink() and not a.report.exists() and not a.report.is_symlink(),'fresh exact proof filename')
 need(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'self-contained exact scene')
 need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'native optics and clock')
 need(scene['taxon']=="Cercis canadensis 'JN2'",'wrong actual native taxon')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data
 need(len(m.vertices)==99506 and len(m.polygons)==93591 and m.shape_keys and len(m.shape_keys.key_blocks)==35,'exact native wood roster')
 prooffile=R/'proof/SEATED-GROWTH-SOURCE-CHECK.json';qfile=Q/'QUICK-GROWTH-OPTICS-AND-PRIOR-ART.json'
 need(sha(prooffile)==PROOF and sha(qfile)==QUICK,'exact source geometry and optics')
 growth=json.loads(prooffile.read_text());quick=json.loads(qfile.read_text());events=quick['actualSourceFixedGrowthPair'];hashes=b['sourceBarkFieldHashes']
 saved=fields(m,hashes);mats=materials(wood,hashes);cam=bpy.data.objects['C2 root plate close'];rp=b['matureRootSourceOptics'];loc=list(cam.location)
 need(max(abs(x-y) for x,y in zip(loc,rp['eye']))<1e-5 and abs(cam.data.lens-39.)<1e-5 and 'C2 shared fork close' in bpy.data.objects,'actual native saved root/fork camera')
 ndc=list(cam['source root witness NDC']);need(len(ndc)==4 and max(abs(x-y) for x,y in zip(ndc,rp['rootPlateVisibleNDC']))<1e-5,'saved original root source witness')
 r={'species':'rising-sun-redbud','kind':a.kind,'nativeLoaded':True,'sourceSHA256':b['compactSHA256'],'sourceBytes':file.stat().st_size,'actualBindingReceiptSHA256':a.pins_sha256,'metadataOnlyReceiptSHA256':b['metadataOnlyReceiptSHA256'],'decodedNeutralRawSHA256':b['neutralRawSHA256'],'stockBlender':'4.3.2','savedWoodVertices':len(m.vertices),'savedWoodPolygons':len(m.polygons),'savedWoodPoseCount':len(m.shape_keys.key_blocks),'actualNativeSavedBarkFields':saved,'nativeMatureRootCameraLocationM':loc,'nativeMatureRootCameraLensMM':float(cam.data.lens),'actualRootSourceWitnessNotPixels':ndc,'selfContained':True}
 if a.kind=='inspect':
  need(a.out is None and a.frame is None and a.shot is None and a.inspect_sha256 is None,'inspect only no render')
  old=R.parent/'revision-c3-1-1-exact-fast-author/proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json'
  need(sha(old)=='76a109b720b9de0fb010dfff12f422d0bf88dc4dff72a0c5d7f00256e9ad9cfa','exact original shape deck proof')
  oldhash={x['frame']:x['storedFloat32SHA256'] for x in json.loads(old.read_text())['woodPoseStoredFloat32Witnesses']};newhash={x['frame']:x['storedFloat32SHA256'] for x in growth['addedBirthKeySourceGeometryProof']}
  r['actualNativeWoodDeck']=check_deck(wood,oldhash|newhash)
  rows=[]
  for q in growth['newSyncPointDeckHashes']:
   obj=bpy.data.objects['Attachment cloud • '+q['group']]
   rows.append(check_deck(obj,{x['frame']:x['sha256'] for x in q['nativeFloat32PointPoseHashes']}))
  need(sum(x['count'] for x in rows)==23266,'actual organ station roster')
  r['actualNativeOrganDecks']=rows
  birthFields={}
  for q in growth['changedRows']:
   group=q['group'];obj=bpy.data.objects['Attachment cloud • '+group]
   if group not in birthFields:
    attr=obj.data.attributes['Start frame'];need(attr.domain=='POINT' and attr.data_type=='FLOAT','native actual organ birth attr');v=np.empty(len(attr.data),dtype='<f4');attr.data.foreach_get('value',v);birthFields[group]=v
   need(birthFields[group][q['stationIndex']]==np.float32(q['newBirthFrame']),'actual changed native birth field mismatch')
  r['all108CorrectedNativeBirthRowsExact']=len(growth['changedRows'])==108
  for label in ('Cambial face start','Cambial face end'):
   x=m.attributes[label];need(x.domain=='FACE' and x.data_type=='FLOAT' and len(x.data)==len(m.polygons),'saved actual face windows')
  birth=np.zeros(len(m.polygons),np.float32);end=np.zeros_like(birth);m.attributes['Cambial face start'].data.foreach_get('value',birth);m.attributes['Cambial face end'].data.foreach_get('value',end)
  need(np.isfinite(birth).all() and np.isfinite(end).all() and np.all(birth<end),'native face interval bounds')
  r['actualEvaluatedWood']=[verify_mesh(wood,scene,f,birth,end,hashes,mats,events) for f in FRAMES];r['actualRendered']=False
 else:
  i=out/(N+'.compact.inspect.json');need(sha(i)==a.inspect_sha256,'actual independent stock inspect bound to exact shot')
  ij=json.loads(i.read_text());need(ij['sourceSHA256']==b['compactSHA256'] and ij['actualBindingReceiptSHA256']==a.pins_sha256 and ij['sourceUnchanged'] and ij['all108CorrectedNativeBirthRowsExact'] and not ij['actualRendered'],'prior actual stock readback identity')
  prev=next(x for x in ij['actualEvaluatedWood'] if x['frame']==a.frame);need(prev['boundaryOrNonmanifoldEdges']==0 and prev['orientationErrors']==0 and prev['essentiallyZeroAreaFaces']==0,'actual prior exact evaluated frame proof')
  need(_cycles.with_openimagedenoise and a.out and a.out.parent==out and a.out.suffix=='.png' and not a.out.exists() and not a.out.is_symlink(),'one actual native quality proof')
  scene.frame_set(a.frame);bpy.context.view_layer.update()
  for _,node,curve,_ in mats:need(abs(float(node.outputs[0].default_value)-float(curve.evaluate(a.frame)))<1e-5,'actual current material clock')
  if a.shot in ('root','fork'):need(a.frame==282,'exact root/fork');scene.camera=bpy.data.objects['C2 root plate close' if a.shot=='root' else 'C2 shared fork close']
  elif a.shot!='whole':
   if a.shot in ('juvenile-root','tip'):
    row=next(x for x in quick['actualSourceAgePhysicalOptics'] if x['frame']==a.frame)
    spec=row['sourceRootCameraOriginalUnchanged'] if a.shot=='juvenile-root' else row['temporaryTipCameraOnlyIfNeeded']
   else:
    ev=next(x for x in events if x['axis']==('arm/08' if a.shot=='arm08' else 'arm/09'));need(a.frame in [y['frame'] for y in ev['sourceDates']],'exact three-date frame');spec=ev['threeDateCameraFixed']
   eye=Vector(spec.get('eyeM',spec.get('eye')));aim=Vector(spec.get('aimM',spec.get('aim')));d=cam.data.copy();d.name='Temporary source-linked proof camera data';cp=bpy.data.objects.new('Temporary source-linked proof camera',d);scene.collection.objects.link(cp)
   cp.location=eye;cp.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();d.lens=spec['lensMM'];d.sensor_fit='VERTICAL';d.sensor_height=24.;d.clip_start=.005;d.dof.use_dof=True;d.dof.aperture_fstop=10.;d.dof.focus_distance=(aim-eye).length;scene.camera=cp;r['temporarySourceCamera']=spec;r['temporaryCameraNotSaved']=True
  need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL','same actual native render quality')
  scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2
  scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
  tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'private exact scratch')
  rawpath=tmp/'actual-c312.png';scene.render.filepath=str(rawpath);bpy.ops.render.render(write_still=True)
  raw=rawpath.read_bytes();safe,idat,raster=clean_png(raw)
  with a.out.open('xb') as h:h.write(safe)
  r.update({'actualRendered':True,'renderedFrame':a.frame,'shot':a.shot,'camera':scene.camera.name,'actualPriorInspectSHA256':a.inspect_sha256,'actualPriorFrameEvaluation':prev,'sameSceneNoDuplicateTopologyAllocationDuringRender':True,'resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN','pngSHA256':sha(a.out),'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True})
 need(sha(file)==b['compactSHA256'],'exact native source not modified')
 r.update({'sourceUnchanged':True,'wallSeconds':round(time.monotonic()-t,3),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 with a.report.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
if __name__=='__main__':main()
