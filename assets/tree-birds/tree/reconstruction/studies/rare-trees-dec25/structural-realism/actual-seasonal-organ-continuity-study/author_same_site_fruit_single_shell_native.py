"""Future additive exact-input native fruit continuity author.
No Blender run in this turn. Preserve original fruit peer IDs, exact
existing meshes, source parent/anchor, entire old wood/leaf/flower/clock.
Existing green and dry material endpoint graph blend through same-site
one-visible-shell handoff, then old dry source remains exact. Native stock
reopen and actual visual/full-surface physical review are separate.
"""
from pathlib import Path
import bpy,numpy as np,json,hashlib,sys
PROP='Existing_fruit_ripening_maturity';PATH='["'+PROP+'"]'
PINS={'jac':dict(M='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f',A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',oldM='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',oldA='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',stock='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60',census='30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890',plan='e1d27c254b5051f24a52d4d6c8e200d0bcd1be691333184b3cddcd17e1aa1f75',ind='074a79548e7b2e1068858ef31a1f403ab584b079e0be094aa04d408f49b5254c',actors=9915,pairs=160,keys=31427),
 'silk':dict(M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',oldM='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',oldA='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',stock='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4',census='64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d',plan='c48afc6dec4c25ac8a3fa974039c00fbfff3ebc7c748cb77e36be84960d629dd',ind='cdd32a47b496875c2c59cdf130bfcd9c1e56bafbee0ff26c21b4a5aa8e0517bc',actors=5203,pairs=118,keys=22731)}
MATERIAL='9b978166f922920c47dd44d7f4b3b3c4456ddf327bdf3443380c22b9f9689d34'
HELPER='0ded996358274b0720dcab44dc5b305d96f6def0b8e195635abc8c811f6de665'
GREEN_EXCLUDE=('scale','rotation_euler','hide_render','hide_viewport',PATH)
DRY_EXCLUDE=('scale','hide_render','hide_viewport')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def module(p,h):
 assert sha(p)==h;N={'__name__':'exact_prior_source_definitions'};exec(compile(p.read_bytes(),p.name,'exec'),N);return N
def load_inputs(slug,plan,ind,cens,stock):
 b=PINS[slug]
 for k,p in [('plan',plan),('ind',ind),('census',cens),('stock',stock)]:assert sha(p)==b[k]
 q=read(plan);i=read(ind);c=read(cens);s=read(stock)
 assert q['source_master_sha256']==c['source_master_sha256']==b['oldM'] and q['source_author_sha256']==c['source_author_sha256']==b['oldA']and q['exact_native_old_fruit_census_sha256']==b['census']and i['exact_source_candidate_sha256']==b['plan']
 assert q['actual_selected_paired_sites']==c['actual_paired_existing_fruit_sites']==i['actual_candidate_pairs']==b['pairs']and q['actual_candidate_same_site_shell_double_visible_integer_or_half_frame_count']==0 and i['actual_all_handoff_source_vertex_payloads_identical']and i['actual_all_real_green_and_dry_unchanged_ends_subframe_exact'] and i['actual_all_root_radial_envelope_bounded_by_original_full_size_peers']
 if slug=='jac':
  assert s['native_master_sha256']==b['M']and s['native_author_sha256']==b['A']and s['actual_native_wood_absolute_payload_count']==b['keys']
 else:assert s['master_sha256']==b['M']and s['actual_reopened_wood_key_payloads_exact_byte_equal']==b['keys']
 return b,q,i,c
def curve(o,path,j):
 a=o.animation_data.action;f=a.fcurves.find(path,index=j);assert f and not f.mute and not f.modifiers;return f
def co(f):return cols(f.keyframe_points,'co',2)
def replace(o,path,j,knots,interp):
 f=curve(o,path,j);kp=f.keyframe_points;n0=len(kp);v=np.asarray(knots,dtype='f4');n=len(v)
 assert np.all(np.diff(v[:,0])>0)and np.isfinite(v).all()and all(k.interpolation==interp for k in kp)
 group=f.group.name if f.group else '';ex=f.extrapolation;ptr=f.as_pointer()
 if n>n0:kp.add(n-n0)
 elif n<n0:
  for _ in range(n0-n):kp.remove(kp[-1],fast=True)
 for k in kp:
  if k.interpolation!=interp:k.interpolation=interp
 kp.foreach_set('co',v.reshape(-1));f.update();assert np.array_equal(co(f),v)and all(k.interpolation==interp for k in f.keyframe_points)
 assert f.as_pointer()==ptr and (f.group.name if f.group else '')==group and f.extrapolation==ex
 return hd(v)
def new_maturity(o,ks):
 assert PROP not in o and o.animation_data.action.fcurves.find(PATH) is None
 v=np.asarray(ks,dtype='f4');assert v[0,1]==0. and v[-1,1]==1. and np.min(np.diff(v[:,1]))>=0
 o[PROP]=0.;f=o.animation_data.action.fcurves.new(data_path=PATH,index=0,action_group='Same site fruit ripening phase');f.keyframe_points.add(len(v));f.keyframe_points.foreach_set('co',v.reshape(-1))
 for k in f.keyframe_points:k.interpolation='LINEAR'
 f.extrapolation='CONSTANT';f.update();assert np.array_equal(co(f),v);return hd(v)
def donor_geometry(o,old,matindex):
 m=o.data;assert m.name==old['name']and not m.shape_keys and [len(m.vertices),len(m.polygons),len(m.loops)]==old['counts']
 v=cols(m.vertices,'co',3);l=cols(m.loops,'vertex_index',1,'i4').reshape(-1);p=cols(m.polygons,'loop_start',1,'i4').reshape(-1);off=np.r_[p,np.array([len(l)],dtype='i4')].astype('i4')
 f=cols(m.polygons,'material_index',1,'i4').reshape(-1)
 assert hd(v)==old['positions_sha256']and hd(l)==old['corner_sha256']and hd(off)==old['face_offset_sha256']and hd(f)==matindex
 assert [a.name for a in m.materials]==old['native_material_names']
 return v
def fruit_static(H,o,exclude):
 return dict(actor=o.name,parent=o.parent.name if o.parent else None,parent_type=o.parent_type,mesh=o.data.name,source_data_materials=[m.name for m in o.data.materials],matrix_parent_inverse=tuple(tuple(x)for x in o.matrix_parent_inverse),original_remaining_action_sha256=H['native_actions'](o,exclude),actual_original_modifiers=[(m.name,m.type)for m in o.modifiers],actual_original_constraints=[(m.name,m.type)for m in o.constraints],actual_original_collections=sorted(c.name for c in o.users_collection))
def snapshot_other(H,S,fruit):
 # All mesh geometry including fruit mesh data/material indices, and all
 # unedited actors' original channels, other organ owners and cameras.
 meshes={o.data.name:o.data for o in S.objects if o.type=='MESH'}
 other={o.name:H['actor'](o,False)for o in S.objects if o.name not in fruit}
 cam={o.name:[H['actor'](o),H['native_actions'](o.data),o.data.type,o.data.lens,o.data.ortho_scale,o.data.clip_start,o.data.clip_end]for o in S.objects if o.type=='CAMERA'}
 return dict(original_all_scene_mesh_data_sha256=hs({n:H['skin'](m)for n,m in meshes.items()}),original_all_nonfruit_actor_source_sha256=hs(other),original_all_camera_sha256=hs(cam),original_camera_name=S.camera.name,original_world_name=S.world.name,original_clock=[S.frame_start,S.frame_end,S.render.fps],original_scene_actor_count=len(S.objects))
def matrot(x):
 a,b,c=x;sa,ca=np.sin(a),np.cos(a);sb,cb=np.sin(b),np.cos(b);sc,cc=np.sin(c),np.cos(c)
 return np.asarray([[cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa],[sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa],[-sb,cb*sa,cb*ca]],dtype='f8')
def evalcomps(o,p,f):return np.asarray([curve(o,p,j).evaluate(f)for j in range(3)],dtype='f8')
def check_gate(o,f):return curve(o,'hide_render',0).evaluate(f)<.5 and curve(o,'hide_viewport',0).evaluate(f)<.5
def check_new_rows(H,r,g,d,v):
 actual=[]
 for o,key,paths,interps in [(g,'new_green_scale_xyz_knots',['scale']*3,['LINEAR']*3),(g,'new_green_rotation_xyz_knots',['rotation_euler']*3,['LINEAR']*3),(d,'new_dry_scale_xyz_knots',['scale']*3,['LINEAR']*3)]:
  for j,k in enumerate(r[key]):
   f=curve(o,paths[j],j);p=np.asarray(k,dtype='f4');assert np.array_equal(co(f),p) and all(x.interpolation==interps[j]for x in f.keyframe_points);actual.append(hd(p))
 for o,key in [(g,'new_green_hide_render_viewport_constant_knots'),(d,'new_dry_hide_render_viewport_constant_knots')]:
  for p in ('hide_render','hide_viewport'):
   f=curve(o,p,0);a=np.asarray(r[key],dtype='f4');assert np.array_equal(co(f),a)and all(k.interpolation=='CONSTANT'for k in f.keyframe_points);actual.append(hd(a))
 f=curve(g,PATH,0);a=np.asarray(r['new_green_continuous_material_maturity_linear_knots'],dtype='f4');assert np.array_equal(co(f),a)and all(k.interpolation=='LINEAR'for k in f.keyframe_points);actual.append(hd(a))
 lo=r['actual_source_original_green_full_size_frame'];hi=r['actual_source_original_dry_full_size_handoff_frame'];cnt=0
 for t in np.arange(lo,hi+.001,.5):
  gv=check_gate(g,float(t));dv=check_gate(d,float(t));assert gv!=dv;cnt+=1
 a0=evalcomps(g,'scale',hi);b0=evalcomps(d,'scale',hi);a1=evalcomps(g,'rotation_euler',hi);b1=evalcomps(d,'rotation_euler',hi);a2=evalcomps(g,'location',hi);b2=evalcomps(d,'location',hi)
 assert np.array_equal(a0,b0)and np.array_equal(a1,b1)and np.array_equal(a2,b2)and f.evaluate(hi)==1.
 a3=(matrot(a1)@(v.astype('f8')*a0).T).T+a2;b3=(matrot(b1)@(v.astype('f8')*b0).T).T+b2
 assert np.array_equal(a3,b3)
 return dict(axis=r['axis'],actual_all_replacement_curve_payloads_sha256=hs(actual),actual_same_shell_native_curve_half_samples=cnt,actual_handoff_native_equal_pose=True)
def run():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==8
 slug,plan0,ind0,cens0,stock0,mat0,helper0,out0=args
 plan,ind,cens,stock,matp,helper,out=map(Path,(plan0,ind0,cens0,stock0,mat0,helper0,out0));b,q,i,c=load_inputs(slug,plan,ind,cens,stock)
 H=module(helper,HELPER);M=module(matp,MATERIAL);assert M['PROP']==PROP
 P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');assert sha(P)==b['M']and sha(AP)==b['A']and out.parent.is_dir()and not out.exists()and not out.with_suffix('.author.json').exists()
 a=read(AP);assert a['sha256']==b['M'];D=bpy.data;S=bpy.context.scene;entry=S.frame_current
 assert len(S.objects)==b['actors'] and not D.libraries and S.camera.name==a['full_profile_camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
 rows=q['actual_native_candidate_all_exact_pair_rows'];assert len(rows)==b['pairs']
 fruit={n for r in rows for n in (r['green_actor'],r['dry_actor'])};assert len(fruit)==2*b['pairs']
 assert fruit=={r['name']for r in a['fruit_anchor_witnesses']};W=a['stable_axis_history'];w0={r['name']:r for r in a['fruit_anchor_witnesses']}
 orig=snapshot_other(H,S,fruit);fs={};payload={};materials=None
 for r in rows:
  g=D.objects[r['green_actor']];d=D.objects[r['dry_actor']];ow=D.objects[W[r['axis']]['native_object']]
  assert g.parent==d.parent==ow and g.parent_type==d.parent_type=='OBJECT'and not g.modifiers and not d.modifiers and not g.constraints and not d.constraints
  assert np.array_equal(np.asarray(g.matrix_parent_inverse),np.eye(4))and np.array_equal(np.asarray(d.matrix_parent_inverse),np.eye(4))
  assert w0[g.name]['station']==w0[d.name]['station']==r['station'] and w0[g.name]['axis']==w0[d.name]['axis']==r['axis'] and not w0[g.name]['dry']and w0[d.name]['dry']
  assert H['owner_rna'](g)==r['exact_native_green_actor_source_action_sha256']and H['owner_rna'](d)==r['exact_native_dry_actor_source_action_sha256']
  gv=donor_geometry(g,c['actual_old_fruit_donor_geometries'][r['exact_original_green_donor']],r['exact_native_shared_face_material_index_sha256']);dv=donor_geometry(d,c['actual_old_fruit_donor_geometries'][r['exact_original_dry_donor']],r['exact_native_shared_face_material_index_sha256'])
  assert np.array_equal(gv,dv)and hd(gv)==r['exact_native_shared_vertex_sha256'];payload[g.name]=gv
  assert len(g.material_slots)==len(d.material_slots)==2 and all(x.link=='DATA'for o in (g,d)for x in o.material_slots)
  mn=[g.material_slots[0].material.name,d.material_slots[0].material.name,g.material_slots[1].material.name]
  assert g.material_slots[1].material==d.material_slots[1].material
  if materials is None:materials=mn
  else:assert mn==materials
  fs[g.name]=fruit_static(H,g,GREEN_EXCLUDE);fs[d.name]=fruit_static(H,d,DRY_EXCLUDE)
 oldgreen,olddry,seam=[D.materials[n]for n in materials]
 # Same original material flags affecting the shader endpoint; no alpha
 # blending, displacement mode or volume substitution at the handoff.
 for p in ('surface_render_method','use_transparency_overlap','use_screen_refraction','displacement_method','use_backface_culling'):
  if hasattr(oldgreen,p):assert getattr(oldgreen,p)==getattr(olddry,p)
 old_graphs={m.name:H['graph'](m)for m in (oldgreen,olddry,seam)}
 new,mp=M['build'](D,oldgreen,olddry,slug);assert M['verify'](oldgreen,olddry,new)==mp
 witnesses=[]
 for r in rows:
  g=D.objects[r['green_actor']];d=D.objects[r['dry_actor']]
  for j in range(3):
   replace(g,'scale',j,r['new_green_scale_xyz_knots'][j],'LINEAR');replace(g,'rotation_euler',j,r['new_green_rotation_xyz_knots'][j],'LINEAR');replace(d,'scale',j,r['new_dry_scale_xyz_knots'][j],'LINEAR')
  for o,key in [(g,'new_green_hide_render_viewport_constant_knots'),(d,'new_dry_hide_render_viewport_constant_knots')]:
   for p in ('hide_render','hide_viewport'):replace(o,p,0,r[key],'CONSTANT')
  new_maturity(g,r['new_green_continuous_material_maturity_linear_knots'])
  g.material_slots[0].link='OBJECT';g.material_slots[0].material=new
  assert g.data.materials[0]==oldgreen and g.material_slots[0].material==new and g.material_slots[1].material==seam and d.material_slots[0].material==olddry
  assert fruit_static(H,g,GREEN_EXCLUDE)==fs[g.name]and fruit_static(H,d,DRY_EXCLUDE)==fs[d.name]
  witnesses.append(check_new_rows(H,r,g,d,payload[g.name]))
 S.frame_set(entry);bpy.context.view_layer.update()
 assert snapshot_other(H,S,fruit)==orig and {m.name:H['graph'](m)for m in (oldgreen,olddry,seam)}==old_graphs
 assert M['verify'](oldgreen,olddry,new)==mp and all(sha(p)==b[k]for p,k in [(P,'M'),(AP,'A'),(plan,'plan'),(ind,'ind'),(cens,'census'),(stock,'stock')])
 report=dict(scope='Separate exact native same-site single shell fruit material transition candidate; all other original native mesh data and unrelated actor/season/clock source preserved. Actual native FCurve source values and per-site same-shell handoff checked; independent stock reopen, actual shader/visual and complete shell contact remain required.',source_master_sha256=b['M'],source_author_sha256=b['A'],exact_previous_source_sha256=b['oldM'],exact_original_source_stock_sha256=b['stock'],exact_candidate_pure_source_sha256=b['plan'],exact_independent_pure_source_sha256=b['ind'],exact_original_actual_fruit_census_sha256=b['census'],exact_native_material_source_sha256=MATERIAL,exact_native_helper_source_sha256=HELPER,actual_same_site_fruit_pairs=b['pairs'],actual_original_fruit_actor_ids_retained=len(fruit),actual_original_all_mesh_data_other_actors_and_camera_proof=orig,actual_original_fruit_unmodified_native_action_and_parent_sha256=hs(fs),actual_original_green_dry_and_seam_material_graphs_sha256=old_graphs,actual_native_new_continuous_material_endpoint_graph_proof=mp,actual_native_new_handoff_curve_rows_sha256=hs(witnesses),actual_native_all_half_date_exclusive_shell_source_samples=sum(x['actual_same_shell_native_curve_half_samples']for x in witnesses),actual_original_leaf_wood_flower_and_existing_dry_release_preserved=True,actual_native_no_source_render=True)
 assert 'separate_same_site_fruit_single_shell_study'not in a;a['separate_same_site_fruit_single_shell_study']=report;a['master']=out.name;a['status']+=' Separate same-site fruit continuous ripening study'
 D.texts.new('Separate same-site fruit single shell receipt').write(json.dumps(report,ensure_ascii=False,indent=2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size
 with out.with_suffix('.author.json').open('x',encoding='utf-8')as f:f.write(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 print('EXACT NATIVE SAME SITE FRUIT SINGLE SHELL',slug,a['sha256'],a['nbytes'],flush=True)
if __name__=='__main__':run()
