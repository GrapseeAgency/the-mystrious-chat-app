"""ROOT-only exact accepted V248 Cam local early seedling anatomy optic.
Actual f17 native original root/body before proposed V25153; not a new
source geometry or rerun of old adult art. Camera fits entire real living
seedling, visible grade and actual physical near-grade connected trunk,
no soil/old grass removal, root tray/excavation, changed lighting or save.
Exact accepted actual source + independent stock, one native frame only.
"""
import bpy,sys,json,math,hashlib,argparse
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent;ROOT=D.parent;P=ROOT/'floral-v241-matched-optical-prep';OLD=ROOT/'floral-v23-anatomy-scout-prep'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(P/'render_v241_matched_scout.py')=='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e' and sha(OLD/'render_v23_anatomy_scout.py')=='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d','exact reviewed native optical geometry helpers changed');sys.path.insert(0,str(P))
from render_v241_matched_scout import evaluated_points,scene_at,camera_signature,record_projection,fit,new_cam,ground_height,bbox,bounds,center,sample,vtuple,ray_visible,read_points
SPECIES='camellia-japonica';TAXON='Camellia japonica L.';MASTER='41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128';STOCK='0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981';N='Camellia-Japonica-Winter-Rose-v2.4.8-Living-Shade-Understory.blend';F=17
PREFIXES=('Initial juvenile true leaves','Juvenile pioneer foliage','Evergreen leaf cohort','Advancing main apical vegetative bud','V24 durable juvenile twig ','V24 attached juvenile leaf ','V242 attached actual leader leaf ','V245 attached true branch flush leaf ','New flush ','Resting bud ','Open flower ','Fruit capsule ')
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('input','sha256','stock-receipt','stock-sha256','output'):p.add_argument('--'+n,required=True)
 p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--frames',type=int,choices=[F],required=True);p.add_argument('--shot',choices=['actual-early-seedling-root-contact'],required=True);p.add_argument('--samples',type=int,choices=[24],required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);q=Path(a.input).absolute();r=Path(a.stock_receipt).absolute();out=Path(a.output).absolute();rt=ROOT/SPECIES;need(q==rt/'native-v248-living-shade-understory-clean'/N and r==rt/'native-v248-living-shade-understory-clean-reopen/native-reopen-receipt.json'and q.is_file()and not q.is_symlink()and sha(q)==a.sha256==MASTER and r.is_file()and not r.is_symlink()and sha(r)==a.stock_sha256==STOCK and out==rt/'native-v253-v248-original-f0017-root-contact'and not out.exists(),'exact local original native source/stock and one fresh early optical path only')
 stock=json.loads(r.read_text());body=stock['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified'];grass=stock['v248_actual_new_native_groundcover_stock_proof'];need(stock['sha256']==MASTER and stock['editor_native']and stock['v248_actual_prior_all_original_full_native_verification_witnesses_match_exactly']and stock['v248_actual_prior_original_native_scene_inventory_match']and body['actual_native_all_shape_coord_bytes_equal_exact_source']and body['actual_native_full_body_shape_frame_count']==56 and str(F) in body['actual_native_full_float32_body_key_hashes'] and grass['actual_native_all_six_shape_coordinate_bytes_match']and grass['actual_native_new_true_blades']==8200,'exact previous accepted actual native body, early true key and rooted ground missing')
 bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False);s=bpy.context.scene;need(s['taxon']==TAXON and s['v248_actual_additive_groundcover_source']and s['v24731_actual_native_body_all_shape_keys_exact_source']and s['v248_actual_new_rooted_grass_blade_count']==8200 and s.render.engine=='CYCLES'and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(360,640,100),'exact old native scene growth/body/ground/portrait model missing')
 core=s.objects['Connected cambial wood | roots and scaffold'];soil=s.objects['Rooted terrain • shade soil'];oldgrass=s.objects['Sedge and grass • real blades'];currentgrass=s.objects['Actual shade-sedge understory | rooted living blades'];need(not any(x.hide_render for x in (core,soil,oldgrass,currentgrass)),'actual original physical scene must remain unchanged and visible')
 stored=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());roots=sorted(x['id']for x in stored['axes']if x['kind']=='root');need(len(stored['axes'])==2608 and len(stored['sites'])==3739 and len(roots)==6 and 1 in roots,'actual original native plant species graph root ID source differs')
 dg=scene_at(s,F);identity=[x.value for x in core.data.attributes['source_axis_id'].data];rootgeo=[];soil=soil.evaluated_get(dg);g=ground_height(soil,0,0)
 # Native exact original source control root positions per each actual root
 # ID and per-point grade ray. No artificial excavation to expose a
 # subterranean young radicle; report if actual root tissue is buried.
 for i in roots:
  points=read_points(core,F,identity,i);need(len(points)>16,'true stored growing root control tissue absent')
  clear=[p.z-ground_height(soil,p.x,p.y)for p in points];rootgeo.append(dict(source_root_id=i,actual_control_root_vertex_count=len(points),actual_control_root_world_bounds=bounds(points),actual_control_vertex_clearance_min_m=min(clear),actual_control_vertex_clearance_max_m=max(clear),actual_above_ground_control_vertex_count=sum(v>0 for v in clear),actual_below_ground_control_vertex_count=sum(v<0 for v in clear)))
 live=evaluated_points(core,dg);wood=[p for p in live if p.z>=g-.002];need(len(wood)>20,'actual living exposed seedling cambium absent')
 # Exact visible new roots or young hypocotyl tissue. At f17 real roots
 # should mostly remain in soil; near-grade mixed collar/trunk are true
 # evaluated visible surface, not requiring adult exposed root ribs.
 nearsample=sample(sorted((p for p in wood if g-.002<=p.z<=g+.045 and math.hypot(p.x,p.y)<.20),key=lambda p:(p.z,p.x,p.y)),180);near=[]
 for p in nearsample:
  cl=p.z-ground_height(soil,p.x,p.y)
  if 0.0002<=cl<=.045:near.append(p)
 need(len(near)>=8,'actual original visible near-grade young cambial tissue absent in intended shot')
 fitpts=list(wood);fitpts.append(V((0.,0.,g)));organ_rows=[];minor=0
 for o in s.objects:
  if o.name.startswith(PREFIXES):
   e=o.evaluated_get(dg)
   if e.hide_render or e.scale.x<=.05:continue
   pts=bbox(e);fitpts+=pts;organ_rows.append(dict(native_actor_name=o.name,actual_native_scale=float(e.scale.x),actual_actor_bounds_m=bounds(pts)))
  elif 'axis_id' in o and o.type=='CURVE'and not o.hide_render:
   e=o.evaluated_get(dg)
   if e.data.bevel_factor_end<=.005:continue
   me=e.to_mesh()
   try:
    if not me or not me.vertices:continue
    pts=[e.matrix_world@v.co for v in me.vertices];fitpts+=sample(sorted(pts,key=lambda p:p.x),8)+sample(sorted(pts,key=lambda p:p.y),8)+sample(sorted(pts,key=lambda p:p.z),8);minor+=1
   finally:e.to_mesh_clear()
 target=center(fitpts);lens=54.;rank=[];vis_before={o.name:bool(o.hide_render)for o in s.objects}
 for k in range(12):
  t=k*math.tau/12.;el=math.radians(18 if k%2==0 else 26);direction=V((math.cos(t)*math.cos(el),math.sin(t)*math.cos(el),math.sin(el)))
  loc,rot,dist=fit(fitpts,target,direction,lens,.14);hits=sum(ray_visible(s,dg,loc,p,core,.0013)for p in near);rank.append((hits,-k,loc,rot))
 hits,ni,loc,rot=max(rank,key=lambda q:q[:2]);need(hits>=3,'actual same original soil/grass and visible seedling near-grade cambial witness absent; no alternate hidden/cropped scene')
 cam=new_cam(s,loc,rot,lens,'V253 original actual f17 rooted seedling full close');projection=record_projection(s,cam,fitpts);need(all(.025<=x<=.975 for k in ('projected_x_range','projected_y_range')for x in projection[k])and s.frame_current==F and all(s.objects[n].hide_render==v for n,v in vis_before.items())and set(s.objects.keys())==set(vis_before)|{cam.name}and not any(i.source=='FILE'and not i.packed_file for i in bpy.data.images),'actual original full seedling not in safe native portrait or previous visibility changed')
 s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.threads_mode='FIXED';s.render.threads=2;out.mkdir(mode=0o700);img=out/'frame-0017.png';s.render.filepath=str(img);bpy.ops.render.render(write_still=True)
 need(img.is_file()and img.stat().st_size>1000 and sha(q)==MASTER and sha(r)==STOCK,'native original source custody or actual image absent')
 proof=dict(method='Genuine current original native f17 tiny living seedling and actual soil-contact lower body; view selected by actual near-grade woody surface visibility, all complete exposed body/visible organ bounds fit, no stage substitution or hiding. Adaptive actual young detail only, not historical f180 scale.',actual_source_root_control_rows=rootgeo,actual_native_full_evaluated_body_vertices=len(live),actual_native_full_above_grade_body_points=len(wood),actual_native_visible_near_grade_cambial_candidates=len(near),actual_native_visible_root_collar_ray_hits=hits,actual_original_near_grade_ground_z_m=g,actual_view_index=-ni,actual_visible_new_young_organ_rows=organ_rows,actual_native_visible_minor_wood_curves=minor,actual_complete_root_and_tiny_seedling_fit_bounds_m=bounds(fitpts),projection=projection,camera_signature=camera_signature(cam),actual_original_soil_and_grass_visibility_unchanged=True)
 complete=dict(scene_sha256=MASTER,original_local_stock_receipt_sha256=STOCK,species=TAXON,source_frame=F,shot=a.shot,camera=cam.name,composition=proof,original_visibility_unchanged=True,no_scene_save=True,samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=F,file=img.name,size_bytes=img.stat().st_size,sha256=sha(img))],scope='Local actual original V248 early root/seedling anatomy diagnostic frame; distinct from unapproved V25153 source candidate; no app/remote/final art claim.')
 (out/'complete.json').write_text(json.dumps(complete,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
