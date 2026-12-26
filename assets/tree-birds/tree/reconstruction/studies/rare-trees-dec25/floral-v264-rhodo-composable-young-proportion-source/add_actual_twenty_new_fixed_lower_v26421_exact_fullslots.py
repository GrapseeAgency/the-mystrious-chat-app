"""Future distinct V2642 root-only author component. After actual V2641
lower retention saved and independently checked, add only twenty real
fixed juvenile leaf nodes whose physical support was computed from
exact actual V24731 raw body keys. Old 56 body shapes, other source
geometry/actions and old biological clock remain. Same donor and exact
finite support/ground proof retained from V2633. No bpy/native execution
by worker; never edits existing file on disk."""
import json,hashlib,math
from array import array
from pathlib import Path
from native_anatomy import shape_frames
from sealed_cambial_skin_v246 import SealedSkinV246
from animation_plan import scale_rows,visibility_rows
from apical_native_organs_v244 import native_apical_nodes,make_leaf_donor
from exact_metric_handoff_by_scope import apply_metric_hold,curve,need,digest
from native_new20_donor_exact_fp32_fullslots import ledger as donor_ledger,actual_new_native_donor,PIN as NEWPURE
from root_refinement import RootTerrain
from surface_floor import MeshGrade
D=Path(__file__).resolve().parent;DOC=D.parent/'floral-v263-rhododendron-living-juvenile-proportions-source/v2631-actual-rhodo-lower-true-juvenile-native-body-source-proof.json';DOCPIN='05978a5ae779d8a39d275df4cdb08a40209065450ab1a3ac1f0f7773b469a461';SPEC='rhododendron-arboreum';PH='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d'
def bulk_rows(owner,prop,rows,components=1,interp='LINEAR'):
 dedup={max(1,int(f)):v for f,v in rows};rows=sorted(dedup.items());f,v=rows[0];setattr(owner,prop,v);need(owner.keyframe_insert(data_path=prop,frame=f),'new genuine fixed lower native source channel failed');a=owner.animation_data.action
 for i in range(components):
  fc=[q for q in a.fcurves if q.data_path==prop and q.array_index==i];need(len(fc)==1,'exact new native lower source channel missing');fc=fc[0];kp=fc.keyframe_points;need(len(kp)==1,'unexpected new actual native source curve keys');kp.remove(kp[0],fast=True);kp.add(len(rows));kp.foreach_set('co',array('f',(float(x)for f,v in rows for x in(f,v[i]if components>1 else v))))
  for k in kp:k.interpolation=interp
  fc.update();fc.update_autoflags(owner)
def scale_keys(o,rows,share=False):
 r=scale_rows(rows);bulk_rows(o,'scale',[(f,(s,s,s))for f,s in r],3);bulk_rows(o,'hide_render',[(f,bool(v))for f,v in visibility_rows(r)],1,'CONSTANT')
def actual_new_twenty(bpy,s,core,cfg,axes,M,materials,Matrix,Vector,Quaternion,stage):
 # Author closure must bind actual independent earlier native stage, all
 # original body key shape bytes before/after, and old clock unchanged.
 def sha(p):
  with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
 need(sha(DOC)==DOCPIN,'exact actual new native-body source proof changed');doc=json.loads(DOC.read_text());need(doc['source_exact_actual_prior_native_body_sha256']==PH and doc['source_true_real_new_fixed_juvenile_node_count']==20,'actual prior new real source body proof mismatch');rows=doc['source_new_true_candidate_physical_native_body_witnesses'];nodes=[x['source_true_fixed_new_node']for x in rows];skin=SealedSkinV246(cfg,axes,SPEC);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);leafc=s.collection.children['02 • evergreen distal organs'];environment=s.collection.children['04 • rooted garden floor']
 def obj(name,data,coll):
  need(bpy.data.objects.get(name) is None,'new exact source actor name collision');o=bpy.data.objects.new(name,data);coll.objects.link(o);return o
 before={o.name:(o.type,o.data.name if o.data else None,o.parent.name if o.parent else None,o.animation_data.action.name if o.animation_data and o.animation_data.action else None)for o in s.objects}
 pure=donor_ledger(M);stage('v26421_exact_prior_raw_native_body_new_twenty_complete_actual_material_slot_source_prepared')
 native=native_apical_nodes(bpy,s,core,cfg,axes,SPEC,nodes,leafc,environment,obj,bulk_rows,scale_keys,M,materials,grade,terrain,Matrix,Vector,Quaternion,skin);need(len(native['attached'])==len(native['supports'])==len(native['fallen'])==20,'actual twenty genuine new source actor counts differ');expected_new=set();newrows=[]
 for n,x,support,att,fall in zip(nodes,rows,native['supports'],native['attached'],native['fallen']):
  i=n['id'];expected_new.update((support.name,att.name,fall.name));need(att.parent==support and fall.data==att.data and fall.parent is None and n['source_axis']==0,'actual real new lower actor or source support identity mismatch');g=make_leaf_donor(cfg,True,n,M);donor=actual_new_native_donor(att.data,g,n,x,M,pure[i]);fs=[curve(support,'location',k)for k in range(3)];err=max(math.dist(tuple(q.evaluate(f)for q in fs),p)for f,p in x['actual_previous_native_body_support_tracks']);need(err<3e-7,'actual new exact native support differs from independently extracted real raw previous body seat track');need(native['physical_limit_surface_track_proof'][i]['source_support_samples']==x['actual_previous_native_body_true_limit_support_proof']['source_support_samples'],'actual new exact complete native physical seat track count differs')
  start=n['abscission_frame'];land=int(fall['v242_landing_frame']);startpose=tuple(fall['v242_actual_start_world_m']);endpose=Vector(fall['v242_actual_landing_world_m']);frot=[curve(fall,'rotation_quaternion',k)for k in range(4)];q=Quaternion(tuple(fc.evaluate(land)for fc in frot)).normalized();endpoints=[endpose+q@z.co for z in fall.data.vertices];lo=min(z.z-grade.pair(z.x,z.y)[0]for z in endpoints);hi=min(z.z-grade.pair(z.x,z.y)[1]for z in endpoints);need(math.dist(startpose,tuple(fc.evaluate(start)for fc in fs))<3e-7 and hi>=-.003 and lo<=.0009,'actual new real native source leaf genuine world handoff and original terrain gate differs');newrows.append(dict(node=i,actual_leaf_actor=att.name,actual_native_support=support.name,actual_fall_actor=fall.name,actual_old_source_drop_frame=start,actual_source_land_frame=land,actual_new_source_support_rows=len(x['actual_previous_native_body_support_tracks']),actual_raw_source_support_error_m=err,actual_new_source_ground_lower_m=lo,actual_new_source_ground_upper_m=hi,actual_exact_new_raw_native_donor=donor))
 need(len(expected_new)==60 and sum(x['actual_new_source_support_rows']for x in newrows)==3991,'actual genuine new 20 tissue support and exact 60 actors roster differs');stage('v2642_actual_new_fixed_lower_juvenile_nodes_and_real_source_fall_count_exact',nodes=20,actual_body_seat_rows=3991)
 hold=apply_metric_hold(s,'20-new-fixed',stage,new_names=[x['actual_leaf_actor']for x in newrows]);need(hold['actual_native_genuine_same_metric_pair_count']==20 and hold['actual_native_same_metric_visible_size_min']>.99999,'actual new20 genuine metric source handoff differs')
 after={o.name:(o.type,o.data.name if o.data else None,o.parent.name if o.parent else None,o.animation_data.action.name if o.animation_data and o.animation_data.action else None)for o in s.objects};need(set(after)==set(before)|expected_new and all(after[n]==o for n,o in before.items()),'actual previous original actor/mesh/parent/action static identities changed unexpectedly');stage('v2642_original_source_actors_exact_new_twenty_pairs_held_metric')
 return dict(actual_partial_scope_only_new_twenty=True,actual_exact_new_fixed_leaf_native_actor_count=60,actual_new_fixed_genuine_pair_count=20,actual_previous_source_original_static_ids_exact=True,actual_native_original_source_static_roster_before_sha256=digest(sorted(before.items())),actual_new_native_fixed_actor_names=sorted(expected_new),actual_new_native_old_clock_source_support_world_rows=newrows,actual_new_native_true_metric_leaf_handoff={k:v for k,v in hold.items()if k!='actual_evidence'},actual_original_body_proof_sha256=DOCPIN,actual_exact_new20_pure_donor_source_contract_sha256=NEWPURE,actual_all_new_donors_same_native_generator_f32_exact=True,actual_prior_original_native_master_sha256=PH)
