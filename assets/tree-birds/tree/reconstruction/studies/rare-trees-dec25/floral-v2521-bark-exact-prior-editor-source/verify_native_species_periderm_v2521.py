"""Future independent read-only source check of exact V252 material add.
Call only inside separately approved full native stock verification;
unchanged complete previous geometry/age/root/grass proof must still pass.
No scene render, save, external transfer, or source material mutation.
"""
import json,math,hashlib
from native_species_periderm_v2521 import SPEC,PREFIX,col,native_previous_material_snapshot,shape_weight,need

def verify_native_species_periderm(scene,slug,author_contract):
 d=SPEC[slug];core=scene.objects['Connected cambial wood | roots and scaffold'];ma=core.data.materials[0];nd=ma.node_tree.nodes;bs=nd['Principled BSDF'];q=json.loads(ma['v252_periderm_source_contract_json']);need(ma.name==d['material']and q==json.loads(json.dumps(author_contract))and q['species']==slug and q['source_model']==json.loads(json.dumps(d)),'actual separate species periderm author/source binding absent')
 # Exact old material nodes/defaults/nonterminal links retained; verify the
 # original excluded terminal link sources actually survive as explicit
 # active upstream inputs to the new native shader, not merely old nodes.
 # Independent earlier complete stock may have changed evaluation frame.
 # Read exact material default values at the same authored native frame.
 scene.frame_set(q['actual_material_saved_source_frame'],subframe=q['actual_material_saved_source_subframe'])
 prior=native_previous_material_snapshot(ma);need(prior==q['actual_prior_exact_native_material_snapshot'],'actual prior native material nodes/defaults/old native age animation/editor data modified')
 labels={'local periderm age since actual tissue reach','actual living stem age portion','existing true root geometry mask','actual root tissue maturity portion','continuous existing tissue age blend','metric object bark coordinates','resolved low contrast periderm mottle','periderm mottle anisotropic metres','true species young stem complexion','true species aged bark complexion','local age species periderm complexion','physical lenticel or flake marks','real metric mark distribution','subtle sparse bark mark colors','age gradual fine mark contribution','tiny species specific bark marks','age dependent resolved mottle','subtle resolved complexion contribution','old bark and true new periderm complexion','very shallow new cambial microrelief','gradual age microrelief strength','moderate species matte roughness'}
 exact={PREFIX+x for x in labels};need({n.name for n in nd if n.name.startswith(PREFIX)}==set(q['new_true_native_shader_nodes'])==exact and {n:list(nd[n].location)for n in sorted(exact)}==q['actual_new_native_editor_node_locations'],'actual precise new editable material roster/layout differs')
 def node(name,kind):
  n=nd[PREFIX+name];need(n.bl_idname==kind and n.name==n.label==PREFIX+name,'actual precise native new material node type/identity differs '+name);return n
 def source(n,i):
  s=n.inputs[i];need(s.is_linked and len(s.links)==1,'actual native connection missing');return s.links[0].from_socket
 def same(s,n,name=None):return s.node==n and (name is None or s.name==name)
 def scalar(n,i,v):need(not n.inputs[i].is_linked and abs(float(n.inputs[i].default_value)-v)<2e-6,'exact finite native metric scalar or age constant differs')
 def vector(n,i,v):need(not n.inputs[i].is_linked and max(abs(float(a)-b)for a,b in zip(n.inputs[i].default_value,v))<2e-6,'exact native metric directional coordinate scale differs')
 def only(label):
  p=[n for n in nd if n.label==label];need(len(p)==1,'actual prior chronological material node absent');return p[0]
 def mathop(name,op):n=node(name,'ShaderNodeMath');need(n.operation==op,'native age algebra differs');return n
 older=mathop('local periderm age since actual tissue reach','SUBTRACT');scalar(older,0,1.);need(same(source(older,1),only('Gradual local branch tissue maturation'),'Result'),'actual previous local reach age missing')
 stem=mathop('actual living stem age portion','MULTIPLY');need(same(source(stem,0),older)and same(source(stem,1),only('Actual root exclusion; preexisting moisture retained'),'Fac'),'new age source stem mask not actual same old native geometry attribute')
 rootmask=mathop('existing true root geometry mask','SUBTRACT');scalar(rootmask,0,1.);need(same(source(rootmask,1),only('Actual root exclusion; preexisting moisture retained'),'Fac'),'actual source root exclusion not preserved')
 rootage=mathop('actual root tissue maturity portion','MULTIPLY');need(same(source(rootage,0),rootmask)and same(source(rootage,1),nd['V22 cambial tissue maturity']),'actual original root age curve not preserved')
 age=mathop('continuous existing tissue age blend','ADD');need(same(source(age,0),stem)and same(source(age,1),rootage),'actual new age source composition differs')
 co=node('metric object bark coordinates','ShaderNodeTexCoord');mottlemap=node('periderm mottle anisotropic metres','ShaderNodeVectorMath');need(mottlemap.operation=='MULTIPLY'and same(source(mottlemap,0),co,'Object'),'real metre bark mapping absent');vector(mottlemap,1,d['coarse_aniso'])
 noise=node('resolved low contrast periderm mottle','ShaderNodeTexNoise');scalar(noise,'Scale',d['coarse_scale']);scalar(noise,'Detail',2.);scalar(noise,'Roughness',.56);need(same(source(noise,'Vector'),mottlemap),'actual source resolved complexion coordinates absent')
 def ramp(label,colors,positions,src,out):
  n=node(label,'ShaderNodeValToRGB');need(same(source(n,0),src,out)and len(n.color_ramp.elements)==2,'actual source metric ramp missing')
  need(all(abs(float(e.position)-p)<2e-6 and max(abs(float(a)-b)for a,b in zip(e.color,col(c)))<3e-6 for e,c,p in zip(n.color_ramp.elements,colors,positions)),'actual species bark palette or metric thresholds differ');return n
 young=ramp('true species young stem complexion',d['young_col'],(.22,.78),noise,'Fac');old=ramp('true species aged bark complexion',d['old_col'],(.23,.77),noise,'Fac')
 def mix(name,a,b,w):
  n=node(name,'ShaderNodeMixRGB');need(n.blend_type=='MIX' and same(source(n,1),a)and same(source(n,2),b)and same(source(n,0),w),'actual native new material chain differs '+name);return n
 agecol=mix('local age species periderm complexion',young,old,age)
 markmap=node('real metric mark distribution','ShaderNodeVectorMath');need(markmap.operation=='MULTIPLY' and same(source(markmap,0),co,'Object'),'actual native fine real metric marks missing');vector(markmap,1,d['mark_aniso'])
 marks=node('physical lenticel or flake marks','ShaderNodeTexVoronoi');need(marks.voronoi_dimensions=='3D'and marks.feature==d['mark_feature']and same(source(marks,'Vector'),markmap),'actual species small lenticel/flaking metric mark type differs');scalar(marks,'Scale',d['mark_scale'])
 markcol=ramp('subtle sparse bark mark colors',d['mark_col'],d['mark_pos'],marks,'Distance');mw=mathop('age gradual fine mark contribution','MULTIPLY');need(same(source(mw,0),age),'fine mark native actual age absent');scalar(mw,1,d['mark_weight']);target=mix('tiny species specific bark marks',agecol,markcol,mw)
 strength1=mathop('age dependent resolved mottle','MULTIPLY');need(same(source(strength1,0),age),'actual age scale missing');scalar(strength1,1,d['blend_old']-d['blend_young']);wt=mathop('subtle resolved complexion contribution','ADD');scalar(wt,0,d['blend_young']);need(same(source(wt,1),strength1),'exact local age contribution differs')
 final=node('old bark and true new periderm complexion','ShaderNodeMixRGB');s=source(final,1);need(final.blend_type=='MIX' and [s.node.name,s.identifier]==q['actual_original_terminal_socket_sources']['color'] and s.node.label=='Groundward root bark tone'and same(source(final,2),target)and same(source(final,0),wt)and same(source(bs,'Base Color'),final,'Color'),'same original moist rooted bark remains actual active upstream source')
 bw=mathop('gradual age microrelief strength','MULTIPLY');scalar(bw,1,d['bump_strength']);need(same(source(bw,0),age),'native microrelief actual source age missing');bump=node('very shallow new cambial microrelief','ShaderNodeBump');scalar(bump,'Distance',d['bump_distance']);s=source(bump,'Normal');need([s.node.name,s.identifier]==q['actual_original_terminal_socket_sources']['normal'] and s.node.label==('Small flake edge'if slug.startswith('rho')else'Very shallow lenticel relief') and same(source(bump,'Strength'),bw)and same(source(bump,'Height'),noise,'Fac')and same(source(bs,'Normal'),bump,'Normal'),'actual prior native relief remains active exact source')
 rough=node('moderate species matte roughness','ShaderNodeMapRange');need(rough.clamp and same(source(rough,'Value'),noise,'Fac')and same(source(bs,'Roughness'),rough,'Result'),'actual limited variable bark surface roughness absent');scalar(rough,'From Min',0.);scalar(rough,'From Max',1.);scalar(rough,'To Min',d['rough'][0]);scalar(rough,'To Max',d['rough'][1]);need(abs(float(bs.inputs['Roughness'].default_value)-q['actual_original_terminal_socket_sources']['roughness'])<2e-6,'actual old native roughness default changed')
 return dict(actual_new_native_species_periderm_node_count=len(exact),actual_exact_original_native_material_nodes_defaults_and_nonterminal_links=prior,actual_original_maintained_terminal_source_links=q['actual_original_terminal_socket_sources'],actual_native_species_periderm_source_contract_sha256=hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest(),actual_new_species_true_metric_colour_relief_and_age_chain_verified=True,scope='Actual native material source readback only; no visual, photoreal, binary transfer or app acceptance claim.')
