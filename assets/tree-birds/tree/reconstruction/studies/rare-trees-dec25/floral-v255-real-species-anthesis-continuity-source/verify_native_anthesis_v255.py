"""Future independent real native V255 floral source verification.
Exact old fold/open donor geometry and old actions, unchanged bud/fruit
tracks, actual new per-site gradual corolla FCurves, original actual
flower sites and per-member field surface at true native evaluated dates.
Retained all unrelated physical source stock required in outer verifier.
No scene save/render or native launch in this standalone source recipe.
"""
import json,math,hashlib
from mathutils import Vector
from animation_plan import scale_rows,visibility_rows,flower_open_rows,flower_schedule
from chronological_flower_bud_source import corrected_flower_rows
from phenology_verify_plan import cohort_counts,WITNESS_FRAMES,verify_progression
from real_organ_anthesis import gradual_corolla_rows,anthesis_partition,member_plan,local_fraction
from native_anthesis_v255 import ATTR_ID,ATTR_ON,ATTR_FIN,D,sha,need,dig,snapshot_action,channel,exact_rows,native_mesh_hash,mesh_source_equal
from apical_node_plan import sample_curve
import organs_traced as org

def verify_actual_native_anthesis(bpy,scene,cfg,axes,sites,slug,contract):
 rho=slug.startswith('rho');p=D/('actual-prior-'+slug+'-v255-real-anthesis-timing-proof.json');oldsource=json.loads(p.read_text());need(contract['species']==slug and contract['source_timing_anthesis_proof_sha256']==sha(p)and scene['v255_species_true_member_anthesis_source']and scene['v255_exact_source_anthesis_contract_sha256']==dig(contract),'actual new authored native V255 source contract missing');flowers=[(i,s)for i,s in enumerate(sites)if s['flower']]
 need(len(flowers)==contract['original_native_flower_sites']==scene['v255_true_existing_flower_actor_count']==oldsource['actual_previous_native_flower_count'],'actual original source sites changed instead of genuine correction')
 oldgroup=bpy.data.node_groups[contract['actual_original_native_geometry_group']];newgroup=bpy.data.node_groups[contract['actual_new_native_geometry_group']];need(oldgroup!=newgroup,'actual previous native group not retained separately')
 sid=contract['actual_native_global_open_socket_unchanged'];n=newgroup.nodes;inp=next(q for q in n if q.bl_idname=='NodeGroupInput');scale=next(q for q in n if q.bl_idname=='ShaderNodeVectorMath'and q.operation=='SCALE');mapnode=scale.inputs['Scale'].links[0].from_node
 need(inp.outputs['Open fraction'].identifier==sid and mapnode.bl_idname=='ShaderNodeMapRange'and mapnode.clamp and mapnode.interpolation_type=='LINEAR'and mapnode.inputs['Value'].links[0].from_node==inp and mapnode.inputs['Value'].links[0].from_socket.name=='Open fraction'and mapnode.inputs['From Min'].links[0].from_node.inputs['Name'].default_value==ATTR_ON and mapnode.inputs['From Max'].links[0].from_node.inputs['Name'].default_value==ATTR_FIN and abs(mapnode.inputs['To Min'].default_value)<1e-8 and abs(mapnode.inputs['To Max'].default_value-1.)<1e-8,'actual per-member native geometry node field interpolation source absent')
 # Old group remains identical old uniform interpolation path, not mutated.
 scale0=next(q for q in oldgroup.nodes if q.bl_idname=='ShaderNodeVectorMath'and q.operation=='SCALE');need(scale0.inputs['Scale'].links[0].from_node.bl_idname=='NodeGroupInput' and scale0.inputs['Scale'].links[0].from_socket.identifier==sid,'actual previous source native uniform morph group overwritten')
 meshproof=[];variants={};g0={x['variant']:x for x in contract['actual_original_native_flower_meshes_and_closed_folded_data_unchanged']};attrs={};parts={}
 for v in range(8):
  m=bpy.data.meshes[slug+' | flower anatomy %d'%v];M={q.name:i for i,q in enumerate(m.materials)};g,member,a=anthesis_partition(org,cfg,v,rho,M);mx,mf=mesh_source_equal(m,g);need(native_mesh_hash(m)==g0[v]['actual_prior_full_native_opened_folded_faces_hash'] and member_plan(g,member,a)==g0[v]['actual_original_member_plan'],'actual old native donor geometry or true old source member partition altered')
  ids=m.attributes[ATTR_ID];on=m.attributes[ATTR_ON];fin=m.attributes[ATTR_FIN];need(ids.data_type=='INT'and on.data_type==fin.data_type=='FLOAT'and ids.domain==on.domain==fin.domain=='POINT'and len(ids.data)==len(on.data)==len(fin.data)==len(a),'actual new native member identity fields missing');err=max(abs(float(x.value)-w)for j,x in enumerate(on.data)for w in (a[j][1],));er2=max(abs(float(x.value)-w)for j,x in enumerate(fin.data)for w in (a[j][2],));need(max(err,er2)<2e-6 and all(x.value==y[0]for x,y in zip(ids.data,a)),'actual new native per-member fields differ from exact source petals/bells')
  variants[v]=m;attrs[v]=a;parts[v]=member;meshproof.append(dict(variant=v,old_native_mesh_shape_hash_retained=native_mesh_hash(m),actual_new_native_member_count=len(member),actual_new_native_attribute_max_error=max(err,er2)))
 # Old original flower action curves still separately preserved exact.
 oldaction=contract['old_native_source_flower_actor_actions_retained_digest']
 for name,h in oldaction.items():need(dig(snapshot_action(bpy.data.actions[name]))==h,'actual previous original native flower action changed')
 newaction=set();support=[];t={}
 for i,site in flowers:
  ob=scene.objects['Open flower %04d'%i];bud=scene.objects['Resting bud %04d'%i];fruit=scene.objects['Fruit capsule %04d'%i];need(ob.parent==bud.parent==fruit.parent and ob.data==variants[site['variant']]and ob['v255_original_flower_site_identity']==i and ob['v255_original_full_native_flower_action_name']in oldaction and ob.animation_data.action.name not in oldaction and ob['corolla_open_socket']==sid and ob.modifiers['Botanical petal unfold'].node_group==newgroup,'actual flower site native actor identity/geometry/same parent failed')
  b,c,f,_=gradual_corolla_rows(site,rho);bs,cs,fs=(scale_rows(z)for z in (b,c,f));op=flower_open_rows(site,rho)
  for o,z in ((bud,bs),(ob,cs),(fruit,fs)):
   for j in range(3):exact_rows(channel(o,'scale',j),z,'LINEAR')
   exact_rows(channel(o,'hide_render',0),visibility_rows(z),'CONSTANT')
  exact_rows(channel(ob,'modifiers["Botanical petal unfold"]["%s"]'%sid),op,'LINEAR');newaction.add(ob.animation_data.action.name);t[i]=(bs,cs,fs,op);support.append(dict(source_site=i,original_actor_identity_preserved=True,actual_new_native_scale_key_rows=len(cs),actual_original_bud_fruit_global_open_key_tracks_exact=True))
 need(len(newaction)==contract['actual_new_native_copied_growth_action_count'],'actual shared new native action identities differ')
 # Actual native site-specific global and local member morph evidence,
 # every original donor variant, early opening and full open endpoints.
 witnesses=[]
 for v in range(8):
  i,site=next((i,s)for i,s in flowers if s['variant']==v);a,p,e,b,q,_=flower_schedule(site,rho);ob=scene.objects['Open flower %04d'%i];m=ob.data;closed=m.attributes['closed_bud_position'].data
  for f in (a+5,p,b+5,q):
   scene.frame_set(f);bpy.context.view_layer.update();ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());frac=float(ev.modifiers['Botanical petal unfold'][sid]);need(abs(frac-sample_curve(t[i][3],f))<5e-5,'actual original global native opening clock differs');me=ev.to_mesh()
   try:
    need(len(me.vertices)==len(m.vertices),'actual native true petal topology changed');a0=attrs[v];maxerr=0.
    for j,(x,y,z)in enumerate(zip(me.vertices,m.vertices,closed)):
     local=local_fraction(frac,a0[j][1],a0[j][2]);w=z.vector+(y.co-z.vector)*local;maxerr=max(maxerr,(x.co-w).length)
    need(maxerr<3e-6,'actual new native per-member petal shape differs from real meter source');loc=[local_fraction(frac,q['source_illustrative_member_onset'],q['source_illustrative_member_finish'])for q in parts[v]]
    if f in (p,q):need(all(x>.99998 for x in loc),'actual full original open geometry endpoint not preserved')
    else:need(max(loc)-min(loc)>.004,'actual per-member genuinely staggered source morph absent')
    witnesses.append(dict(actual_source_site=i,variant=v,frame=f,actual_global_native_fraction=frac,actual_member_fraction_range=[min(loc),max(loc)],actual_all_petal_vertex_native_morph_error_m=maxerr))
   finally:ev.to_mesh_clear()
 cohorts={};actualmembers=[]
 frames=(365,390 if not rho else 407,533,628,648,659,680,710,720)
 for f in frames:
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v=[];maxerr=0.;mem=[]
  for i,site in flowers:
   ob=scene.objects['Open flower %04d'%i];o=ob.evaluated_get(dg);b=scene.objects['Resting bud %04d'%i].evaluated_get(dg);fr=scene.objects['Fruit capsule %04d'%i].evaluated_get(dg);actual=(float(b.scale.x),float(o.scale.x),float(fr.scale.x),float(o.modifiers['Botanical petal unfold'][sid]));pred=tuple(sample_curve(q,f)for q in t[i]);maxerr=max(maxerr,max(abs(x-y)for x,y in zip(actual,pred)));v.append(actual);mem.extend((actual[1],local_fraction(actual[3],m['source_illustrative_member_onset'],m['source_illustrative_member_finish']))for m in parts[site['variant']])
  need(maxerr<5e-5,'actual independent per-site native winter/spring/fruit scale/morph schedule differs');c=cohort_counts(v);previous=next(q for q in oldsource['source_census']if q['frame']==f);want=previous['new_globally_enlarged_source_census'];need(all(c[k]==want[k]for k in want if k!='max_actual_open_fraction')and abs(c['max_actual_open_fraction']-want['max_actual_open_fraction'])<5e-5,'actual native revised global seasonal cohort differs from sealed source');cohorts[str(f)]=c
  counts=(sum(z>.6 and .001<w<=.6 for z,w in mem),sum(z>.6 and w>.6 for z,w in mem),sum(z>.6 and w>.90 for z,w in mem));need(counts==(previous['source_new_partially_open_members'],previous['source_new_substantially_open_members'],previous['source_new_near_fully_open_members']),'actual true per-member seasonal progression differs from sealed source');actualmembers.append(dict(frame=f,actual_native_true_member_count=len(mem),actual_native_partial_member_count=counts[0],actual_native_substantial_member_count=counts[1],actual_native_near_full_member_count=counts[2],actual_native_per_site_max_channel_source_error=maxerr))
 if not rho:verify_progression({str(f):cohorts[str(f)]for f in WITNESS_FRAMES})
 else:need(cohorts['648']['enlarged_corolla_sites']==0 and cohorts['720']['substantially_unfolded_bloom_sites']==len(flowers),'actual Rhododendron dormant winter vs returning full bloom source differs')
 return dict(scope='Actual independent native new source anthesis only, previous unrelated full physical native source stock separately required. No visual or production claim.',original_actual_existing_native_flower_site_count=len(flowers),native_original_flower_donor_geometry_unchanged=meshproof,native_original_flower_actions_preserved_exact=True,actual_new_growth_action_count=len(newaction),actual_original_bud_and_fruit_and_global_open_key_rows_exact=True,physical_new_native_member_morph_witnesses=witnesses,actual_native_per_site_source_clock_proof=support,actual_native_new_season_member_and_cohort_proof=actualmembers,actual_global_cohorts=cohorts)
