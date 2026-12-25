#!/usr/bin/env python3
"""Stock leader independent readback, actual seats and separately coordinated young optics."""
import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib
from collections import Counter
from pathlib import Path
import bpy,_cycles
import numpy as np
from mathutils import Vector
R=Path(__file__).resolve().parents[1];N=None
TOKEN='BOUNDED_EXACT_NEW_LEADER_STOCK_PROBE'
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

Q=Path(__file__).resolve().parent
EXPECTED={'revision-c3-2-living-shoot-tip':'ef2b22e293b2b7d72f3ef16c549a424d203bdb1ef2f8e80dd8dc9760b5c00dad','revision-c2-3-1-synced-leader':'7a808c39e38ccdad77942076a9dc729685dc8b613df7fb496f545ea01c605018'}
LEAF='leader juvenile leaf';APEX='leader active shoot apex';TBU='leader terminal winter bud';LBU='leader lateral winter bud'
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def xyz_hash(data,n):
 v=np.empty(n*3,dtype='<f4');data.foreach_get('co',v);need(np.isfinite(v).all(),'actual native finite shape coordinates')
 return F(v)
def point_attr(m,name,kind):
 x=m.attributes[name];need(x.domain=='POINT' and x.data_type==kind and len(x.data)==len(m.vertices),'actual native point field '+name)
 v=np.empty((len(x.data),3) if kind=='FLOAT_VECTOR' else len(x.data),dtype='<f4')
 x.data.foreach_get('vector' if kind=='FLOAT_VECTOR' else 'value',v.ravel());need(np.isfinite(v).all(),'finite native attr '+name)
 return v
def deck(ob,e):
 values={int(f):h for f,h in e['keys'].items()};dates=sorted(values);m=ob.data;n=len(m.vertices);need(n==e['points'],'actual same station/wood count')
 if len(set(values.values()))==1:
  need(m.shape_keys is None and xyz_hash(m.vertices,n)==values[dates[0]],'actual static coordinate source')
  return {'name':ob.name,'points':n,'staticAllDatesByteExact':True}
 need(m.shape_keys and len(m.shape_keys.key_blocks)==len(dates),'actual exact shape deck count')
 for f,k in zip(dates,m.shape_keys.key_blocks):
  need(f==1 or k.name.startswith(f'{f:04} '),'actual key date label')
  need(xyz_hash(k.data,n)==values[f],'actual saved native float32 pose hash '+ob.name+' f'+str(f))
 return {'name':ob.name,'points':n,'shapeKeys':len(dates),'allStoredCoordinateHashesExact':True}
def native_group_decks(e,author):
 info={x['group']:x for x in author['organAssets']};old=e['expectedSavedOlderOrganDecks'];new=e['expectedSavedNewLeaderDecks']
 need(set(info)==set(old)|set(new),'actual author old/new group roster')
 rr=[];actualAttrs={}
 for name,x in list(old.items())+list(new.items()):
  ob=bpy.data.objects['Attachment cloud • '+name];m=ob.data;res=deck(ob,x);need(info[name]['stations']==x['points'],'native author group count')
  if 'landingSHA256' in x:
   v=point_attr(m,'Drift and true grade','FLOAT_VECTOR');need(F(v)==x['landingSHA256'],'actual original/new landing attribute changed '+name);res['actualLandingHashExact']=True
  if name in new:
   fields0={}
   flds=x['pointFloat32Fields']
   for label,h in flds.items():
    v=point_attr(m,label,'FLOAT');need(F(v)==h,'actual exact new native attr '+label+' '+name);fields0[label]=v
   angles=point_attr(m,'Station attitude','FLOAT_VECTOR');wanted=np.asarray([tuple(Vector(v).normalized().to_track_quat(x['nodeOrientationLocalTrack'],'Z' if x['nodeOrientationLocalTrack']!='Z' else 'Y').to_euler('XYZ')) for v in x['sourceAxesForNativeEuler']],dtype='<f4')
   need(np.allclose(angles,wanted,rtol=0,atol=2e-6),'actual native attachment orientation')
   res['actualNewNativePointFieldsExact']=True;res['actualNativeOrientationWitnessExact']=True
   if name==LEAF:
    release=point_attr(m,x['actualFrozenReleaseAttribute'],'FLOAT_VECTOR');need(F(release)==x['actualFrozenReleaseSHA256'],'actual new frozen release field')
    fields0['releaseAnchor']=release;fields0['groundDrift']=point_attr(m,'Drift and true grade','FLOAT_VECTOR');res['actualNewFrozenReleaseHashExact']=True
   actualAttrs[name]=fields0
  rr.append(res)
 donor=bpy.data.objects[info[APEX]['prototype']];m=donor.data;x=e['expectedNewActiveApexDonor']
 need(len(m.vertices)==x['verts'] and len(m.polygons)==x['faces'] and m.shape_keys and len(m.shape_keys.key_blocks)==2,'actual folded apex donor topology')
 need(xyz_hash(m.shape_keys.key_blocks[0].data,len(m.vertices))==x['basisFloat32SHA256'] and xyz_hash(m.shape_keys.key_blocks[1].data,len(m.vertices))==x['establishedShapeFloat32SHA256'],'actual young/established apex donor geometry hashes')
 return rr,actualAttrs,{'object':donor.name,'verts':len(m.vertices),'faces':len(m.polygons),'bothNativeShapeCoordinateHashesExact':True}
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def approximate_stem(pos,cent,radius):
 a=cent[:-1];v=cent[1:]-a;t=np.clip(np.sum((np.asarray(pos)-a)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1e-23),0,1)
 n=a+t[:,None]*v;d=np.linalg.norm(np.asarray(pos)-n,axis=1);i=int(np.argmin(d));rad=float(radius[i]*(1-t[i])+radius[i+1]*t[i])
 return float(d[i]),rad,float(abs(d[i]-rad))
def verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs):
 scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ob=wood.evaluated_get(dep);m=ob.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  expected=int(np.count_nonzero((birth<=f)&(f<end)));need(len(m.polygons)==expected and len(m.vertices)==len(wood.data.vertices),'actual native face/vertex roster')
  evaluated_fields=fields(m,hashes);active=np.zeros(len(m.vertices),bool);ec=Counter();orientation=Counter();amin=float('inf');zero=0
  for p in m.polygons:
   vs=tuple(p.vertices);need(len(vs)>=3 and len(vs)==len(set(vs)),'duplicate actual polygon vertex')
   active[np.asarray(vs,int)]=True;area=float(p.area);need(math.isfinite(area),'finite native face area');amin=min(amin,area);zero+=area<=1e-17
   for i,u in enumerate(vs):
    v=vs[(i+1)%len(vs)];k=(min(u,v),max(u,v));ec[k]+=1;orientation[k]+=1 if u<v else -1
  bad=sum(v!=2 for v in ec.values());bo=sum(v!=0 for v in orientation.values())
  xyz=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',xyz)
  need(np.isfinite(xyz).all() and bad==bo==zero==0,'actual source topology/closure failed f'+str(f))
  del ec,orientation
  ring=e['nativeCapRingVertexIndices'];need(len(ring)>4 and active[np.asarray(ring,int)].all(),'actual native cap face active')
  n=len(ring);endidx=ring[-1]+1;need(endidx%n==0,'exact native stem ring roster')
  tube=xyz.reshape(-1,3)[:endidx].astype(float).reshape(-1,n,3)
  world=np.asarray(ob.matrix_world,dtype=float);tube=tube@world[:3,:3].T+world[:3,3]
  cent=tube.mean(axis=1);radius=np.linalg.norm(tube-cent[:,None,:],axis=2).mean(axis=1);cap=cent[-1]
  clocks=[]
  for name,node,curve,keys in mats:
   v=float(curve.evaluate(f));obs=float(node.outputs[0].default_value);need(abs(v-min(282.,float(f)))<1e-5 and abs(obs-v)<1e-5,'actual native age material clock');clocks.append({'material':name,'value':obs})
  # Actual Geometry Nodes native evaluated instance matrices; source roster
  # alone cannot prove that a bud or young leaf is really present.
  locs={k:[] for k in attrs}
  for inst in dep.object_instances:
   if not inst.is_instance or inst.parent is None:continue
   n0=inst.parent.original.name
   if not n0.startswith('Attachment cloud • '):continue
   k=n0.split(' • ',1)[1]
   if k not in locs:continue
   scale=inst.matrix_world.to_scale()
   if min(abs(x) for x in scale)<1e-5:continue
   locs[k].append([float(v) for v in inst.matrix_world.translation])
  result={}
  for k,v in locs.items():
   aa=attrs[k];b0=aa['Start frame'];end0=aa['Exit frame'];size=aa['Specimen scale']*ease((f-b0)/aa['Open span'])*ease((end0-f)/aa['Senescence span'])
   visible=(f>b0-.01)&(f<end0);expected_visible=int(np.count_nonzero(visible & (size>1e-4)));potential=int(np.count_nonzero(visible & (size>0.)))
   # Very near-zero shrink can reduce a rendered/native instance scale
   # below the readout threshold. Actual nonzero real group cannot exceed
   # its source visibility roster; normal-sized onsets independently match.
   need(expected_visible<=len(v)<=potential,'actual native leader visible group count '+k+' f'+str(f))
   result[k]={'actualVisibleNativeInstanceCount':len(v),'expectedNonTinyVisibleCount':expected_visible,'potentialSourceCount':potential,'actualNativeInstanceWorldPositionsM':v}
  for k in (APEX,TBU):
   if k not in locs or not locs[k]:continue
   need(len(locs[k])==1,'actual one active apex/bud instance per group')
   dist=float(np.linalg.norm(np.asarray(locs[k][0])-cap));tol=max(.0004,min(.003,float(radius[-1])*.42))
   need(dist<=tol,'actual native terminal organ not physically close to live cap f'+str(f))
   result[k].update({'actualDistanceToEvaluatedCapCentreM':dist,'physicalSeatToleranceM':tol})
  if f in (17,18,38,51):
   # Actual newly added leaves have not begun dropping at these dates.
   # Approximate proximity to actual evaluated stem ring envelope; not an
   # exact per-face collision or leaf topological contact claim.
   for v in locs[LEAF]:
    radial,r0,err=approximate_stem(v,cent,radius)
    need(err<=max(.0035,r0*.45),'actual early leader leaf too far from stem ring envelope')
   result[LEAF]['actualEarlyLeafInstancesWithinStemRingEnvelope']=True
  if f in (146,147):
   aa=attrs[LEAF];ids=np.flatnonzero((f>=aa['Release frame']+aa['Flight length'])&(f<aa['Exit frame']))
   results=[]
   for i in ids:
    anchor=aa['releaseAnchor'][i].astype(float);d=aa['groundDrift'][i].astype(float);target=anchor+np.array((d[0],d[1],0.));target[2]=d[2]
    if locs[LEAF]:
     dis=min(float(np.linalg.norm(np.asarray(v)-target)) for v in locs[LEAF]);results.append({'stationIndex':int(i),'sourceFrozenTargetWorldM':target.tolist(),'actualNearestVisibleInstanceDistanceM':dis})
   need(any(x['actualNearestVisibleInstanceDistanceM']<.0001 for x in results),'actual native landed frozen new leader leaf target not observed')
   result[LEAF]['actualLandedTargetWitnesses']=results
  return {'frame':f,'actualEvaluatedPolygonCount':expected,'evaluatedVertexCount':len(m.vertices),'boundaryOrNonmanifoldEdges':bad,'orientationErrors':bo,'essentiallyZeroAreaFaces':zero,'minimumNativePolygonAreaM2':amin,'actualEvaluatedBarkPointFieldsExact':evaluated_fields,'actualMaterialAgeClock':clocks,'actualEvaluatedStemCapCentreWorldM':cap.tolist(),'actualEvaluatedCapMeanRadiusM':float(radius[-1]),'actualNewLeaderInstances':result}
 finally:ob.to_mesh_clear()
def main():
 ep=Q/'EXPECTED-STOCK-LEADER-READBACK.json';need(R.name in EXPECTED and sha(ep)==EXPECTED[R.name],'exact source expectation pin');e=json.loads(ep.read_text());n=e['nativeFileStem'];frames=tuple(sorted(set(e['actualNativeInspectFrames'])|{146,147}))
 p=argparse.ArgumentParser();p.add_argument('kind',choices=('inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--inspect-sha256');p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','young-apex'));p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 t=time.monotonic();scene=bpy.context.scene;file=Path(bpy.data.filepath);bp=Q/'NATIVE-REOPEN-PINS.json';out=R/'proof-native-leader'
 need(sha(bp)==a.pins_sha256 and bpy.app.version[:3]==(4,3,2),'exact actual local binding/stock version');b=json.loads(bp.read_text())
 need(b['expectedStockProofSHA256']==sha(ep) and file==R/'compressed-portable-v1'/(n+'.portable.blend') and sha(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'],'actual local exact native stock compact')
 need(a.report.parent==out and not a.report.exists() and not a.report.is_symlink(),'fresh actual proof path')
 need(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images) and scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'saved self-contained source camera/clock')
 need(scene['taxon']==("Fagus sylvatica 'Purpurea' (Purple-leaved Group)" if e['species']=='copper-beech' else "Cercis canadensis 'JN2'"),'actual species')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;cnt=e['actualExpectedModelCounts'];need(len(m.vertices)==cnt['woodVertices'] and len(m.polygons)==cnt['woodPolygons'] and m.shape_keys and len(m.shape_keys.key_blocks)==len(e['actualExpectedWoodDates']),'actual saved wood roster')
 hashes=e['expectedNativeBarkFieldsSHA256'];saved=fields(m,hashes);mats=materials(wood,hashes)
 cam=bpy.data.objects['C2 root plate close'];rp=e['expectedEarlierActualMatureRootOptics'];need(max(abs(x-y) for x,y in zip(cam.location,rp['eye']))<1e-5 and abs(cam.data.lens-rp['lensMM'])<1e-5,'actual existing original root camera still identical')
 r={'species':e['species'],'edition':R.name,'kind':a.kind,'nativeLoaded':True,'sourceSHA256':b['compactSHA256'],'sourceBytes':b['compactBytes'],'actualBindingReceiptSHA256':a.pins_sha256,'expectedStockProofSHA256':sha(ep),'decodedNeutralRawSHA256':b['neutralRawSHA256'],'actualNativeSavedBarkFields':saved,'actualNativeWoodVertices':len(m.vertices),'actualNativeWoodPolygons':len(m.polygons),'actualNativeWoodPoseCount':len(m.shape_keys.key_blocks)}
 if a.kind=='inspect':
  need(a.out is None and a.shot is None and a.frame is None and a.inspect_sha256 is None,'independent stock inspect only')
  au=R/'deliver'/(n+'.author.json');need(sha(au)==b['actualAuthorReceiptSHA256'],'actual source native author report pin')
  r['actualNativeWoodDeck']=deck(wood,{'points':cnt['woodVertices'],'keys':e['expectedSavedWoodPoseFloat32SHA256']})
  rr,attrs,donor=native_group_decks(e,json.loads(au.read_text()));r['actualNativeOrganDecks']=rr;r['actualNativeApexDonor']=donor
  for label in ('Cambial face start','Cambial face end'):
   x=m.attributes[label];need(x.domain=='FACE' and x.data_type=='FLOAT' and len(x.data)==len(m.polygons),'actual face clock fields')
  birth=np.empty(len(m.polygons),np.float32);end=np.empty_like(birth);m.attributes['Cambial face start'].data.foreach_get('value',birth);m.attributes['Cambial face end'].data.foreach_get('value',end);need(np.isfinite(birth).all() and np.isfinite(end).all() and np.all(birth<end),'actual finite face intervals')
  r['actualEvaluatedNativeFrames']=[verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs) for f in frames];r['actualRendered']=False
  r['allOriginalAndNewNativeStoredPoseFieldsExact']=True
 else:
  ip=out/(n+'.compact.inspect.json');need(sha(ip)==a.inspect_sha256,'actual independent stock proof exact');ij=json.loads(ip.read_text());need(ij['sourceSHA256']==b['compactSHA256'] and ij['actualBindingReceiptSHA256']==a.pins_sha256 and ij['allOriginalAndNewNativeStoredPoseFieldsExact'] and ij['sourceUnchanged'] and not ij['actualRendered'],'actual independent readback source exact')
  prev=next(x for x in ij['actualEvaluatedNativeFrames'] if x['frame']==a.frame);need(prev['boundaryOrNonmanifoldEdges']==prev['orientationErrors']==prev['essentiallyZeroAreaFaces']==0 and _cycles.with_openimagedenoise and a.out and a.out.parent==out and a.out.suffix=='.png' and not a.out.exists() and not a.out.is_symlink(),'actual prior native frame and one fresh quality proof')
  need((a.shot=='whole' and a.frame in (17,51)) or (a.shot=='young-apex' and a.frame==18),'only exact selected true optical scope')
  scene.frame_set(a.frame);bpy.context.view_layer.update()
  for _,node,curve,_ in mats:need(abs(float(node.outputs[0].default_value)-float(curve.evaluate(a.frame)))<1e-5,'actual current source material clock')
  if a.shot=='young-apex':
   q=e['proposedYoungPhysicalMacro'];v=Vector(prev['actualEvaluatedStemCapCentreWorldM']);aim=v+Vector(q['sourcePreferredAimOffsetFromActualCapCentreM']);eye=aim+Vector(q['sourcePreferredEyeOffsetFromAimM'])
   d=cam.data.copy();d.name='Temporary physical young apex optical data';o=bpy.data.objects.new('Temporary current cap-anchored young apex camera',d);scene.collection.objects.link(o);o.location=eye;o.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();d.lens=q['physicalLensMM'];d.sensor_fit='VERTICAL';d.sensor_height=q['physicalSensorHeightMM'];d.clip_start=q['clipStartM'];d.dof.use_dof=True;d.dof.aperture_fstop=q['apertureFstop'];d.dof.focus_distance=(aim-eye).length;scene.camera=o
   r['temporaryCameraOnlyNotSaved']={'eyeM':list(eye),'aimM':list(aim),'lensMM':d.lens,'actualPriorEvaluatedCapCentreM':list(v),'distinctMacroNotFullTreeComparison':True}
  need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL','same original CPU OIDN quality')
  scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.use_border=False;scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2
  scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
  tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'private original bounded scratch')
  rawpath=tmp/'native-young-leader.png';scene.render.filepath=str(rawpath);bpy.ops.render.render(write_still=True);raw=rawpath.read_bytes();safe,idat,raster=clean_png(raw)
  with a.out.open('xb') as h:h.write(safe)
  r.update({'actualRendered':True,'renderedFrame':a.frame,'shot':a.shot,'camera':scene.camera.name,'actualPriorInspectSHA256':a.inspect_sha256,'actualPriorNativeFrameEvaluation':prev,'resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN RGB_ALBEDO_NORMAL','pngSHA256':sha(a.out),'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True,'noDuplicateTopologyAllocationBeforeRender':True})
 need(sha(file)==b['compactSHA256'],'native source modified')
 r.update({'sourceUnchanged':True,'wallSeconds':round(time.monotonic()-t,3),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 with a.report.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
if __name__=='__main__':main()
