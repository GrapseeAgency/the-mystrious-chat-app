"""Future actual local close-up of exact selected source floral site.
This exact V246 Rhododendron source has genuine native author,
independent stock readback, and actual physical site 2133/axis 2578
contact witnesses f333/340/358. This renders one exact actual frame only. No native launch,
camera hiding, source save, composited substitute or crop. Root must bind
actual master/stock hashes and a reviewed exact one-frame guard.
"""
import hashlib,json,sys,math,argparse
from pathlib import Path
import bpy
from mathutils import Vector
V=Vector;ROOT=Path(__file__).resolve().parent.parent
OLD=ROOT/'floral-v23-anatomy-scout-prep';Y=ROOT/'floral-v241-matched-optical-prep';E=ROOT/'floral-pair-engine-v2.3-root-ribs';A=ROOT/'floral-v2421-apical-runtime-source';F=ROOT/'floral-v245-young-branch-anatomy-source';V246=ROOT/'floral-v246-mature-cambial-union-source'
for q in (OLD,Y,E,A,F,V246,Path(__file__).resolve().parent):sys.path.insert(0,str(q))
from render_v23_anatomy_scout import fit,new_cam,bbox,bounds,center,sample,record_projection,ray_visible,vtuple
from render_v241_matched_scout import scene_at,camera_signature
from animation_plan import scale_rows,foliage_rows
from apical_node_plan import sample_curve
from chronological_flower_bud_source import corrected_flower_rows
from growing_floral_bud_support import source_bud_position_plan
TARGET={'rhododendron-arboreum':dict(site=2133,axis=2578,frames=(333,340,358),reference=358,taxon='Rhododendron arboreum Sm.',stem='Rhododendron-Arboreum-Crimson-Corymb')}
NATIVE_SOURCE_SHA='3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf'
STOCK_RECEIPT_SHA='4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e'

def need(v,m):
 if not v:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def real_points(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices]
 finally:e.to_mesh_clear()
def source_center_rings(fo,dg):
 # Actual finite central woody donor tube is FIRST 4 rings of 8 vertices.
 # Do not use future adult bounds for the currently scaled native shoot.
 e=fo.evaluated_get(dg);m=fo.data
 need(len(m.vertices)>32 and len(m.polygons)>32,'true source central donor tube geometry missing')
 rings=[[e.matrix_world@m.vertices[8*k+j].co for j in range(8)]for k in range(4)]
 original=[sum((m.vertices[8*k+j].co.copy()for j in range(8)),V((0,0,0)))/8 for k in range(4)]
 L=original[-1].z
 need(L>0 and all(abs(original[k].z-z*L)<4e-7 and math.hypot(original[k].x,original[k].y)<2e-7 for k,z in enumerate((0.,.32,.68,1.))),'actual native source donor central wood ring ordering differs')
 centers=[sum(row,V((0,0,0)))/8 for row in rings]
 radii=[sum((v-c).length for v in row)/8 for row,c in zip(rings,centers)]
 return e,L,rings,centers,radii
def actual_contact(scene,fo,bu,site,dg,slug,revision):
 e,L,rings,cc,radius=source_center_rings(fo,dg);b=bu.evaluated_get(dg);z=(cc[-1]-cc[0]).normalized()
 # Physical local axial projection and actual finite wood radius, not a
 # nominal adult point or arbitrary parent object transform.
 q=b.matrix_world.translation;axial=(q-cc[0]).dot(z);extent=(cc[-1]-cc[0]).length
 u=max(0.,min(1.,axial/extent));rr=radius[0]
 for i,(a,j)in enumerate(zip((0.,.32,.68),(.32,.68,1.))):
  if u<=j:
   rr=radius[i]+(radius[i+1]-radius[i])*(u-a)/(j-a);break
 radial=(q-cc[0]-z*axial).length
 gap=max(0.,axial-extent);rho=slug.startswith('rho')
 source=source_bud_position_plan(site,rho,L);frames=scene.frame_current;sc=float(e.scale.x);need(abs(extent-sc*L)<1e-6,'actual finite growing central wood donor extent disagrees with actual native scale')
 expected=source['source_original_adult_position']
 if revision=='v246'and source['dynamic']:
  expected=tuple(sample_curve([(f,p[k])for f,p in source['rows']],frames)for k in range(3))
 need((b.location-V(expected)).length<3e-6,'actual native bud local physical source pose differs')
 visible=not b.hide_render and b.scale.x>.00001
 if visible and revision=='v246':need(gap<.0005 and radial<=rr+.0005,'actual corrected native floral bud still separated from real supporting wood')
 # V245 diagnostic records positive actual gap faithfully, not a pass
 # of physical source attachment. No corrected assertion weakened.
 return dict(actual_frame=frames,actual_site_axis=int(fo.parent['parent_axis_id']),actual_source_wood_full_length_m=float(L),actual_native_supporting_donor_scale=sc,actual_native_current_wood_extent_m=extent,actual_visible_bud_scale=float(b.scale.x),actual_native_bud_visible=visible,actual_native_bud_pivot_world_m=vtuple(q),actual_native_woody_tip_world_m=vtuple(cc[-1]),actual_native_axial_gap_beyond_true_wood_tip_m=gap,actual_native_radial_position_m=radial,actual_native_true_wood_interpolated_radius_m=rr,actual_source_expected_bud_local_pose_m=vtuple(expected),actual_native_bud_physically_within_radial_axial_support=gap<.0005 and radial<=rr+.0005)
def main():
 p=argparse.ArgumentParser()
 for a in ('input','sha256','stock-receipt','stock-sha256','output'):p.add_argument('--'+a,required=True)
 p.add_argument('--species',choices=sorted(TARGET),required=True);p.add_argument('--revision',choices=('v246',),required=True);p.add_argument('--frames',type=int,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);spec=TARGET[a.species];src=Path(a.input);stockp=Path(a.stock_receipt);out=Path(a.output);f=a.frames
 need(f in spec['frames'] and sha(src)==a.sha256==NATIVE_SOURCE_SHA and sha(stockp)==a.stock_sha256==STOCK_RECEIPT_SHA and not out.exists(),'exact single future native scope required')
 stock=json.loads(stockp.read_text());need(stock['editor_native']and stock['sha256']==a.sha256 and stock['taxon']==spec['taxon'],'actual exact independently stock verified source required')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);scene=bpy.context.scene
 need(scene['taxon']==spec['taxon']and scene.get('v245_chronological_bud_source')and str(scene['revision']).startswith('V2.4.5'if a.revision=='v245'else'V2.4.6'),'actual source revision differs')
 need(scene.get('v246_growing_bud_support_source') and scene['v246_actual_dynamic_bud_support_count']==142 and stock.get('v246_actual_native_growing_floral_bud_proof')and stock['v246_actual_native_growing_floral_bud_proof']['actual_source_requested_site']==2133 and stock['v246_actual_optimized_mixed_seam_count']==14,'actual corrected independently native growing-bud site proof absent')
 actual_stock_contact=next(x for x in stock['v246_actual_native_growing_floral_bud_proof']['actual_native_physical_contact_witnesses']if x['actual_source_frame']==f)
 need((scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(360,640,100)and scene.render.engine=='CYCLES','native actual portrait source dimensions')
 data=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());i=spec['site'];site=data['sites'][i]
 need(site['axis']==spec['axis']and site['flower'],'actual named source site/axis identity differs')
 owner=scene.objects['Shoot seat %04d | axis %d'%(i,spec['axis'])];fo=scene.objects['Evergreen leaf cohort %04d'%i];bu=scene.objects['Resting bud %04d'%i];fl=scene.objects['Open flower %04d'%i]
 need(fo.parent==bu.parent==fl.parent==owner and owner['parent_axis_id']==spec['axis'],'actual real floral seat parent identity differs')
 # A fixed matched camera is derived only at common reference frame when
 # both real shoot and swelling/opening source have reached their scale.
 # Thus neither previous gap nor future corrected moving bud determines a
 # different optical fit. Same exact camera for that individual age set.
 dg=scene_at(scene,spec['reference']);fe,L,rg,cc,rads=source_center_rings(fo,dg)
 need(abs(float(fe.scale.x)-1.)<1e-6,'common real donor reference is not mature')
 b=bu.evaluated_get(dg);c=fl.evaluated_get(dg);centerline=(cc[-1]-cc[0]).normalized()
 pts=bbox(fe)+[v for row in rg for v in row]
 budpts=real_points(bu,dg)if not b.hide_render else[];flowerpts=real_points(fl,dg)if not c.hide_render else[]
 need(budpts or flowerpts,'actual reference floral tissue absent');pts+=budpts+flowerpts
 # Whole real selected woody seat, marked bud/corolla, and original leaves;
 # natural close focus only, not hiding neighboring dense foliage.
 lens=61;target=center(pts);x=V((0.,0.,1.)).cross(centerline)
 if x.length<.06:x=V((1.,0.,0.)).cross(centerline)
 x.normalize();y=centerline.cross(x).normalized();rank=[]
 probes=sample(budpts,18)+sample(flowerpts,18);woodprobes=sample([v for row in rg for v in row],24)
 for k in range(12):
  theta=k*math.tau/12;v=(x*math.cos(theta)+y*math.sin(theta)+centerline*.24).normalized()
  loc,rot,d=fit(pts,target,v,lens,.12)
  wh=sum(ray_visible(scene,dg,loc,q,fo,.004)for q in woodprobes)
  bh=sum(ray_visible(scene,dg,loc,q,bu,.002)for q in sample(budpts,18))if budpts else 0
  fh=sum(ray_visible(scene,dg,loc,q,fl,.003)for q in sample(flowerpts,18))if flowerpts else 0
  if wh>=1 and bh+fh>=2:rank.append((min(wh,bh+fh),wh+bh+fh,-k,loc,rot,(wh,bh,fh)))
 need(rank,'actual true floral and woody site occluded; no geometry hide or fake crop')
 best=max(rank,key=lambda x:x[:3]);dg=scene_at(scene,f);vis={o.name:bool(o.hide_render)for o in scene.objects};cam=new_cam(scene,best[3],best[4],lens,'Actual fixed floral shoot union and biological swell-to-open closeup');contact=actual_contact(scene,fo,bu,site,dg,a.species,a.revision)
 need(actual_stock_contact["actual_native_axial_gap_beyond_true_donor_tip_m"]<.0005 and actual_stock_contact["actual_native_bud_radial_position_m"]<=actual_stock_contact["actual_native_current_donor_radius_m"]+.0005 and abs(contact["actual_native_current_wood_extent_m"]-actual_stock_contact["actual_native_current_wood_length_m"])<3e-6 and abs(contact["actual_native_axial_gap_beyond_true_wood_tip_m"]-actual_stock_contact["actual_native_axial_gap_beyond_true_donor_tip_m"])<3e-6 and abs(contact["actual_native_radial_position_m"]-actual_stock_contact["actual_native_bud_radial_position_m"])<3e-6 and abs(contact["actual_visible_bud_scale"]-actual_stock_contact["actual_native_bud_scale"])<3e-6,"actual independent stock real selected source attachment must match current optics")
 e=fo.evaluated_get(dg);b=bu.evaluated_get(dg);c=fl.evaluated_get(dg);vpoints=bbox(e)+([q for q in real_points(bu,dg)]if not b.hide_render else[])+([q for q in real_points(fl,dg)]if not c.hide_render else[])
 bpy.context.view_layer.update();projection=record_projection(scene,cam,vpoints)
 need(scene.frame_current==f and all(scene.objects[n].hide_render==v for n,v in vis.items())and not any(im.source=='FILE'and not im.packed_file for im in bpy.data.images),'actual scene visibility or source assets changed')
 scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.render.threads_mode='FIXED';scene.render.threads=2
 out.mkdir(mode=0o700);png=out/('frame-%04d.png'%f);scene.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 need(png.is_file()and png.stat().st_size>1000 and sha(src)==a.sha256==NATIVE_SOURCE_SHA and sha(stockp)==a.stock_sha256==STOCK_RECEIPT_SHA,'actual native result/source changed')
 receipt=dict(species=a.species,revision=a.revision,scene_sha256=a.sha256,actual_stock_receipt_sha256=a.stock_sha256,source_frame=f,actual_site_index=i,actual_axis_id=spec['axis'],source_same_age_reference_frame=spec['reference'],same_site_camera_reference_view_index=-best[2],same_site_reference_ray_hits=best[5],camera_signature=camera_signature(cam),actual_current_source_contact=contact,independent_stock_same_native_source_contact_witness=actual_stock_contact,projection=projection,actual_source_fold_fraction=float(c.modifiers['Botanical petal unfold'][fl['corolla_open_socket']]),original_visibility_unchanged=True,no_scene_save=True,samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=f,file=png.name,size_bytes=png.stat().st_size,sha256=sha(png))],scope='Actual local one-frame same individual true source visual. V245 diagnostic, not certified seated. V246 corrected claim requires actual native source/stock and physical contact. No remote asset verification or app-final claim.')
 (out/'complete.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
