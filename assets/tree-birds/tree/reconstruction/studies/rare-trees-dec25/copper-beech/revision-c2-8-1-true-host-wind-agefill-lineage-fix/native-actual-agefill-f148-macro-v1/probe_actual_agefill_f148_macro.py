#!/usr/bin/env python3
"""One actual early native f148 Copper age-fill leaf/host macro."""
from pathlib import Path
import hashlib,json,struct,zlib,argparse,sys,time,resource,os
import bpy,_cycles,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
Q=Path(__file__).resolve().parent;D=Q.parent
SCOPE='dd40c5bda0b819cb51d5b94fa9e0092a03cd39c06e5d5bcca25b91af16c9a086'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def coords(v,n):
 a=np.empty(n*3,dtype='<f4');v.foreach_get('co',a);need(np.isfinite(a).all(),'finite actual native source points');return a.reshape(n,3)
def field(m,k):
 v=m.attributes[k];need(v.domain=='POINT' and v.data_type=='FLOAT','actual original scalar point field');x=np.empty(len(v.data),dtype='<f4');v.data.foreach_get('value',x);return x
def clean_png(raw):
 sig=bytes((137,80,78,71,13,10,26,10));need(len(raw)<8*1024**2 and raw.startswith(sig),'actual native PNG');pos=8;safe=bytearray(sig);ID=bytearray();types=[]
 while pos<len(raw):
  n=struct.unpack_from('>I',raw,pos)[0];k=raw[pos+4:pos+8];e=pos+12+n;need(e<=len(raw) and zlib.crc32(raw[pos+4:e-4])==struct.unpack_from('>I',raw,e-4)[0],'native PNG CRC')
  if not types:need(k==b'IHDR' and struct.unpack_from('>IIBBBBB',raw,pos+8)==(360,640,8,2,0,0),'exact RGB8 native portrait')
  types.append(k)
  if k in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[pos:e])
  if k==b'IDAT':ID.extend(raw[pos+8:e-4])
  pos=e
  if k==b'IEND':break
 raster=zlib.decompress(ID);need(pos==len(raw) and types[-1]==b'IEND' and len(raster)==640*1081 and all(v<=4 for v in raster[::1081]),'actual native raster exact')
 return bytes(safe),hashlib.sha256(ID).hexdigest(),hashlib.sha256(raster).hexdigest()
def physical_point(pos,r):
 C=r.mean(0);v=r-C;N=np.cross(v[0],v[max(1,len(v)//4)]);N/=np.linalg.norm(N);X=v[0]-N*np.dot(v[0],N);X/=np.linalg.norm(X);Y=np.cross(N,X);poly=np.column_stack((v@X,v@Y));p=pos-C;t=np.array((p@X,p@Y));w=np.roll(poly,-1,axis=0);dy=w[:,1]-poly[:,1];inc=((poly[:,1]>t[1])!=(w[:,1]>t[1]));cross=poly[:,0]+np.divide((t[1]-poly[:,1])*(w[:,0]-poly[:,0]),dy,out=np.zeros(len(r)),where=np.abs(dy)>1e-20);ins=np.count_nonzero(inc&(t[0]<cross))%2==1;dd=w-poly;u=np.clip(np.sum((t-poly)*dd,1)/np.maximum(np.sum(dd*dd,1),1e-25),0,1);dis=float(np.min(np.linalg.norm(poly+u[:,None]*dd-t,axis=1)));need(ins and dis>0.,'actual measured original leaf base inside physical assigned parent ring');return C,dis
def main():
 p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--execution',choices=('BOUNDED_COPPER_C281_ACTUAL_AGEFILL_F148_MACRO_ONLY',),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);start=time.monotonic()
 sp=Q/'SCOPE.json';need(H(sp)==SCOPE,'exact reviewed physical source scope');s=J(sp);V=D/'native-true-host-wind-stock-v6-1';ep=V/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';bp=V/'NATIVE-TRUE-HOST-WIND-PINS.json';ip=D/'proof-native-true-host-wind-timing-readback-v2'/(s['nativeFileStem']+'.compact.inspect.json')
 need(H(ep)==s['actualCurrentExpectedStockSHA256'] and H(bp)==s['actualLocalBindingSHA256'] and H(ip)==s['actualSuccessfulNativePhysicalStockSHA256'],'exact actual previous successful native physical stock')
 file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(s['nativeFileStem']+'.portable.blend') and H(file)==s['actualNativeCompactSHA256'] and bpy.app.version[:3]==(4,3,2),'actual exact native scene')
 out=D/'proof-native-agefill-f148-macro';need(a.report.parent==a.output.parent==out and not a.report.exists() and not a.output.exists(),'fresh actual source macro outputs')
 sys.path.insert(0,str(D/'src'));import host_wind_routes as w
 scene=bpy.context.scene;oldcam=scene.camera;need(oldcam.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and not bpy.data.libraries and not any(im.source=='FILE' for im in bpy.data.images),'actual complete original native source')
 q=s['actualExactOriginalAgeFillSourceTarget'];f=148;i=q['originalRow'];scene.frame_set(f);bpy.context.view_layer.update();ob=bpy.data.objects['Attachment cloud • age-fill leaf'];m=ob.data;keys=[v for v in m.shape_keys.key_blocks if v.name.startswith('0148 ')];need(len(keys)==1,'actual exact physical age-fill source key');raw=coords(keys[0].data,len(m.vertices));need(F(raw)==s['actualCurrentExactAgeFillNativeSourceKeySHA256'] and int(field(m,'Support axis ordinal')[i])==q['ownerOrdinal'] and float(field(m,'Start frame')[i])<f<float(field(m,'Release frame')[i]),'exact source role and earlier actual leaf source physical key')
 dep=bpy.context.evaluated_depsgraph_get();p0=(raw+w.wind_offsets(raw,f))[i].astype(float);matches=[]
 for inst in dep.object_instances:
  if not inst.is_instance or inst.parent is None or inst.parent.original.name!=ob.name or np.min(np.abs(np.asarray(inst.matrix_world.to_scale())))<=1e-5:continue
  mtx=inst.matrix_world.copy();err=float(np.linalg.norm(np.asarray(mtx.translation,float)-p0))
  if err<.00030:
   leaf=inst.object;need(leaf.type=='MESH' and len(leaf.data.vertices)>20,'actual full leaf donor mesh instance')
   pts=np.asarray([tuple(mtx@v.co) for v in leaf.data.vertices],float)
   faces=[(float(p.area),list(map(int,p.vertices))) for p in leaf.data.polygons if p.area>0.]
   matches.append((leaf.original.name,mtx,err,pts,faces))
 need(len(matches)==1,'actual unique original target visible native instance')
 leafname,mat,err,leafpts,faces=matches[0];anchor=np.asarray(mat.translation,float);tip=leafpts[np.argmax(np.linalg.norm(leafpts-anchor,axis=1))]
 leaf_dir=tip-anchor;L=float(np.linalg.norm(leaf_dir));need(L>.01,'actual original real-size leaf extent');leaf_dir/=L
 facecent=[]
 for area,indices in faces:
  v0=leafpts[indices].mean(0);frac=float(np.dot(v0-anchor,leaf_dir)/L)
  if .35<frac<.88:facecent.append((area,v0))
 need(facecent,'actual real leaf blade sample points');facecent.sort(key=lambda x:x[0],reverse=True);lr=[Vector(facecent[0][1]),Vector(facecent[len(facecent)//5][1])]
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];ev=wood.evaluated_get(dep);m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  v=coords(m.vertices,len(m.vertices)).astype(float);b,n=q['parentBase'],q['parentSide'];u=q['parentSectionFraction'];P0=v[b:b+n];P1=v[b+n:b+2*n];r=(1-u)*P0+u*P1;C,margin=physical_point(anchor,r)
 finally:ev.to_mesh_clear()
 need(abs(margin-s['actualCurrentVerifiedNativeEarlyPhysicalSeat']['actualPhysicalParentRingSignedMarginM'])<4e-6,'actual same previous real native host ring contact verified')
 par=P1.mean(0)-P0.mean(0);par/=np.linalg.norm(par);side=np.cross(par,leaf_dir)
 if np.linalg.norm(side)<.05:side=np.cross(par,(0.,0.,1.))
 need(np.linalg.norm(side)>.05,'actual distinct physical leaf host optical viewpoint');side/=np.linalg.norm(side)
 aim=Vector(.62*anchor+.38*tip);pts=np.vstack((P0,P1,r,leafpts))
 d=oldcam.data.copy();d.name='Temporary actual f148 corrected leaf seat optics';d.animation_data_clear()
 cam=bpy.data.objects.new('Temporary physical age-fill leaf host camera',d);scene.collection.objects.link(cam);d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=24.;d.lens=65.;d.clip_start=.001;d.clip_end=160.;d.shift_x=0.;d.shift_y=0.;d.dof.focus_object=None;d.dof.use_dof=True;d.dof.aperture_fstop=16.
 scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.camera=cam;oldview=(oldcam.matrix_world.translation-aim).normalized();choices=[];near=max(.006,float(np.linalg.norm(r-C,axis=1).max())*1.4)
 for sign in (1.,-1.):
  dr=Vector(side*sign).normalized();distance=max(.12,L*65./(24.*360./640.)*.75)
  for _ in range(18):
   eye=aim+dr*distance;cam.location=eye;cam.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();d.dof.focus_distance=distance;bpy.context.view_layer.update()
   ndc=[tuple(world_to_camera_view(scene,cam,Vector(v0))) for v0 in pts]
   lo=min(p[0] for p in ndc);hi=max(p[0] for p in ndc);yl=min(p[1] for p in ndc);yh=max(p[1] for p in ndc)
   if lo>.08 and hi<.92 and yl>.08 and yh<.92 and min(v[2] for v in ndc)>0.:break
   distance*=1.14
  else:raise RuntimeError('exact original leaf and real host section do not fit full portrait')
  dep=bpy.context.evaluated_depsgraph_get();hits=[]
  for j,target in enumerate([Vector(C)]+lr):
   line=target-eye;hit,loc,norm,idx,obj,mat0=scene.ray_cast(dep,eye,line.normalized(),distance=line.length+near)
   wanted=(obj and obj.original==wood) if j==0 else (obj and obj.original.name in (leafname,ob.name))
   hits.append(bool(hit and wanted and (loc-target).length<(near if j==0 else .007)))
  choices.append({'eyeM':list(eye),'distanceM':float(distance),'sourceProjectionNDC':[float(lo),float(hi),float(yl),float(yh)],'actualHostAndLeafVisibilityRays':hits,'originalCameraSideAgreement':float(dr.dot(oldview))})
 choice=max(choices,key=lambda q:(int(q['actualHostAndLeafVisibilityRays'][0])+int(any(q['actualHostAndLeafVisibilityRays'][1:])),sum(q['actualHostAndLeafVisibilityRays']),q['originalCameraSideAgreement']))
 need(choice['actualHostAndLeafVisibilityRays'][0] and any(choice['actualHostAndLeafVisibilityRays'][1:]),'actual real host and selected leaf occluded in both views, hold without scene hiding')
 cam.location=Vector(choice['eyeM']);cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();d.dof.focus_distance=choice['distanceM'];bpy.context.view_layer.update()
 need(_cycles.with_openimagedenoise and scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL','actual original stock CPU OIDN')
 scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.cycles.denoising_use_gpu=False;scene.cycles.denoiser='OPENIMAGEDENOISE'
 tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'original guarded private raw output');rawfile=tmp/'native-agefill-f148.png';scene.render.filepath=str(rawfile);bpy.ops.render.render(write_still=True);rawpng=rawfile.read_bytes();safe,idat,raster=clean_png(rawpng)
 with a.output.open('xb') as h:h.write(safe)
 need(H(file)==s['actualNativeCompactSHA256'],'actual original source unchanged')
 report={'kind':'Actual native early age-fill corrected leaf base and physical host macro, temporary camera only','sourceSHA256':s['actualNativeCompactSHA256'],'actualPriorSuccessfulStockSHA256':s['actualSuccessfulNativePhysicalStockSHA256'],'sourceUnchanged':True,'actualRendered':True,'renderedFrame':148,'actualOriginalAgeFillRow':i,'actualOriginalHost':q['actualOwner'],'actualOriginalPriorMeasuredSourceGapM':s['oldMeasuredSourcePhysicalGap']['oldLinearInterpolatedBaseToAllAssignedTubeBoxLowerBoundM'],'actualInstancePositionErrorM':err,'actualCurrentPhysicalParentRingMarginM':margin,'actualExactBaseWorldM':list(map(float,anchor)),'actualLeafExtentM':L,'actualPhysicalCameraAimM':list(aim),'actualCameraSelection':choice,'actualBothPhysicalViewSideTests':choices,'noOriginalGeometryHiddenOrChanged':True,'notOldNewPixelPairOrWholeTreeAcceptance':True,'resolution':[360,640],'nativeStockCPUOIDNSamples':16,'pngSHA256':H(a.output),'rawNativePNGSHA256':hashlib.sha256(rawpng).hexdigest(),'criticalOnlyPreservedIDATSHA256':idat,'exactInflatedFilteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True,'wallSeconds':round(time.monotonic()-start,3),'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)}
 with a.report.open('x') as h:json.dump(report,h,indent=2,sort_keys=True);h.write(chr(10))
if __name__=='__main__':main()
