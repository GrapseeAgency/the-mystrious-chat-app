#!/usr/bin/env python3
"""Actual independently stocked final source matched optic. Original ray
root/fork/portrait, plus real arm02 aperture/shaft anchored macro with fixed
same-source camera plan match. No native source save, no artistic acceptance.
"""
import argparse,hashlib,json,resource,sys,time,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
BASE={'rising-sun-redbud':'revision-c3-9-true-root-collar-continuity','copper-beech':'revision-c2-9-persistent-spray-wood-node-leaves'}
INV={'rising-sun-redbud':'revision-c3-10-l-exact-c39-local-leaf-transfer','copper-beech':'revision-c2-11-1-physical-root-aperture-receipt-key-fix'}
FRAMES={'rising-sun-redbud':(82,152,282,347,410,467,515,560,651),'copper-beech':(82,161,282,365,470,548,583,651)}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def coords(k,n):
 v=np.empty((n,3),dtype='<f4');k.data.foreach_get('co',v.ravel());return v
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(BASE),required=True);p.add_argument('--view',choices=('root-original','fork-original','arm01-measured','arm02-measured','arm03-measured','bole-measured','portrait-original'),required=True);p.add_argument('--frame',type=int,required=True)
 for n in ('master','stock','png','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','stock-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--match',type=Path);p.add_argument('--match-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);S=ROOT/a.species
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.stock)==a.stock_sha,'actual input exact')
 need(a.master.resolve().is_relative_to(S) and a.stock.resolve().is_relative_to(S) and all(not x.exists() and x.parent.resolve().is_relative_to(S) and not x.is_symlink() for x in (a.png,a.report)),'actual species custody and fresh output')
 st=J(a.stock);need(st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['species']==a.species and st['actualSceneSHA256']==a.master_sha and st['stage'] in ('species-bark-finish','redbud-physical-bark-relief','copper-fagus-physical-bole-collar','root-clear-groundcover','seasonal-root-clear-groundcover','redbud-root03-crest-taper','copper-fagus-aerial-collar-contact-v9','redbud-root03-natural-crest-burial'),'actual fresh independently reopened physical art stock')
 sys.path.insert(0,str(S/INV[a.species]/'src'));import parent_scene_source_inventory as I
 need(I.jhash(I.snapshot())==st['actualInventorySHA256'],'actual independently reopened full scene stock before optic')
 need((a.view=='portrait-original' and a.frame in FRAMES[a.species]) or (a.view!='portrait-original' and a.frame==282),'exact allowed life phase source frame')
 sc=bpy.context.scene;wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];key=wood.data.shape_keys.key_blocks[-1];v=coords(key,len(wood.data.vertices));need(F(v)==st['wood']['coordinates']['282'],'actual current mature source wood shape exact')
 sc.frame_set(a.frame);bpy.context.view_layer.update();anchor=None;bole_anchor=None
 if a.view=='root-original':
  cam=bpy.data.objects['C2 root plate close'];border=[.10,.95,.25,.75]
 elif a.view=='fork-original':
  cam=bpy.data.objects['C2 shared fork close'];border=[.10,.90,.18,.82]
 elif a.view=='portrait-original':
  cam=bpy.data.objects['Main lifecycle portrait'];border=None
 elif a.view=='bole-measured':
  # Lower bole trunk silhouette review using only actual invariant source
  # ring centers (opposite paired physical changes preserve exact sums),
  # original nominal species radius and original root camera azimuth.
  # Same baseline/candidate framing, no recentering on new outer bulges.
  sys.path.insert(0,str(S/BASE[a.species]/'src'));import cambial_wood as cw
  sp,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);need(len(meta)==len(v),'actual same indexed mature source layout')
  if a.species=='copper-beech':
   proof=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-AXIS-V4-PROOF.json';need(H(proof)=='f32960c58f706e43258476f6052db0f031eca7a6f594664c6bdcf841ff65cde3','actual independently measured Fagus physical lower bole ring scope');r=J(proof);js=[x['sourceRing'] for x in r['actualMeasuredBoleSilhouetteRingWidths']]
  else:js=list(range(14,59))
  b,n,tr=L['stem'];ids=np.asarray([np.arange(b+j*n,b+(j+1)*n) for j in js]);rings=v[ids].astype(float);sums=rings.sum(1);bole_anchor=hashlib.sha256(np.asarray(sums,dtype='<f8').tobytes()).hexdigest();centers=sums/n;world=np.asarray([tuple(wood.matrix_world@Vector(q)) for q in centers]);aim=(world[0]+world[-1])*.5
  old=bpy.data.objects['C2 root plate close'];direct=np.asarray(tuple(old.location),float)-aim;direct[2]=0.;direct/=max(float(np.linalg.norm(direct)),1e-12)
  span=max(float(np.ptp(world[:,2])),2.*float(sp['R'])/(360./640.));distance=span*51./24.*1.40;eye=aim+direct*distance+np.asarray([0.,0.,.04*span]);cam_data=bpy.data.cameras.new('Measured invariant actual lower bole macro');cam=bpy.data.objects.new('Measured invariant actual lower bole macro',cam_data);sc.collection.objects.link(cam);cam.location=Vector(eye);cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24.;cam.data.lens=51.;cam.data.clip_start=.005;cam.data.clip_end=160.;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=10.;cam.data.dof.focus_distance=(Vector(aim)-cam.location).length;border=[.08,.92,.12,.88]
 else:
  # The selected actual source host aperture and true child shaft are
  # preserved in both baseline and latest source candidates. A plan
  # derived only from those invariant coordinates avoids flattering
  # reframing the branch to make a small correction look larger.
  sys.path.insert(0,str(S/BASE[a.species]/'src'));import cambial_wood as cw
  _,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);need(len(meta)==len(v),'actual indexed mature source layout')
  k='arm/'+a.view[3:5];need(k in ('arm/01','arm/02','arm/03'),'actual selected aerial primary source owner');s=L.sockets[k];b,n,z=L[k];ix=np.r_[np.asarray(s['boundary'],int),np.arange(b,b+2*n)];anchor=F(v[ix]);points=np.array([tuple(wood.matrix_world@Vector(q)) for q in v[ix]],float);nb=len(s['boundary']);ring=points[:nb];p0=points[nb:nb+n].mean(0);p1=points[nb+n:].mean(0);center=ring.mean(0);tangent=p1-p0;tangent/=max(float(np.linalg.norm(tangent)),1e-12);aim=center*.65+p0*.35;span=max(float(np.linalg.norm(ring-center,axis=1).max()*2),float(np.linalg.norm(points[nb:nb+n]-p0,axis=1).max()*2));side=np.cross(np.asarray([0.,0.,1.]),tangent);side/=max(float(np.linalg.norm(side)),1e-12)
  original=bpy.data.objects['C2 shared fork close'];old=np.asarray(tuple(original.location),float)
  if np.dot(side,old-aim)<0:side=-side
  eye=aim+side*span*3.50+np.asarray([0.,0.,span*.58]);cam_data=bpy.data.cameras.new('Measured actual '+k+' source macro');cam=bpy.data.objects.new('Measured actual '+k+' source macro',cam_data);sc.collection.objects.link(cam);cam.location=Vector(eye);cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24.;cam.data.lens=51.;cam.data.clip_start=.005;cam.data.clip_end=160.;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=10.;cam.data.dof.focus_distance=(Vector(aim)-cam.location).length;border=[.08,.92,.20,.80]
 sc.camera=cam;bpy.context.view_layer.update()
 plan={'camera_view':a.view,'camera_matrix':[list(x) for x in cam.matrix_world],'camera_lens_mm':float(cam.data.lens),'sensor_fit':cam.data.sensor_fit,'sensor_width':float(cam.data.sensor_width),'sensor_height':float(cam.data.sensor_height),'focus_distance':float(cam.data.dof.focus_distance),'fstop':float(cam.data.dof.aperture_fstop),'depth_of_field':bool(cam.data.dof.use_dof),'original_raster':[360,640],'ray_border':border,'source_arm02_anchor_sha256':anchor if a.view=='arm02-measured' else None,'frame':a.frame}
 if a.view in ('arm01-measured','arm03-measured'):plan['source_selected_actual_arm']=k;plan['source_'+a.view[:5]+'_anchor_sha256']=anchor
 if bole_anchor is not None:plan['source_bole_center_anchor_sha256']=bole_anchor;plan['source_bole_rings']=js
 if a.match:
  need(a.match_sha and a.match.resolve().is_relative_to(S) and H(a.match)==a.match_sha,'exact independent baseline optic receipt')
  m=J(a.match);need(m['species']==a.species and m['nativeRendered'] and m['cameraPlan']==plan and m['actualSceneSHA256']!=a.master_sha,'actual prior baseline same exact measured ray plan')
 else:need(not a.match_sha,'no unmatched receipt SHA')
 sc.render.resolution_x=360;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.use_border=border is not None;sc.render.use_crop_to_border=border is not None
 if border:sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=border
 sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_stamp=False;sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.denoising_use_gpu=False;sc.render.filepath=str(a.png)
 # A preoptic plan receipt may survive an actual render hold without
 # misrepresenting a missing frame as a completed optic.
 pre=a.report.with_name('actual-physical-art-before-optic.json');need(not pre.exists(),'fresh preoptic camera checkpoint');r={'kind':'Actual independently stocked native physical art same-ray optical scout; no visual acceptance','species':a.species,'actualSceneSHA256':a.master_sha,'actualStockSHA256':a.stock_sha,'actualOriginalMatureWoodSHA256':F(v),'actualNativeFrame':a.frame,'cameraPlan':plan,'actualMatchedBaselineReceiptSHA256':a.match_sha if a.match else None,'nativeRendered':False,'visualAcceptance':False,'sourceUnchanged':True};pre.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
 bpy.ops.render.render(write_still=True);need(a.png.is_file() and H(a.master)==a.master_sha and H(a.stock)==a.stock_sha,'actual optic present, original files untouched')
 r.update({'nativeRendered':True,'imageSHA256':H(a.png),'imageBytes':a.png.stat().st_size,'cpuSamples':8,'actualRawCyclesNoDenoising':True,'nativeOpticLimit':'Raw eight-sample source scout (not production), review actual pixels against identical baseline rays','wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss});a.report.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print('ACTUAL_PHYSICAL_ART_OPTIC',H(a.report),H(a.png),flush=True)
if __name__=='__main__':main()
