"""Future root-only actual local editable Rhodo young-phase derivative.
Exact accepted local V24731 composed source, preserve all previous native
body shape coordinates/root/branch resources. Apply verified-source real
lower leaf retention, add twenty actual native-source fixed juvenile leaf
supports from actual raw native body proof, genuine old native world fall
solver, slow natural establishment using common physical age clock, and
real locally aged bark. Author only, native/stock/optical pending until
root grant; no original file edit or remote transfer.
"""
import argparse,ast,sys,json,hashlib,math,time
from array import array
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;ENGINE=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V241=ROOT/'floral-v241-juvenile-surface-seats';V242=ROOT/'floral-v2421-apical-runtime-source';V243=ROOT/'floral-v243-branch-flush-bark-source';V244=ROOT/'floral-v244-integrated-physical-candidate';LIM=ROOT/'floral-v244-apical-evaluated-skin-source';V245=ROOT/'floral-v245-young-branch-anatomy-source';V246=ROOT/'floral-v246-mature-cambial-union-source';V24731=ROOT/'floral-v24731-coupled-collar-age-source';PRIOR=ROOT/'floral-v248-rhodo-composed-additive-native-prep'
for x in (ENGINE,JUV,V241,V242,V243,LIM,V244,V245,V246,V24731,PRIOR,D):sys.path.insert(0,str(x))
from v248_prior_exact_binding import actual_prior,need,sha
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from native_anatomy import shape_frames
from body_native_contract_v24731 import verify_all_native_body_keys
from sealed_cambial_skin_v246 import SealedSkinV246
from animation_plan import scale_rows,visibility_rows
from apical_native_organs_v244 import native_apical_nodes,make_leaf_donor
from native_real_low_leaf_retention import apply_actual_low_retention
from native_same_age_curve_adapter import apply_same_age_action_clock
from native_true_rhododendron_young_bark import add_native_age_local_rho_juvenile_bark
from true_metric_abscission_hold_v2633 import hold_metric_leaf_handoff
from juvenile_establishment_clock import old_age,new_frame,CLOCK
from mathutils import Matrix,Vector,Quaternion
import bpy
SPEC='rhododendron-arboreum';NAME='Rhododendron-Arboreum-Crimson-Corymb-v2.6.3.3-Living-Juvenile-Whole-Leaf-Handoff.blend';STEM='native-v2633-living-juvenile-whole-leaf-handoff';DOC=D/'v2631-actual-rhodo-lower-true-juvenile-native-body-source-proof.json';DOCPIN='05978a5ae779d8a39d275df4cdb08a40209065450ab1a3ac1f0f7773b469a461'

def dg():return bpy.context.evaluated_depsgraph_get()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def static(s):
 # Every untouched old source object still uses exact old geometry ID,
 # material slots, parent and action. New legitimate leaf actors allowed
 # only at separately pinned original empty source names.
 return {o.name:(o.type,o.data.name if o.data else None,o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),tuple(x.name for x in o.data.materials)if o.type=='MESH'else (),len(o.data.vertices)if o.type=='MESH'else None,len(o.data.polygons)if o.type=='MESH'else None,o.animation_data.action.name if o.animation_data and o.animation_data.action else None)for o in s.objects}
def pose(s,names):
 return {n:(tuple(v for row in s.objects[n].matrix_world for v in row),bool(s.objects[n].hide_render),bool(s.objects[n].hide_viewport))for n in names}
def body_pose(core):
 e=core.evaluated_get(dg());m=e.to_mesh()
 try:
  a=array('f',[0.])*(len(m.vertices)*3);m.vertices.foreach_get('co',a);return a,len(m.vertices)
 finally:e.to_mesh_clear()
def at(s,f):
 i=math.floor(f);s.frame_set(i,subframe=f-i);bpy.context.view_layer.update()
def bulk_rows(owner,prop,rows,components=1,interp='LINEAR'):
 dedup={max(1,int(f)):v for f,v in rows};rows=sorted(dedup.items());f,v=rows[0];setattr(owner,prop,v);need(owner.keyframe_insert(data_path=prop,frame=f),'new true lower native source channel establish');a=owner.animation_data.action
 for i in range(components):
  fc=[q for q in a.fcurves if q.data_path==prop and q.array_index==i];need(len(fc)==1,'exact new native lower source channel missing');fc=fc[0];kp=fc.keyframe_points;need(len(kp)==1,'unexpected new source curve other keys');kp.remove(kp[0],fast=True);kp.add(len(rows));kp.foreach_set('co',array('f',(float(x)for f,v in rows for x in(f,v[i]if components>1 else v))))
  for k in kp:k.interpolation=interp
  fc.update();fc.update_autoflags(owner)
def scale_keys(o,rows,share=False):
 r=scale_rows(rows);bulk_rows(o,'scale',[(f,(s,s,s))for f,s in r],3);bulk_rows(o,'hide_render',[(f,bool(v))for f,v in visibility_rows(r)],1,'CONSTANT')
def obj(name,data,coll):
 need(bpy.data.objects.get(name) is None,'new distinct source actor name collision');o=bpy.data.objects.new(name,data);coll.objects.link(o);return o

def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=[SPEC],required=True);p.add_argument('--prior-master-sha256',required=True);p.add_argument('--prior-stock-sha256',required=True);p.add_argument('--prior-guard-sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output).absolute();need(out==ROOT/SPEC/(STEM+'-author')and not out.exists()and out.parent.is_dir()and not out.is_symlink(),'exact fresh separate output only');prior,rp,gp,rr,gg=actual_prior(SPEC,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256);t0=time.monotonic()
 def stage(name,**kw):print('AUTHOR_STAGE '+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-t0,3),**kw)),flush=True)
 bpy.ops.wm.open_mainfile(filepath=str(prior),load_ui=False,use_scripts=False);s=bpy.context.scene;cfg,axes,sites=graph(SPEC);need(s['taxon']==cfg['taxon'] and s['v24731_actual_native_body_all_shape_keys_exact_source'] and s.frame_start==1 and s.frame_end==720,'actual previous native scene and source body mismatch');core=s.objects['Connected cambial wood | roots and scaffold'];oldkeys=verify_all_native_body_keys(core,SPEC);before=static(s);old_pose_frame=s.frame_current+s.frame_subframe;need(old_pose_frame>=365,'actual prior saved mature snapshot expected');at(s,old_pose_frame);old_pose=pose(s,before);age=old_age(180.);at(s,age);original_young=pose(s,before);orig_body,ct=body_pose(core);old_h=max(orig_body[2::3]);need(2.<old_h<3,'actual same-age old root existing young native height insight differs');stage('actual_old_same_age_native_snapshot_and_exact_geometry',old_age=age,actual_old_body_height=old_h,original_objects=len(before))
 # Original old native material roster from exact source-author names;
 # no material index guesses or generic donor.
 src=V24731/'author_v24731_candidate.py';names=[]
 for x in ast.parse(src.read_text()).body:
  if isinstance(x,(ast.Expr,ast.Assign))and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Name)and x.value.func.id=='material':names.append(ast.literal_eval(x.value.args[0]))
 need(len(names)==len(set(names))and all(bpy.data.materials.get(n) for n in names),'actual original native source material roster differs');M={n:i for i,n in enumerate(names)};materials=[bpy.data.materials[n]for n in names]
 retained=apply_actual_low_retention(bpy,s,cfg,axes,sites,M,stage);need(retained['actual_original_low_leaf_pair_count']==135,'actual original retained exact true lower leaf actor count differs');stage('actual_original_135_low_leaf_pair_retention_and_new_world_paths')
 # Real twenty new fixed juvenile anatomical leaves are bound to source
 # witness from actual *native raw* current body, not a speculative scaffold.
 need(sha(DOC)==DOCPIN,'exact actual new native-body physical source proof changed');doc=json.loads(DOC.read_text());need(doc['source_exact_actual_prior_native_body_sha256']==a.prior_master_sha256 and doc['source_true_real_new_fixed_juvenile_node_count']==20,'actual prior new juvenile source proof mismatch');rows=doc['source_new_true_candidate_physical_native_body_witnesses'];nodes=[x['source_true_fixed_new_node']for x in rows];skin=SealedSkinV246(cfg,axes,SPEC);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);leafc=s.collection.children['02 • evergreen distal organs'];environment=s.collection.children['04 • rooted garden floor'];native=native_apical_nodes(bpy,s,core,cfg,axes,SPEC,nodes,leafc,environment,obj,bulk_rows,scale_keys,M,materials,grade,terrain,Matrix,Vector,Quaternion,skin);need(len(native['attached'])==len(native['supports'])==len(native['fallen'])==20,'actual original true new lower actor counts differ');expected_new=set();newrows=[]
 for n,x,support,att,fall in zip(nodes,rows,native['supports'],native['attached'],native['fallen']):
  i=n['id'];expected_new.update((support.name,att.name,fall.name));need(att.parent==support and fall.data==att.data and fall.parent is None and n['source_axis']==0,'actual new real lower leaf actor or source support identity mismatch');g=make_leaf_donor(cfg,True,n,M);need(digest([g.v,g.f,g.mi])==x['actual_new_finite_true_leaf_donor_sha256'] and len(att.data.vertices)==len(g.v) and len(att.data.polygons)==len(g.f)and max(math.dist(tuple(a.co),v)for a,v in zip(att.data.vertices,g.v))<3e-7 and all(tuple(a.vertices)==f for a,f in zip(att.data.polygons,g.f)),'actual true new lower native donor finite geometry differs');fs=[next(q for q in support.animation_data.action.fcurves if q.data_path=='location' and q.array_index==k)for k in range(3)];err=max(math.dist(tuple(q.evaluate(f)for q in fs),p)for f,p in x['actual_previous_native_body_support_tracks']);need(err<3e-7,'actual new native support differs from exact actual raw local body seat track');need(native['physical_limit_surface_track_proof'][i]['source_support_samples']==x['actual_previous_native_body_true_limit_support_proof']['source_support_samples'],'actual new complete native physical support track count differs');start=n['abscission_frame'];land=int(fall['v242_landing_frame']);startpose=tuple(fall['v242_actual_start_world_m']);endpose=Vector(fall['v242_actual_landing_world_m']);frot=[next(q for q in fall.animation_data.action.fcurves if q.data_path=='rotation_quaternion' and q.array_index==k)for k in range(4)];q=Quaternion(tuple(fc.evaluate(land)for fc in frot)).normalized();endpoints=[endpose+q@z.co for z in fall.data.vertices];lo=min(z.z-grade.pair(z.x,z.y)[0]for z in endpoints);hi=min(z.z-grade.pair(z.x,z.y)[1]for z in endpoints);need(math.dist(startpose,tuple(fc.evaluate(start)for fc in fs))<3e-7 and hi>=-.003 and lo<=.0009,'actual new true source leaf physical world handoff/landing gate differs');newrows.append(dict(node=i,actual_leaf_actor=att.name,actual_native_support= support.name,actual_fall_actor=fall.name,actual_old_source_drop_frame=start,actual_source_land_frame=land,actual_new_source_support_rows=len(x['actual_previous_native_body_support_tracks']),actual_raw_source_support_error_m=err,actual_new_source_ground_lower_m=lo,actual_new_source_ground_upper_m=hi))
 need(len(expected_new)==60,'new actual original 20 individual plant tissues distinct actor roster');stage('actual_new_20_fixed_natively_anchored_juvenile_leaf_actors_and_falls',new_objects=len(expected_new))
 # All actual source physical scene actions, angular/position/scale and
 # material age share one exact native biological clock. Native action
 # adapter holds on unsupported actual input rather than guessing.
 hold=hold_metric_leaf_handoff(s,stage);stage('actual_all_319_true_leaf_pairs_hold_metric_size_until_exact_world_handoff');clock=apply_same_age_action_clock(bpy,stage);material=add_native_age_local_rho_juvenile_bark(bpy);after=verify_all_native_body_keys(core,SPEC);need(after==oldkeys,'actual previous exact 56 raw body key coordinates changed')
 unchanged=static(s);need(set(unchanged)==set(before)|expected_new and all(unchanged[k]==v for k,v in before.items()),'actual original static native object/mesh/parent/action source roster changed');old_falls={f'V24 fallen juvenile leaf {r["site"]:04d}-{r["leaf"]:02d}'for r in retained['actual_new_source_low_handoff_and_ground_rows']};compare=sorted(set(before)-old_falls)
 at(s,180.);new_young=pose(s,compare);qb,nct=body_pose(core);need(nct==ct and len(qb)==len(orig_body),'actual original same age evaluated body vertex count differs');body_err=max(abs(a-b)for a,b in zip(qb,orig_body));pose_err=max(max(abs(a-b)for a,b in zip(new_young[n][0],original_young[n][0]))for n in compare);need(body_err<.0001 and pose_err<.0003 and all(new_young[n][1:]==original_young[n][1:]for n in compare),'actual same physical old native scene pose/visibility did not survive exact age retiming');h=max(qb[2::3]);need(2.<h<3,'actual retimed genuinely compact young body height mismatch');actual_att=[k for k in before if k.startswith('V24 attached juvenile leaf ')and not s.objects[k].hide_render and max(s.objects[k].scale)>.05];actual_added=[k for k in expected_new if k.startswith('V242 attached actual leader leaf ')and not s.objects[k].hide_render and max(s.objects[k].scale)>.05];stage('actual_same_age_native_body_and_original_owners',current_young_height_m=h,old_source_age=age,actual_new_lower_green_leaves=len(actual_att),actual_new_fixed_lower_leaves=len(actual_added));need(len(actual_att)>90 and len(actual_added)>=16,'actual previous low living leaves and new fixed lower source not visibly present at intended display age')
 at(s,old_pose_frame);adult=pose(s,compare);need(all(adult[n][1:]==old_pose[n][1:]for n in compare)and max(max(abs(a-b)for a,b in zip(adult[n][0],old_pose[n][0]))for n in compare)<.0003,'actual original mature pose/visibility changed beyond planned local fallen leaf histories');stage('actual_unchanged_adult_native_geometry_and_original_scene_actor_pose')
 s['v263_actual_same_physical_developmental_clock']=json.dumps(CLOCK,separators=(',',':'));s['v263_actual_old_source_native_master_sha256']=a.prior_master_sha256;s['v263_actual_juvenile_real_retained_lower_leaf_count']=135;s['v263_actual_new_fixed_native_lower_node_count']=20;s['v263_actual_f365_plus_old_source_clock_unchanged']=True;s['v263_native_candidate_scope']='Actual editable new local juvenile clock, physically fixed genuine existing lower leaf retention/new leaves and older bark local-age correction; native independent stock/optics still pending.'
 need(sha(prior)==a.prior_master_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_guard_sha256,'immutable old actual source custody differs before new save');out.mkdir(mode=0o700);target=out/NAME;need(not target.exists(),'fresh native derivative only');bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True);need(target.is_file()and sha(prior)==a.prior_master_sha256,'new actual native editable source or previous source custody invalid')
 receipt=dict(species=SPEC,taxon=cfg['taxon'],scope='Actual source author only, no independent stock/pixel/remote completion claim.',file=target.name,size_bytes=target.stat().st_size,sha256=sha(target),actual_source_original_master_sha256=a.prior_master_sha256,actual_source_original_stock_sha256=a.prior_stock_sha256,actual_source_original_stock_guard_sha256=a.prior_guard_sha256,actual_full_original_body_key_contract=after,actual_old_native_source_static_roster_unchanged=True,actual_old_native_source_actor_count=len(before),actual_new_fixed_native_source_actor_count=60,actual_existing_true_lower_leaf_retention=retained,actual_new_20_true_native_lower_support_actor_rows=newrows,actual_same_age_action_reparameterization=clock,actual_true_metric_leaf_handoff=hold,actual_native_source_local_bark_revision=material,actual_native_young_f180=dict(actual_old_physical_source_age=age,actual_old_same_age_evaluated_body_height_m=old_h,actual_new_native_young_evaluated_body_height_m=h,actual_same_age_body_evaluated_coords_max_error_m=body_err,actual_same_age_original_owner_world_matrix_max_error=pose_err,actual_new_existing_low_leaf_visible_count=len(actual_att),actual_new_true_fixed_lower_leaf_visible_count=len(actual_added)),actual_adult_original_other_actor_pose_unchanged=True,local_only=True,remote_readback_verified=False)
 (out/'native-source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SEALED_EDITABLE_NATIVE_SOURCE '+json.dumps(receipt,separators=(',',':')),flush=True)
if __name__=='__main__':main()
