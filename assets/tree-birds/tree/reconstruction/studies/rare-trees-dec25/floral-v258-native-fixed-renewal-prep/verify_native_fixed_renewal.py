"""Future independent actual native V258 fixed-seat renewal verifier.
Requires previous original source gates separately retained, with only
exact intended renewal source geometry/age tracks superseded. No native
launch by worker; real evaluated local source vertices + world seats +
true age field at representative frames, all original actor IDs/clocks
and mature original mesh/actual source shader links checked independently.
"""
import math,json
from pathlib import Path
from mathutils import Vector
import native_fixed_renewal as nf
from fixed_seat_renewal_leaf import corrected_full_renewal_vertices,local_progress,leaf_visibility_and_maturity,real_prior_leaf_seats,avg
from animation_plan import scale_rows,renewal_rows,visibility_rows,smooth_rows
from apical_node_plan import sample_curve
from exact_age_shader_source import defval,PROPS
def need(x,m):
 if not x:raise RuntimeError(m)
def exact_source_shader_clone(source,group):
 old=source.node_tree;nodes=group.nodes;copied={}
 need(group.bl_idname=='ShaderNodeTree'and len([x for x in nodes if x.bl_idname=='NodeGroupOutput'])==1,'actual original full shader group missing')
 for a in old.nodes:
  if a.bl_idname=='ShaderNodeOutputMaterial':continue
  n=nodes.get(a.name);need(n and n.bl_idname==a.bl_idname and n.label==a.label and n.mute==a.mute,'actual original source shader node/type/label missing')
  for k in PROPS[a.bl_idname]:
   if hasattr(a,k):need(getattr(n,k)==getattr(a,k),'actual original leaf shader node property differs')
  if a.bl_idname=='ShaderNodeValToRGB':
   A,B=a.color_ramp,n.color_ramp;need(A.interpolation==B.interpolation and A.color_mode==B.color_mode and A.hue_interpolation==B.hue_interpolation and len(A.elements)==len(B.elements)and all(abs(x.position-y.position)<1e-6 and max(abs(c-d)for c,d in zip(x.color,y.color))<1e-6 for x,y in zip(A.elements,B.elements)),'actual full original color ramp not retained')
  need(len(n.inputs)==len(a.inputs)and len(n.outputs)==len(a.outputs),'actual full shader source socket count differs')
  for x,y in zip(n.inputs,a.inputs):
   need(x.name==y.name and x.bl_idname==y.bl_idname,'actual source shader socket name/type differs')
   if not hasattr(y,'default_value')or y.is_linked:continue
   z,w=defval(x.default_value),defval(y.default_value)
   need(z==w if not isinstance(w,(tuple,float))else (len(z)==len(w)and all(abs(c-d)<1e-6 for c,d in zip(z,w)))if isinstance(w,tuple)else abs(z-w)<1e-6,'actual original shader socket value not exact')
  copied[n.name]=n
 expected=[]
 for l in old.links:
  fr=l.from_node.name;fi=next(i for i,s in enumerate(l.from_node.outputs)if s==l.from_socket)
  if l.to_node.bl_idname=='ShaderNodeOutputMaterial':to='<exact output>';ti=0
  else:to=l.to_node.name;ti=next(i for i,s in enumerate(l.to_node.inputs)if s==l.to_socket)
  expected.append((fr,fi,to,ti))
 actual=[]
 for l in group.links:
  fr=l.from_node.name;fi=next(i for i,s in enumerate(l.from_node.outputs)if s==l.from_socket)
  if l.to_node.bl_idname=='NodeGroupOutput':to='<exact output>';ti=0
  else:to=l.to_node.name;ti=next(i for i,s in enumerate(l.to_node.inputs)if s==l.to_socket)
  actual.append((fr,fi,to,ti))
 need(sorted(expected)==sorted(actual),'actual complete original young/mature material links not exact')
 return dict(original_material=source.name,native_source_shader_group=group.name,actual_original_full_shader_node_count=len(copied),actual_original_full_shader_link_count=len(actual))
def material_age_proof(bpy,mat):
 n=mat.node_tree.nodes;f=[x for x in n if x.bl_idname=='ShaderNodeAttribute'];mix=[x for x in n if x.bl_idname=='ShaderNodeMixShader'];out=[x for x in n if x.bl_idname=='ShaderNodeOutputMaterial'];need(len(f)==len(mix)==len(out)==1 and f[0].attribute_name==nf.AGE and f[0].attribute_type=='GEOMETRY','actual material chronological field missing')
 def source(input_):
  need(input_.is_linked and len(input_.links)==1,'actual material age/driven surface input missing')
  return input_.links[0].from_node,input_.links[0].from_socket
 need(source(mix[0].inputs[0])==(f[0],f[0].outputs['Fac'])and source(out[0].inputs['Surface'])==(mix[0],mix[0].outputs['Shader']),'actual native age factor and shader output link differs')
 young=source(mix[0].inputs[1])[0];mature=source(mix[0].inputs[2])[0]
 need(young.bl_idname==mature.bl_idname=='ShaderNodeGroup'and mat['v258_actual_complete_original_leaf_shader_groups_retained'],'actual complete original young/mature source shader groups missing')
 return [exact_source_shader_clone(bpy.data.materials[mat['v258_actual_original_young_material']],young.node_tree),exact_source_shader_clone(bpy.data.materials[mat['v258_actual_original_mature_material']],mature.node_tree)]

def verify_actual_v258_native(bpy,scene,cfg,axes,sites,slug,author_contract):
 rho=slug.startswith('rho');pp=nf.V258/('v258-true-fixed-evergreen-renewal-source-proof-'+slug+'.json');need(nf.sha(pp)==nf.PINS[slug],'exact pure source renewal proof changed');pr=json.loads(pp.read_text());org=nf.pure_org()
 expected={i:s for i,s in enumerate(sites)if not s.get('juvenile',False)and not s.get('interim',False)and s['phase']<.42};actor={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('New flush ')}
 need(set(actor)==set(expected)and len(actor)==pr['source_original_actual_renewal_actor_sites']==author_contract['actual_existing_source_renewal_actor_count']and scene['v258_exact_native_fixed_renewal_source_contract_sha256']==nf.dig(author_contract),'actual native exact source original renewal actor set differs')
 variants={};geometry=[]
 for v in range(8):
  old=bpy.data.meshes[slug+' | replacement flush %d'%v];me=bpy.data.meshes[old.name+' | V258 fixed petiole seats'];M={x.name:i for i,x in enumerate(old.materials)};m,g,leaves=real_prior_leaf_seats(org,cfg,v,rho,M);p=pr['source_true_eight_variant_existing_renewal_donor_fixed_seats'][v]
  need(nf.dig([g.v,g.f,g.mi])==p['source_exact_original_renewal_donor_geometry_sha256']and nf.mesh_digest(old)==author_contract['actual_old_native_source_mesh_and_new_fields'][v]['old_geometry_sha256'],'actual old original renewal graph/mesh hash differs')
  need(len(me.vertices)==len(old.vertices)==len(g.v)and len(me.polygons)==len(old.polygons)==len(g.f)and all(tuple(x.co)==tuple(y.co)for x,y in zip(me.vertices,old.vertices))and all(tuple(x.vertices)==tuple(y.vertices)for x,y in zip(me.polygons,old.polygons)),'actual full mature new mesh must exactly equal original native donor positions/topology')
  cols={}
  for leaf in p['source_actual_existing_seat_and_physical_growth_proofs']:
   r=leaf['source_original_actual_leaf_range'];expected_col=leaf['source_future_genuine_mature_leaf_material_name']
   for k in range(r['first_face'],r['last_face']):
    orig=old.polygons[k];new=me.polygons[k]
    if old.materials[orig.material_index].name=='leaf_new':
     mat=me.materials[new.material_index];need(mat['v258_actual_original_mature_material']==expected_col and mat['v258_actual_original_young_material']=='leaf_new','actual real member expected material lineage differs')
     if mat.name not in cols:cols[mat.name]=material_age_proof(bpy,mat)
    else:need(me.materials[new.material_index]==old.materials[orig.material_index],'actual original non-upper surface material changed')
  variants[v]=(g,leaves,me);geometry.append(dict(variant=v,actual_old_original_mature_mesh_exact=True,actual_genuine_shader_source_age_groups=cols))
 oldacts=set();templates=set();witness={}
 for i,s in actor.items():
  q=expected[i];v=q['variant'];g,leaves,me=variants[v];n=q['phase'];o=s;mod=o.modifiers[nf.MOD]
  need(o.data==me and o.parent==scene.objects['Evergreen leaf cohort %04d'%i].parent and o['v258_existing_source_renewal_site']==i and mod.type=='NODES','actual old source renewal object original identity differs')
  w=scale_rows(renewal_rows(q,rho));gpath='modifiers["%s"]["%s"]'%(nf.MOD,o['v258_exact_source_growth_socket']);ageids=json.loads(o['v258_exact_material_age_sockets_json']);agew=[smooth_rows(leaf_visibility_and_maturity(q,rho,v,x)['source_future_material_maturation_factor_track'],step=3)for x in leaves]
  for k in range(3):nf.exact_keys(nf.channel(o,'scale',k),[(1,1.),(720,1.)],'LINEAR')
  nf.exact_keys(nf.channel(o,'hide_render'),visibility_rows(w),'CONSTANT');nf.exact_keys(nf.channel(o,gpath),w,'LINEAR')
  for j,k in enumerate(ageids):nf.exact_keys(nf.channel(o,'modifiers["%s"]["%s"]'%(nf.MOD,k)),agew[j],'LINEAR')
  oldacts.add(o['v258_actual_existing_old_action']);templates.add(o.animation_data.action.name)
  if v not in witness or q['phase']<expected[witness[v]]['phase']:witness[v]=i
 need(oldacts==set(author_contract['actual_old_source_action_digests_unchanged'])and len(templates)==author_contract['actual_native_growth_action_template_count'],'actual native entire original renewal clock lineage differs')
 for name,d in author_contract['actual_old_source_action_digests_unchanged'].items():
  a=bpy.data.actions[name];need(nf.dig([[(f.data_path,f.array_index),[(float(k.co.x),float(k.co.y),k.interpolation)for k in f.keyframe_points]]for f in a.fcurves])==d,'old original exact renewal action changed')
 # Bounded meaningful actual geometry witnesses: select two real
 # source variants, early/delayed/mid/full + tissue age. All other actors
 # independently checked exact source clock and donor above.
 actual=[]
 for v in (0,7):
  i=witness[v];q=expected[i];o=actor[i];g,leaves,me=variants[v];w=scale_rows(renewal_rows(q,rho));start=next(f for f,x in w if x>.00001);full=next(f for f,x in w if x>=1.);agew=[smooth_rows(leaf_visibility_and_maturity(q,rho,v,x)['source_future_material_maturation_factor_track'],step=3)for x in leaves]
  for f in (start,start+5,start+17,full,min(720,full+48)):
   scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
   try:
    progress=sample_curve(w,f);want=corrected_full_renewal_vertices(g,leaves,progress,rho,v);ids=[x.value for x in m.attributes[nf.A['id']].data];age=[x.value for x in m.attributes[nf.AGE].data];active={j['j']for j in leaves if local_progress(progress,j['j'],v,rho)>=.00001};valid={k for j in leaves if j['j']in active for k in range(j['source_original_actual_leaf_range']['first_vertex'],j['source_original_actual_leaf_range']['last_vertex'])}
    need(len(ids)==len(set(ids))and set(ids)==valid,'actual native independent visible original renewal member source IDs differ');lookup={i:k for k,i in enumerate(ids)};error=max(math.dist(tuple(p.co),want[i])for p,i in zip(m.vertices,ids));need(error<2e-6,'actual native exact original-source fixed seat analytic field differs')
    seats=[]
    old=scene.objects['Evergreen leaf cohort %04d'%i].evaluated_get(dg)
    for j in leaves:
     k=j['j']
     if k not in active:continue
     r0=j['source_original_actual_leaf_range'];ii=r0['first_vertex'];center=avg([tuple(m.vertices[lookup[x]].co)for x in range(ii,ii+6)]);o0=j['source_true_fixed_petiole_base_m'];err=math.dist(tuple(ev.matrix_world@Vector(center)),tuple(old.matrix_world@Vector(o0)));need(err<3e-6,'actual native real renewal petiole moved away from existing mature shoot seat')
     aa=max(abs(age[lookup[x]]-sample_curve(agew[k],f))for x in range(ii,r0['last_vertex']));need(aa<4e-6,'actual native real local renewal chronological age field mismatch');seats.append(dict(source_original_leaf=k,actual_native_existing_world_petiole_seat_error_m=err,actual_native_local_chronological_age_field_error=aa))
    actual.append(dict(original_source_site=i,variant=v,frame=f,actual_native_existing_leaf_visible_count=len(active),actual_native_source_geometry_vertex_error_m=error,actual_native_real_fixed_seat_and_age_witnesses=seats))
   finally:ev.to_mesh_clear()
 return dict(species=slug,scope='Future actual independent native V258 renewal source check, not production optics; original all previous source gates separately retained except intentional renewal field/age behavior.',actual_all_original_renewal_actor_ids_verified=len(actor),actual_full_original_real_renewal_leaf_count=len(actor)*3,actual_all_original_donor_mesh_and_shader_age_proofs=geometry,actual_all_new_native_source_animation_tracks_verified=True,actual_old_native_shared_renewal_actions_unchanged=True,actual_native_representative_true_renewal_local_geometry_age_and_world_seat_witnesses=actual)
