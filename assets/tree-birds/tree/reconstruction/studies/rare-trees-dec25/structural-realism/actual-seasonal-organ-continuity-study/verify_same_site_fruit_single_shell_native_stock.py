"""Future independent actual stock reopen of separate same-site fruit
study; exact prior source actor identities/donors/old actions plus native
new source channels, shader graph endpoints, actual evaluated old peer
matrices and per-frame gate at handoff. No render/source save.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np,bpy
from mathutils import Matrix,Euler,Vector
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==11
slug,author0,plan0,ind0,cens0,stock0,mat0,helper0,MS,AS,out0=args
author,plan,ind,cens,stock,matp,helper,out=map(Path,(author0,plan0,ind0,cens0,stock0,mat0,helper0,out0))
assert sha(author)=='8155db5ab01a0605c11bc116a83698af6a968b4b639258fb77a254ca8d5e6b1f'
N={'__name__':'exact_single_shell_native_source_helpers'};exec(compile(author.read_bytes(),author.name,'exec'),N)
b,q,i,c=N['load_inputs'](slug,plan,ind,cens,stock);H=N['module'](helper,N['HELPER']);M=N['module'](matp,N['MATERIAL'])
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');assert sha(P)==MS and sha(AP)==AS and out.parent.is_dir()and not out.exists()
a=N['read'](AP);r=a['separate_same_site_fruit_single_shell_study'];assert a['sha256']==MS and r['source_master_sha256']==b['M'] and r['source_author_sha256']==b['A']and r['exact_candidate_pure_source_sha256']==b['plan']and r['exact_independent_pure_source_sha256']==b['ind']and r['exact_original_actual_fruit_census_sha256']==b['census']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;assert not D.libraries and len(S.objects)==b['actors']
rows=q['actual_native_candidate_all_exact_pair_rows'];fruit={n for p in rows for n in (p['green_actor'],p['dry_actor'])};assert len(fruit)==2*b['pairs'] and fruit=={w['name']for w in a['fruit_anchor_witnesses']}
orig=N['snapshot_other'](H,S,fruit);assert orig==r['actual_original_all_mesh_data_other_actors_and_camera_proof']
fs={};ww=[];materials=None
for p in rows:
 g=D.objects[p['green_actor']];d=D.objects[p['dry_actor']];ow=D.objects[a['stable_axis_history'][p['axis']]['native_object']];assert g.parent==d.parent==ow and g.parent_type==d.parent_type=='OBJECT'
 gv=N['donor_geometry'](g,c['actual_old_fruit_donor_geometries'][p['exact_original_green_donor']],p['exact_native_shared_face_material_index_sha256']);dv=N['donor_geometry'](d,c['actual_old_fruit_donor_geometries'][p['exact_original_dry_donor']],p['exact_native_shared_face_material_index_sha256'])
 assert np.array_equal(gv,dv)and N['hd'](gv)==p['exact_native_shared_vertex_sha256']
 assert g.material_slots[0].link=='OBJECT'and g.material_slots[0].material!=g.data.materials[0]and d.material_slots[0].link=='DATA'and g.material_slots[1].material==d.material_slots[1].material
 oldg=g.data.materials[0];oldd=d.data.materials[0];seam=d.material_slots[1].material;new=g.material_slots[0].material
 if materials is None:materials=(oldg,oldd,seam,new)
 else:assert materials==(oldg,oldd,seam,new)
 fs[g.name]=N['fruit_static'](H,g,N['GREEN_EXCLUDE']);fs[d.name]=N['fruit_static'](H,d,N['DRY_EXCLUDE'])
 ww.append(N['check_new_rows'](H,p,g,d,gv))
assert N['hs'](fs)==r['actual_original_fruit_unmodified_native_action_and_parent_sha256']and N['hs'](ww)==r['actual_native_new_handoff_curve_rows_sha256']
assert {m.name:H['graph'](m)for m in materials[:3]}==r['actual_original_green_dry_and_seam_material_graphs_sha256']
assert M['verify'](materials[0],materials[1],materials[3])==r['actual_native_new_continuous_material_endpoint_graph_proof']
# Actual independent evaluated render-time visibility and world matrices.
# Native original branch-owner parent identity is retained. Both peers
# must have equal same-body matrix at each exact preexisting handoff.
events=sorted({p['actual_source_original_dry_full_size_handoff_frame']for p in rows}|{p['actual_source_original_dry_full_size_handoff_frame']-1 for p in rows})
actual=[]
for f in events:
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for p in rows:
  g=D.objects[p['green_actor']];d=D.objects[p['dry_actor']];h=p['actual_source_original_dry_full_size_handoff_frame'];lo=p['actual_source_original_green_full_size_frame']
  if not lo<=f<=h:continue
  ge=g.evaluated_get(dg);de=d.evaluated_get(dg)
  assert (not ge.hide_render)!=(not de.hide_render) and (not ge.hide_viewport)!=(not de.hide_viewport)
  # Hidden view-layer actors may be excluded from the depsgraph. Do not
  # demand a hidden evaluated transform/property update. Compare the real
  # visible native peer matrix against the exact retained peer FCurves
  # and actual visible parent transform, which do carry the same body.
  chosen=d if f==h else g;actual_visible=de if f==h else ge
  sc=N['evalcomps'](chosen,'scale',f);rot=N['evalcomps'](chosen,'rotation_euler',f);loc=N['evalcomps'](chosen,'location',f)
  parent=chosen.parent.evaluated_get(dg);pm=np.asarray(parent.matrix_world,dtype='f4');assert np.max(abs(pm-np.eye(4)))<2.e-7
  expected=parent.matrix_world@Matrix.LocRotScale(Vector(loc),Euler(rot,'XYZ').to_quaternion(),Vector(sc))
  got=np.asarray(actual_visible.matrix_world,dtype='f8');err=float(np.max(np.abs(got-np.asarray(expected,dtype='f8'))));assert err<2.e-6
  if f<h:
   assert abs(float(actual_visible[N['PROP']])-N['curve'](g,N['PATH'],0).evaluate(f))<2.e-6
  if f==h:
   assert ge.hide_render and ge.hide_viewport and not de.hide_render and not de.hide_viewport and N['curve'](g,N['PATH'],0).evaluate(h)==1.
   assert all(np.array_equal(N['evalcomps'](g,k,h),N['evalcomps'](d,k,h))for k in ('scale','rotation_euler','location'))
   actual.append(dict(axis=p['axis'],actual_handoff=f,actual_visible_native_world_matrix_matches_exact_both_peer_source_channels=True,actual_visible_native_matrix_residual=err,actual_hidden_peer_not_rendered=True,actual_exact_source_material_maturity_endpoint_one=True))
S.frame_set(entry);bpy.context.view_layer.update()
assert len(actual)==b['pairs']and N['snapshot_other'](H,S,fruit)==orig and sha(P)==MS and sha(AP)==AS
out.write_text(json.dumps(dict(scope='Actual independent native stock readback of same-site single-shell existing paired fruit source with exact material graph endpoints and native evaluated handoff matrix/visibility; actual rendered material/whole shell and other plant contact still pending. No native source save or render.',native_master_sha256=MS,native_author_sha256=AS,source_original_master_sha256=b['M'],source_original_author_sha256=b['A'],exact_candidate_pure_source_sha256=b['plan'],exact_independent_pure_source_sha256=b['ind'],actual_original_all_native_mesh_data_other_actors_and_camera_unchanged=True,actual_original_fruit_peer_actor_ids_and_parent_owners_preserved=True,actual_original_green_dry_and_seam_material_graphs_preserved=True,actual_source_new_material_graph_endpoints_exact=True,actual_new_curve_values_and_handoff_half_date_source_exact=True,actual_native_evaluated_world_matrix_and_gate_handoffs=actual,actual_native_no_source_save_or_render=True),ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print('ACTUAL NATIVE STOCK FRUIT SAME-SITE SINGLE-SHELL REOPEN PASS',slug,flush=True)
