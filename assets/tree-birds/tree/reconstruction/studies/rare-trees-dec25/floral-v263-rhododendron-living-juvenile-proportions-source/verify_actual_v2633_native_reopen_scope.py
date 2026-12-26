"""Future root-only independent stock reopen recipe; two mutually
exclusive bounded scopes because original actual Rhodo complete verifier
hit existing time cap. Exact original accepted V24731 physical source
proof retained, all native action values/unchanged raw body arrays and
actual young/adult states checked in identity scope; actual current
319 true physical whole-leaf handoffs, mapped native support positions
and ground geometry checked in organs scope. Native author and clean
actual SHA pins MUST be supplied by root after success; no predictions,
no claim the derivative has reopened. No own native launch.
"""
import argparse,json,sys,hashlib,math,ast,collections
from pathlib import Path
from array import array
D=Path(__file__).resolve().parent;ROOT=D.parent;ENGINE=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V241=ROOT/'floral-v241-juvenile-surface-seats';V242=ROOT/'floral-v2421-apical-runtime-source';V243=ROOT/'floral-v243-branch-flush-bark-source';V244=ROOT/'floral-v244-integrated-physical-candidate';LIM=ROOT/'floral-v244-apical-evaluated-skin-source';V245=ROOT/'floral-v245-young-branch-anatomy-source';V246=ROOT/'floral-v246-mature-cambial-union-source';V24731=ROOT/'floral-v24731-coupled-collar-age-source';PRIOR=ROOT/'floral-v248-rhodo-composed-additive-native-prep'
for x in (ENGINE,JUV,V241,V242,V243,LIM,V244,V245,V246,V24731,PRIOR,D):sys.path.insert(0,str(x))
from v248_prior_exact_binding import actual_prior,need,sha,SPEC,PH,RH,GH
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from body_native_contract_v24731 import verify_all_native_body_keys
from native_same_age_curve_adapter import key_data,digest,ensure_action_only_time
from juvenile_establishment_clock import CLOCK,new_frame,old_age
from apical_native_organs_v244 import make_leaf_donor
from juvenile_living_organs_v241 import root_rotation,root_position
from mathutils import Vector,Quaternion
import bpy
NAME='Rhododendron-Arboreum-Crimson-Corymb-v2.6.3.3-Living-Juvenile-Whole-Leaf-Handoff.blend';DOC=D/'v2631-actual-rhodo-lower-true-juvenile-native-body-source-proof.json';DOCPIN='05978a5ae779d8a39d275df4cdb08a40209065450ab1a3ac1f0f7773b469a461'

def curve(o,n,i):return next(f for f in o.animation_data.action.fcurves if f.data_path==n and f.array_index==i)
def evaluate(o,n,f,k):return tuple(curve(o,n,i).evaluate(f)for i in range(k))
def at(s,f):
 i=math.floor(f);s.frame_set(i,subframe=f-i);bpy.context.view_layer.update()
def actual_display_detach(o,p,oldframe):
 a=curve(o,'hide_render',0);b=curve(p,'hide_render',0);expected=new_frame(oldframe);cand=[k.co[0]for k in a.keyframe_points if abs(k.co[0]-expected)<.0001 and k.co[1]>.5];same=[k.co[0]for k in b.keyframe_points if abs(k.co[0]-expected)<.0001 and k.co[1]<.5];need(len(cand)==len(same)==1 and cand[0]==same[0],'actual independent true same stored visibility event time differs');event=cand[0];check=[]
 for e in(-.25,-.05,-.005,.005,.05,.25):
  f=event+e;pre=e<0;av=evaluate(o,'scale',f,3);bv=evaluate(p,'scale',f,3);need(max(abs(x-(1. if pre else .00001))for x in av)<2e-6 and max(abs(x-(.00001 if pre else 1.))for x in bv)<2e-6 and a.evaluate(f)==(0. if pre else 1.)and b.evaluate(f)==(1. if pre else 0.),'actual native stored whole metric leaf handoff size/visibility differs');check.append([f,av,bv])
 return event,check

def identity(s,core,ar,rr):
 oldkeys=verify_all_native_body_keys(core,SPEC);need(oldkeys==ar['actual_full_original_body_key_contract'],'actual reread exact original all body shapes differ');meta=ensure_action_only_time(bpy);h=hashlib.sha256();curves=0;keys=0
 for action in sorted(bpy.data.actions,key=lambda x:x.name):
  need(hasattr(action,'fcurves')and len(action.fcurves)>0 and (not hasattr(action,'slots')or len(action.slots)<=1),'saved native action inaccessible');
  for fc in sorted(action.fcurves,key=lambda f:(f.data_path,f.array_index)):
   z=key_data(fc);h.update(digest([action.name,fc.data_path,fc.array_index,z]).encode());curves+=1;keys+=len(z)
 c=ar['actual_same_age_action_reparameterization'];need(h.hexdigest()==c['actual_new_source_all_native_key_geometry_sha256']and curves==c['actual_source_all_action_counts']['curves']and keys==c['actual_source_all_action_counts']['new_keys'],'actual new independent native action coordinate/handle source hash changed after save')
 need(len(s.objects)==ar['actual_old_native_source_actor_count']+60,'actual derivative native object roster count differs');at(s,180.);e=core.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:height=max(p.co.z for p in m.vertices);need(abs(height-ar['actual_native_young_f180']['actual_new_native_young_evaluated_body_height_m'])<3e-5 and 2.<height<3,'actual independent native young height differs')
 finally:e.to_mesh_clear()
 low=[o for o in s.objects if o.name.startswith('V24 attached juvenile leaf ')and not o.hide_render and max(o.scale)>.05];new=[o for o in s.objects if o.name.startswith('V242 attached actual leader leaf ')and int(o.name.split()[-1])>=26000 and not o.hide_render and max(o.scale)>.05];need(len(low)==ar['actual_native_young_f180']['actual_new_existing_low_leaf_visible_count']and len(new)==ar['actual_native_young_f180']['actual_new_true_fixed_lower_leaf_visible_count'],'actual independently reopened native true young lower leaf census differs')
 fol=[o for o in s.objects if o.name.startswith('Evergreen leaf cohort')];pi=[o for o in s.objects if o.name.startswith('Juvenile pioneer foliage')];bl=[o for o in s.objects if o.name.startswith('Open flower')];bd=[o for o in s.objects if o.name.startswith('Resting bud')];fr=[o for o in s.objects if o.name.startswith('Fruit capsule')];wo=[o for o in s.objects if 'axis_id'in o];states={}
 for f in(365,407,533,648,710,720):
  at(s,f);z=dict(evergreen_cohorts=sum(o.scale.x>.85 for o in fol),pioneer_leaves=sum(o.scale.x>.45 for o in pi),open_corolla_instances=sum(o.scale.x>.60 for o in bl),resting_buds=sum(o.scale.x>.4 for o in bd),fruit=sum(o.scale.x>.3 for o in fr),visible_minor_axes=sum(o.data.bevel_factor_end>.999 for o in wo if not o.hide_render));need(all(rr['states'][str(f)][k]==v for k,v in z.items()),'actual adult old flower/fruit/evergreen native census changed on previously exact adult date');states[str(f)]=z
 mat=bpy.data.materials['rho_bark'];need(mat.get('v263_actual_young_rho_local_age_source')and mat.get('v263_species_primary_botanical_ref'),'actual new source local bark age/texture native nodes missing');return dict(actual_original_full_56_native_shape_key_contract=oldkeys,actual_independently_reopened_all_native_action_coordinate_hash=h.hexdigest(),actual_native_action_curve_count=curves,actual_native_action_key_count=keys,actual_new_native_true_young_height_m=height,actual_new_native_true_low_green_leaf_count=len(low),actual_new_native_true_new_fixed_leaf_visible_count=len(new),actual_same_original_adult_native_phenology_censuses=states,actual_native_body_action_and_young_material_scope=meta)

def organs(s,core,ar):
 cfg,axes,sites=graph(SPEC);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);need(sha(DOC)==DOCPIN,'exact previous native body new source proof changed');doc=json.loads(DOC.read_text());rows={x['source_true_fixed_new_node']['id']:x for x in doc['source_new_true_candidate_physical_native_body_witnesses']};authlow={(x['site'],x['leaf']):x for x in ar['actual_existing_true_lower_leaf_retention']['actual_new_source_low_handoff_and_ground_rows']};authnew={x['node']:x for x in ar['actual_new_20_true_native_lower_support_actor_rows']};source_mats=[]
 for x in ast.parse((V24731/'author_v24731_candidate.py').read_text()).body:
  if isinstance(x,(ast.Expr,ast.Assign))and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Name)and x.value.func.id=='material':source_mats.append(ast.literal_eval(x.value.args[0]))
 M={n:i for i,n in enumerate(source_mats)};support_error=0.;checks=0;newproof=[]
 for i,x in rows.items():
  a=s.objects['V242 attached actual leader leaf %03d'%i];sup=s.objects['V242 apical real node %03d'%i];p=s.objects['V242 fallen actual leader leaf %03d'%i];need(a.parent==sup and a.data==p.data,'actual reread new fixed lower leaf support ownership changed');n=x['source_true_fixed_new_node'];g=make_leaf_donor(cfg,True,n,M);need(digest([g.v,g.f,g.mi])==x['actual_new_finite_true_leaf_donor_sha256']and len(a.data.vertices)==len(g.v)and len(a.data.polygons)==len(g.f)and max(math.dist(tuple(v.co),q)for v,q in zip(a.data.vertices,g.v))<3e-7 and all(tuple(p.vertices)==f for p,f in zip(a.data.polygons,g.f)),'actual reread new genuine lower donor mesh/face source changed')
  for old,pos in x['actual_previous_native_body_support_tracks']:
   q=evaluate(sup,'location',new_frame(old),3);e=math.dist(q,pos);support_error=max(support_error,e);checks+=1;need(e<3e-6,'actual independently reopened same-age new lower support track body contact changed')
  newproof.append(dict(node=i,actual_native_same_body_source_rows=len(x['actual_previous_native_body_support_tracks'])))
 roles=(('V24 attached juvenile leaf ','V24 fallen juvenile leaf ','abscission_frame','ground_contact_frame',135),('V242 attached actual leader leaf ','V242 fallen actual leader leaf ','v242_abscission_frame','v242_landing_frame',120),('V245 attached true branch flush leaf ','V245 fallen true branch flush leaf ','v245_abscission_frame','v245_landing_frame',64));pair=0;handoff_err=0.;maxangle=0.;max_ground_lower=-1.;min_ground_upper=1.;evidence=[]
 for kind,fallkind,dropkey,landkey,cnt in roles:
  olist=sorted((o for o in s.objects if o.name.startswith(kind)),key=lambda x:x.name);need(len(olist)==cnt,'actual independent leaf handoff source roster mismatch');
  for o in olist:
   p=s.objects[fallkind+o.name[len(kind):]];need(o.data==p.data and o.parent is not None and p.parent is None and o[dropkey]==p[dropkey],'actual old/new real pair geometry or drop source event changed');old=int(o[dropkey]);event,hold=actual_display_detach(o,p,old);land=new_frame(int(p[landkey]));support=o.parent
   if kind.startswith('V24 attached'):
    q=root_rotation(support,event,Quaternion);base=root_position(support,event,Vector)+q@Vector(o['v24_pivot_m']);r=authlow[(int(o['juvenile_site']),int(o['juvenile_leaf']))];need(math.dist(tuple(base),r['actual_source_new_world_start_m'])<3e-6,'actual original retained same lower leaf exact new world start differs')
   else:q=support.rotation_quaternion.normalized();base=Vector(evaluate(support,'location',event,3))
   pstart=Vector(evaluate(p,'location',event,3));pq=Quaternion(evaluate(p,'rotation_quaternion',event,4)).normalized();err=(pstart-base).length;ang=pq.rotation_difference(q).angle;handoff_err=max(handoff_err,err);maxangle=max(maxangle,ang);need(err<3e-6 and ang<.008,'actual same old/new native full real leaf pair world pose handoff differs');end=Vector(evaluate(p,'location',land,3));eq=Quaternion(evaluate(p,'rotation_quaternion',land,4)).normalized();pts=[end+eq@v.co for v in p.data.vertices];lo=min(x.z-grade.pair(x.x,x.y)[0]for x in pts);hi=min(x.z-grade.pair(x.x,x.y)[1]for x in pts);need(hi>=-.003 and lo<=.0009,'actual independently reopened native true leaf final root-aware soil contact differs');max_ground_lower=max(max_ground_lower,lo);min_ground_upper=min(min_ground_upper,hi);pair+=1;evidence.append(dict(attached=o.name,fallen=p.name,actual_true_display_handoff_time=event,actual_true_display_landing_time=land,actual_exact_true_native_leaf_handoff_world_error_m=err,actual_exact_true_native_leaf_handoff_world_angle_rad=ang,actual_true_native_landing_min_lower_m=lo,actual_true_native_landing_min_upper_m=hi,actual_whole_same_metric_size_noninteger_witnesses=hold))
 need(pair==319,'actual all old+new true pair native independent handoff count differs');return dict(actual_independent_new_true_lower_native_body_support_rows=checks,actual_independent_max_real_new_source_track_error_m=support_error,actual_independent_new_fixed_leaf_actors=newproof,actual_independent_old_and_new_whole_metric_physical_handoff_pairs=pair,actual_max_same_leaf_world_pose_error_m=handoff_err,actual_max_same_leaf_pose_rotation_error_rad=maxangle,actual_max_ground_min_lower_m=max_ground_lower,actual_min_ground_min_upper_m=min_ground_upper,actual_all_real_pair_handoff_evidence=evidence)

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);p.add_argument('--author',required=True);p.add_argument('--author-sha256',required=True);p.add_argument('--scope',choices=('identity','organs'),required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(a.input);ar=Path(a.author);out=Path(a.output);need(src.is_file()and not src.is_symlink()and sha(src)==a.sha256 and ar.is_file()and not ar.is_symlink()and sha(ar)==a.author_sha256 and not out.exists(),'actual observed source/author receipt and fresh scoped output required');orig,rp,gp,rr,gg=actual_prior(SPEC,PH,RH,GH);doc=json.loads(ar.read_text());need(doc['actual_source_original_master_sha256']==PH and doc['actual_source_original_stock_sha256']==RH and doc['actual_source_original_stock_guard_sha256']==GH,'actual exact earlier author proof mismatch');need(doc['actual_true_metric_leaf_handoff']['actual_true_paired_leaf_no_contraction_count']==319 and doc['local_only']is True and doc['remote_readback_verified']is False,'actual native owner author proof not exact');bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);s=bpy.context.scene;core=s.objects['Connected cambial wood | roots and scaffold'];need(json.loads(s['v263_actual_same_physical_developmental_clock'])==[list(x)for x in CLOCK]and s['v263_actual_old_source_native_master_sha256']==PH and s['v263_actual_juvenile_real_retained_lower_leaf_count']==135 and s['v263_actual_new_fixed_native_lower_node_count']==20 and s['v263_actual_f365_plus_old_source_clock_unchanged'],'actual independent native source scene metadata/different age geometry mismatch');result=identity(s,core,doc,rr)if a.scope=='identity'else organs(s,core,doc);need(sha(src)==a.sha256 and sha(ar)==a.author_sha256,'actual immutable input changed during independent stock');q=dict(species=SPEC,scope=a.scope,actual_new_clean_master_sha256=a.sha256,actual_new_author_receipt_sha256=a.author_sha256,actual_old_complete_composed_stock_sha256=RH,actual_independent_scope_source_result=result,local_only=True,remote_readback_verified=False,actual_scope_only_not_full_one_process=True);out.mkdir(mode=0o700);(out/'native-reopen-scope.json').write_text(json.dumps(q,indent=2)+'\n');print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species=SPEC,scope=a.scope,actual_new_clean_master_sha256=a.sha256,actual_new_author_receipt_sha256=a.author_sha256,actual_scope_receipt_sha256=sha(out/'native-reopen-scope.json')),separators=(',',':')),flush=True)
if __name__=='__main__':main()
