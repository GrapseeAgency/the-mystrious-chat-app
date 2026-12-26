"""Future additive real native V255 floral anthesis. Existing native
corolla mesh vertices/topology/materials/closed positions, all original
flower actor IDs/physical locations and bud/fruit/leaf/wood clocks retained.
Duplicate old shared flower action only where corrected gradual growth
intentionally differs; exact old modifier global morph FCurve is intact.
Add true per-member local opening fields, no fake flowers. No bpy launch
by worker; root-only future author/independent stock required.
"""
import json,hashlib,math,struct
from array import array
from pathlib import Path
from animation_plan import scale_rows,visibility_rows,flower_open_rows,flower_schedule
from chronological_flower_bud_source import corrected_flower_rows
from real_organ_anthesis import gradual_corolla_rows,anthesis_partition,member_plan,local_fraction
from apical_node_plan import sample_curve
import organs_traced as org
D=Path(__file__).resolve().parent
ATTR_ID='V255 original flower petal member';ATTR_ON='V255 local anthesis onset';ATTR_FIN='V255 local anthesis completion'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(fc):return [(int(round(k.co.x)),float(k.co.y))for k in fc.keyframe_points]
def channel(o,prop,idx=0):
 a=o.animation_data.action if o.animation_data else None;q=[f for f in a.fcurves if f.data_path==prop and f.array_index==idx] if a else []
 need(len(q)==1,'expected unique real existing native source key channel '+o.name+' / '+prop);return q[0]
def exact_rows(fc,want,interp,tol=5e-6):
 got=rows(fc);need(len(got)==len(want) and all(a==b and abs(x-y)<tol for (a,x),(b,y)in zip(got,want))and all(k.interpolation==interp for k in fc.keyframe_points),'actual native source key values/clock/interpolation differs');return got

def snapshot_action(a):
 return [[x.data_path,x.array_index,x.extrapolation,[(float(k.co.x),float(k.co.y),k.interpolation,tuple(k.handle_left),tuple(k.handle_right),k.handle_left_type,k.handle_right_type)for k in x.keyframe_points]]for x in sorted(a.fcurves,key=lambda q:(q.data_path,q.array_index))]
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def exact_original_native_site_tracks(scene,sites,rho):
 for i,s in enumerate(sites):
  if not s['flower']:continue
  b,c,f,e=corrected_flower_rows(s,rho);bud=scene.objects['Resting bud %04d'%i];fl=scene.objects['Open flower %04d'%i];fruit=scene.objects['Fruit capsule %04d'%i]
  for ob,src in ((bud,b),(fl,c),(fruit,f)):
   w=scale_rows(src)
   for n in range(3):exact_rows(channel(ob,'scale',n),w,'LINEAR')
   exact_rows(channel(ob,'hide_render',0),visibility_rows(w),'CONSTANT')
  p='modifiers["Botanical petal unfold"]["%s"]'%fl['corolla_open_socket'];exact_rows(channel(fl,p,0),flower_open_rows(s,rho),'LINEAR')
  need(bud.parent==fl.parent==fruit.parent and fl.modifiers['Botanical petal unfold'].node_group and fl.get('native_corolla_morph'),'actual prior flower/bud/fruit biological source site identity missing')

def mesh_source_equal(mesh,g):
 need(len(mesh.vertices)==len(g.v) and len(mesh.polygons)==len(g.f) and mesh.get('true_morph_vertex_count')==len(g.folded_v),'actual old native source corolla geometry donor structure differs')
 closed=mesh.attributes['closed_bud_position'];need(closed.domain=='POINT'and closed.data_type=='FLOAT_VECTOR'and len(closed.data)==len(g.v),'actual original native folded tissue attribute missing')
 mx=max(math.dist(tuple(p.co),q)for p,q in zip(mesh.vertices,g.v));mf=max(math.dist(tuple(p.vector),g.folded_v.get(i,g.v[i]))for i,p in enumerate(closed.data));need(mx<3e-7 and mf<3e-7 and all(tuple(p.vertices)==q and p.material_index==m for p,q,m in zip(mesh.polygons,g.f,g.mi)),'actual old donor source float32 positions/faces/material order differs');return mx,mf

def native_mesh_hash(mesh):
 a=array('f',[0.])*(len(mesh.vertices)*3);mesh.vertices.foreach_get('co',a);b=array('f',[0.])*(len(mesh.vertices)*3);mesh.attributes['closed_bud_position'].data.foreach_get('vector',b)
 return dict(opened_actual_float32_native_shape_sha256=hashlib.sha256(a.tobytes()).hexdigest(),closed_actual_float32_native_shape_sha256=hashlib.sha256(b.tobytes()).hexdigest(),original_native_face_material_order_sha256=dig([(tuple(x.vertices),x.material_index)for x in mesh.polygons]),original_vertices=len(mesh.vertices),original_faces=len(mesh.polygons))

def copy_flower_group(old,socket_id):
 group=old.copy();group.name='V255 genuine distinct corolla tissue anthesis | same source positions';n=group.nodes;l=group.links
 inp=next(x for x in n if x.bl_idname=='NodeGroupInput');scale=next(x for x in n if x.bl_idname=='ShaderNodeVectorMath'and x.operation=='SCALE');links=list(scale.inputs['Scale'].links);need(len(links)==1 and links[0].from_node==inp and links[0].from_socket.name=='Open fraction' and inp.outputs['Open fraction'].identifier==socket_id,'new exact copy original native unfold group/socket source differs')
 lo=n.new('GeometryNodeInputNamedAttribute');lo.data_type='FLOAT';lo.inputs['Name'].default_value=ATTR_ON;lo.label='V255 actual original member onset fraction';hi=n.new('GeometryNodeInputNamedAttribute');hi.data_type='FLOAT';hi.inputs['Name'].default_value=ATTR_FIN;hi.label='V255 actual original member completion fraction'
 w=n.new('ShaderNodeMapRange');w.data_type='FLOAT';w.interpolation_type='LINEAR';w.clamp=True;w.label='V255 actual original respective petal or bell opening';w.inputs['To Min'].default_value=0.;w.inputs['To Max'].default_value=1.;l.remove(links[0]);l.new(inp.outputs['Open fraction'],w.inputs['Value']);l.new(lo.outputs['Attribute'],w.inputs['From Min']);l.new(hi.outputs['Attribute'],w.inputs['From Max']);l.new(w.outputs['Result'],scale.inputs['Scale']);return group

def replace_existing_fc(fc,want,owner,interp):
 k=fc.keyframe_points
 while len(k):k.remove(k[-1],fast=True)
 k.add(len(want));k.foreach_set('co',[float(x)for f,v in want for x in (f,v)])
 for q in k:q.interpolation=interp
 fc.update();fc.update_autoflags(owner)

def apply_native_anthesis(bpy,scene,cfg,axes,sites,slug):
 rho=slug.startswith('rho');exact_original_native_site_tracks(scene,sites,rho);proofp=D/('actual-prior-'+slug+'-v255-real-anthesis-timing-proof.json');pr=json.loads(proofp.read_text());need(pr['source_all_variant_phase_max_true_petal_displacement_improves']and pr['source_same_original_per_site_bud_and_fruit_tracks']and pr['source_new_native_member_uneven_anthesis_endpoint_geometry_unchanged'],'sealed source actual timing/original donor proof missing')
 flowers=[(i,s)for i,s in enumerate(sites)if s['flower']];need(len(flowers)==pr['actual_previous_native_flower_count'],'exact native existing floral source actor count differs');plans={x['variant']:x['source_exact_flower_member_plan']for x in pr['source_variant_plans']};meshproof=[];md={}
 for variant in range(8):
  m=bpy.data.meshes[slug+' | flower anatomy %d'%variant];M={x.name:i for i,x in enumerate(m.materials)};g,members,attrs=anthesis_partition(org,cfg,variant,rho,M);p=plans[variant]
  need(len(members)==p['source_original_member_count']and len(g.v)==p['source_original_total_vertices']and len(g.folded_v)==p['source_original_folded_petal_points'],'actual reconstructed exact existing tissue membership differs from source proof')
  # Python pure source used deterministic vector doubles, actual mathutils
  # native float32 donor may differ at submicron scale. Require actual
  # existing donor equality with reconstructed native donor in its own runtime.
  mx,mf=mesh_source_equal(m,g);old=native_mesh_hash(m);need(not any(m.attributes.get(n)for n in (ATTR_ID,ATTR_ON,ATTR_FIN)),'fresh exact existing native mesh, no doubled derivation')
  for nm,typ,field,x in ((ATTR_ID,'INT','value',[a[0]for a in attrs]),(ATTR_ON,'FLOAT','value',[a[1]for a in attrs]),(ATTR_FIN,'FLOAT','value',[a[2]for a in attrs])):
   q=m.attributes.new(nm,typ,'POINT');q.data.foreach_set(field,x)
  m.update();need(native_mesh_hash(m)==old,'existing original actual flower shape/donor topology/material changed');md[variant]=m
  meshproof.append(dict(variant=variant,actual_prior_full_native_opened_folded_faces_hash=old,actual_native_reconstructed_existing_opened_max_error_m=mx,actual_native_reconstructed_existing_folded_max_error_m=mf,actual_original_member_plan=member_plan(g,members,attrs)))
 first=scene.objects['Open flower %04d'%flowers[0][0]];source_group=first.modifiers['Botanical petal unfold'].node_group;sid=first['corolla_open_socket'];newgroup=copy_flower_group(source_group,sid);old_actions={};new_actions={};keys=[];record=[]
 for i,s in flowers:
  fl=scene.objects['Open flower %04d'%i];b,oldc,f,e=corrected_flower_rows(s,rho);_,newc,_,_=gradual_corolla_rows(s,rho);oldact=fl.animation_data.action;oldslot=getattr(fl.animation_data,'action_slot',None);oldactname=oldact.name
  need(fl.data==md[s['variant']]and fl.modifiers['Botanical petal unfold'].node_group==source_group and fl['corolla_open_socket']==sid,'actual prior exact same original flower donor/group actor mismatch')
  # Preserve old shared animation action datablock in this new distinct
  # native file, older master untouched; no editing previous action curves.
  if oldactname not in old_actions:old_actions[oldactname]=dig(snapshot_action(oldact));oldact.use_fake_user=True
  w=scale_rows(newc);k=(oldactname,tuple(w))
  newact=new_actions.get(k)
  if newact is None:
   newact=oldact.copy();newact.name='V255 gradual true floral emergence %04d'%len(new_actions);new_actions[k]=newact
  fl.animation_data.action=newact
  if oldslot is not None:
   x=[q for q in newact.slots if q.identifier==oldslot.identifier];need(len(x)==1,'exact compatible copied old native action slot missing');fl.animation_data.action_slot=x[0];need(fl.animation_data.action_slot==x[0],'native copied exact compatible action slot failed')
  if oldactname not in keys or k not in record:
   # Update only actual new copy scale and hide-render FCurves. The original
   # global open fraction channel and old source animation remain untouched.
   if k not in record:
    for n in range(3):replace_existing_fc(channel(fl,'scale',n),w,fl,'LINEAR')
    replace_existing_fc(channel(fl,'hide_render',0),visibility_rows(w),fl,'CONSTANT');record.append(k)
  path='modifiers["Botanical petal unfold"]["%s"]'%sid;exact_rows(channel(fl,path),flower_open_rows(s,rho),'LINEAR')
  fl.modifiers['Botanical petal unfold'].node_group=newgroup;need(fl.modifiers['Botanical petal unfold'].node_group==newgroup and fl['corolla_open_socket']==sid,'native original exact global open socket changed')
  fl['v255_original_flower_site_identity']=i;fl['v255_original_full_native_flower_action_name']=oldactname;keys.append(oldactname)
 for name,d in old_actions.items():need(dig(snapshot_action(bpy.data.actions[name]))==d,'previous actual original floral FCurves changed instead of copy')
 # All source actor identities retained; old bud/fruit animation source
 # and original physical locations untouched, except intentional separate
 # actual corolla scale & per-member mouth opening geometry.
 contract=dict(species=slug,source_timing_anthesis_proof_sha256=sha(proofp),original_native_flower_sites=len(flowers),old_native_source_flower_actor_actions_retained_digest=old_actions,actual_new_native_copied_growth_action_count=len(new_actions),actual_original_native_flower_meshes_and_closed_folded_data_unchanged=meshproof,original_flower_physical_seats_unchanged=True,original_bud_fruit_leaf_wood_source_unchanged=True,actual_new_native_geometry_group=newgroup.name,actual_original_native_geometry_group=source_group.name,actual_native_global_open_socket_unchanged=sid,scope='Future actual local V255 native author source; new whole-source independent stock and matched visualization required.')
 scene['v255_species_true_member_anthesis_source']=True;scene['v255_true_existing_flower_actor_count']=len(flowers);scene['v255_exact_source_anthesis_contract_sha256']=dig(contract);return contract
