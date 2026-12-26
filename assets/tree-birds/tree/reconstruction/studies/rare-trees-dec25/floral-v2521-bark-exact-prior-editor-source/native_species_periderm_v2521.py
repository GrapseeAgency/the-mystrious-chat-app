"""V252.1 additive age-local metric bark, same art as V252; stronger actual prior material/output/animation custody and readable native node graph arrangement.
V248 actual matched Cam f180 lower trunk was uniformly pale, smooth and
putty-like despite existing sub-pixel fine bark source. Preserve actual
whole-body geometry, rooted habitat, prior true chronology, prior material
nodes and source values. Add only subtle, spatially resolved warm gray-brown
periderm complexion and 0.4–1.1mm shallow microrelief after old shader.
No bark displacement, external photographs, painted banding, scene run,
existing source edit, or claim of improved native optical appearance.
"""
import math,json,hashlib
PREFIX='V252 | '
SPEC={
 'camellia-japonica':dict(material='cam_bark',coarse_scale=24.,coarse_aniso=(1.0,1.0,.65),young_col=('694f4c','97786a'),old_col=('5d5347','8f806e'),blend_young=.21,blend_old=.36,mark_scale=78.,mark_aniso=(1.,1.,3.3),mark_feature='F1',mark_pos=(.075,.22),mark_col=('554840','837467'),mark_weight=.11,bump_distance=.00042,bump_strength=.16,rough=(.70,.83)),
 'rhododendron-arboreum':dict(material='rho_bark',coarse_scale=21.,coarse_aniso=(1.0,1.0,.83),young_col=('685844','8f7b64'),old_col=('554236','897263'),blend_young=.20,blend_old=.39,mark_scale=36.,mark_aniso=(1.,1.,.73),mark_feature='DISTANCE_TO_EDGE',mark_pos=(.018,.105),mark_col=('4e4137','887460'),mark_weight=.18,bump_distance=.00105,bump_strength=.23,rough=(.77,.89)),
}
def need(x,m):
 if not x:raise RuntimeError(m)
def col(h):
 z=[int(h[i:i+2],16)/255. for i in (0,2,4)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in z)+(1.,)
def val(x):
 if x is None or isinstance(x,(str,bool,int,float)):return x
 try:return tuple(val(v)for v in x)
 except TypeError:return None

def native_previous_material_snapshot(mat):
 # Retain old actual named shader nodes and every old socket default,
 # prior material links and chronological unique properties. Ignore only
 # newly inserted V252 tagged nodes and the exact BSDF final socket links.
 # For independent equality, old predecessor link IDs are reattached to
 # a logical original list, not hidden from geometry or renderer.
 nt=mat.node_tree;old=[n for n in nt.nodes if not n.name.startswith(PREFIX)];body=[]
 for n in sorted(old,key=lambda x:x.name):
  prop={k:val(getattr(n,k))for k in ('operation','blend_type','interpolation_type','attribute_name','attribute_type','voronoi_dimensions','feature','clamp','noise_dimensions')if hasattr(n,k)}
  if hasattr(n,'color_ramp'):
   prop['color_ramp']=dict(elements=[(float(e.position),tuple(float(c)for c in e.color))for e in n.color_ramp.elements],interpolation=n.color_ramp.interpolation)
  ds=[(s.identifier,val(s.default_value))for s in n.inputs if hasattr(s,'default_value')];outputs=[(s.identifier,val(s.default_value))for s in n.outputs if hasattr(s,'default_value')];body.append(dict(name=n.name,label=n.label,type=n.bl_idname,source_properties=prop,source_input_socket_defaults=ds,source_original_output_socket_defaults=outputs,source_original_editor_location=tuple(n.location),source_original_editor_width=float(n.width),source_original_editor_hidden=bool(n.hide)))
 links=[]
 for l in nt.links:
  if l.from_node.name.startswith(PREFIX)or l.to_node.name.startswith(PREFIX):continue
  if l.to_node.name=='Principled BSDF' and l.to_socket.name in ('Base Color','Normal','Roughness'):continue
  links.append((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier))
 act=nt.animation_data.action if nt.animation_data else None;animation=[]
 if act:
  for f in sorted(act.fcurves,key=lambda q:(q.data_path,q.array_index)):
   animation.append(dict(source_path=f.data_path,source_index=f.array_index,source_extrapolation=f.extrapolation,source_key_points=[dict(co=tuple(k.co),left=tuple(k.handle_left),right=tuple(k.handle_right),interpolation=k.interpolation,hl=k.handle_left_type,hr=k.handle_right_type)for k in f.keyframe_points]))
 props={k:val(mat[k])for k in mat.keys()if not k.startswith('v252_')};native_data=[body,sorted(links),animation,props,act.name if act else None]
 return dict(original_nodes=len(old),original_nodes_and_nonterminal_links_sha256=hashlib.sha256(json.dumps(native_data,sort_keys=True,separators=(',',':')).encode()).hexdigest(),original_nonterminal_links=len(links),original_native_material_animation_channel_count=len(animation),original_native_animation_key_count=sum(len(q['source_key_points'])for q in animation),original_material_properties_sha256=hashlib.sha256(json.dumps(props,sort_keys=True,separators=(',',':')).encode()).hexdigest(),source_original_native_output_socket_defaults_also_fingerprinted=True,source_original_native_editor_layout_also_fingerprinted=True)

def linked(sock):
 need(sock.is_linked and len(sock.links)==1,'expected exact previous native shader socket')
 return sock.links[0].from_socket

def shape_weight(slug,elapsed,stem,global_age):
 d=SPEC[slug];t=max(0.,min(1.,elapsed/(72. if slug.startswith('cam') else 76.)));m=(t*t*(3.-2*t))*stem+global_age*(1-stem)
 return dict(source_local_periderm_age=m,source_new_coarse_color_weight=d['blend_young']+(d['blend_old']-d['blend_young'])*m,source_new_mark_weight=d['mark_weight']*m,source_new_microrelief_strength=d['bump_strength']*m)

def add_native_species_periderm(scene,slug):
 """Root-coordinated future source only. Actual prior full stock and object
 inventory must still be independently replayed; this function adds no
 geometry, actors, shape keys, materials, lighting or scene cameras."""
 d=SPEC[slug];core=scene.objects['Connected cambial wood | roots and scaffold'];ma=core.data.materials[0];need(core.type=='MESH' and ma.name==d['material'],'exact active living species bark material required')
 nt=ma.node_tree;nd=nt.nodes;lk=nt.links;bs=nd['Principled BSDF'];need(not any(n.name.startswith(PREFIX)for n in nd),'new material candidate must be additive and distinct')
 old_base=linked(bs.inputs['Base Color']);old_normal=linked(bs.inputs['Normal']);need(not bs.inputs['Roughness'].is_linked,'exact originally constant bark material roughness required')
 need(old_base.node.label=='Groundward root bark tone' and old_normal.node.label==('Small flake edge'if slug.startswith('rho')else'Very shallow lenticel relief'),'exact previous real bark chain missing')
 previous=native_previous_material_snapshot(ma);old_links=dict(color=(old_base.node.name,old_base.identifier),normal=(old_normal.node.name,old_normal.identifier),roughness=float(bs.inputs['Roughness'].default_value));created=[]
 # Deliberately keep all previous artwork nodes where they are. New editable
 # look-dev graph gets its own labeled spatial chain outside old source.
 # Layout only affects artist usability, not shaders or native art pixels.
 origin_x=max(float(n.location.x)+float(n.width)for n in nd)+480.;origin_y=max(float(n.location.y)for n in nd)+220.
 layout={
 'local periderm age since actual tissue reach':(0,0),'existing true root geometry mask':(0,-1),'actual living stem age portion':(1,0),'actual root tissue maturity portion':(1,-1),'continuous existing tissue age blend':(2,0),
 'metric object bark coordinates':(0,-3),'periderm mottle anisotropic metres':(1,-3),'resolved low contrast periderm mottle':(2,-3),'true species young stem complexion':(3,-2),'true species aged bark complexion':(3,-3),'local age species periderm complexion':(4,-2),
 'real metric mark distribution':(1,-6),'physical lenticel or flake marks':(2,-6),'subtle sparse bark mark colors':(3,-6),'age gradual fine mark contribution':(3,-7),'tiny species specific bark marks':(5,-4),
 'age dependent resolved mottle':(3,0),'subtle resolved complexion contribution':(4,0),'old bark and true new periderm complexion':(6,0),
 'gradual age microrelief strength':(3,-9),'very shallow new cambial microrelief':(5,-9),'moderate species matte roughness':(5,-11)}
 def node(kind,name):
  n=nd.new(kind);n.name=PREFIX+name;n.label=PREFIX+name;need(n.name==PREFIX+name and len(n.label.encode('utf8'))<64 and name in layout,'exact new shader label identity');rx,ry=layout[name];n.location=(origin_x+260.*rx,origin_y+215.*ry);n.width=210.;created.append(n.name);return n
 def set_or_link(x,s):
  if isinstance(x,(int,float)):s.default_value=x
  else:lk.new(x,s)
 def mathnode(op,a,b,name):
  n=node('ShaderNodeMath',name);n.operation=op;set_or_link(a,n.inputs[0]);set_or_link(b,n.inputs[1]);return n.outputs[0]
 def mix(a,b,w,name):
  n=node('ShaderNodeMixRGB',name);n.blend_type='MIX';set_or_link(w,n.inputs[0]);lk.new(a,n.inputs[1]);lk.new(b,n.inputs[2]);return n.outputs['Color']
 def ramp(src,hues,pos,name):
  n=node('ShaderNodeValToRGB',name)
  for e,h,x in zip(n.color_ramp.elements,hues,pos):e.position=x;e.color=col(h)
  lk.new(src,n.inputs[0]);return n.outputs['Color']
 def mapped(co,anis,name):
  n=node('ShaderNodeVectorMath',name);n.operation='MULTIPLY';n.inputs[1].default_value=anis;lk.new(co,n.inputs[0]);return n.outputs[0]
 def one_label(label):
  q=[n for n in nd if n.label==label];need(len(q)==1,'exact old species material chronological/mask proof missing '+label);return q[0]
 recent=one_label('Gradual local branch tissue maturation').outputs['Result'];stem=one_label('Actual root exclusion; preexisting moisture retained').outputs['Fac'];age=nd['V22 cambial tissue maturity'].outputs[0]
 older=mathnode('SUBTRACT',1.,recent,'local periderm age since actual tissue reach');stempart=mathnode('MULTIPLY',older,stem,'actual living stem age portion');rootmask=mathnode('SUBTRACT',1.,stem,'existing true root geometry mask');rootpart=mathnode('MULTIPLY',rootmask,age,'actual root tissue maturity portion');m=mathnode('ADD',stempart,rootpart,'continuous existing tissue age blend')
 co=node('ShaderNodeTexCoord','metric object bark coordinates').outputs['Object']
 n=node('ShaderNodeTexNoise','resolved low contrast periderm mottle');n.inputs['Scale'].default_value=d['coarse_scale'];n.inputs['Detail'].default_value=2.;n.inputs['Roughness'].default_value=.56;lk.new(mapped(co,d['coarse_aniso'],'periderm mottle anisotropic metres'),n.inputs['Vector'])
 young=ramp(n.outputs['Fac'],d['young_col'],(.22,.78),'true species young stem complexion');old=ramp(n.outputs['Fac'],d['old_col'],(.23,.77),'true species aged bark complexion');mottled=mix(young,old,m,'local age species periderm complexion')
 mark=node('ShaderNodeTexVoronoi','physical lenticel or flake marks');mark.voronoi_dimensions='3D';mark.feature=d['mark_feature'];mark.inputs['Scale'].default_value=d['mark_scale'];lk.new(mapped(co,d['mark_aniso'],'real metric mark distribution'),mark.inputs['Vector']);marks=ramp(mark.outputs['Distance'],d['mark_col'],d['mark_pos'],'subtle sparse bark mark colors')
 a=mathnode('MULTIPLY',m,d['mark_weight'],'age gradual fine mark contribution');mottled=mix(mottled,marks,a,'tiny species specific bark marks')
 strength=mathnode('ADD',d['blend_young'],mathnode('MULTIPLY',m,d['blend_old']-d['blend_young'],'age dependent resolved mottle'),'subtle resolved complexion contribution')
 final=mix(old_base,mottled,strength,'old bark and true new periderm complexion');lk.new(final,bs.inputs['Base Color'])
 # The old exact actual bark normal chain remains the input to a new subtle
 # real-scale relief, scaled only by existing physical root/stem age.
 bump=node('ShaderNodeBump','very shallow new cambial microrelief');bump.inputs['Distance'].default_value=d['bump_distance'];lk.new(mathnode('MULTIPLY',m,d['bump_strength'],'gradual age microrelief strength'),bump.inputs['Strength']);lk.new(n.outputs['Fac'],bump.inputs['Height']);lk.new(old_normal,bump.inputs['Normal']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
 rough=node('ShaderNodeMapRange','moderate species matte roughness');rough.clamp=True;rough.inputs['From Min'].default_value=0.;rough.inputs['From Max'].default_value=1.;rough.inputs['To Min'].default_value=d['rough'][0];rough.inputs['To Max'].default_value=d['rough'][1];lk.new(n.outputs['Fac'],rough.inputs['Value']);lk.new(rough.outputs['Result'],bs.inputs['Roughness'])
 need(native_previous_material_snapshot(ma)==previous and linked(bs.inputs['Base Color']).node==final.node and linked(bs.inputs['Normal']).node==bump and linked(bs.inputs['Roughness']).node==rough,'previous exact material topology/defaults changed outside explicitly added output chain')
 contract=dict(species=slug,actual_prior_exact_native_material_snapshot=previous,actual_material_saved_source_frame=int(scene.frame_current),actual_material_saved_source_subframe=float(scene.frame_subframe),actual_original_terminal_socket_sources=old_links,new_true_native_shader_nodes=sorted(created),actual_new_native_editor_node_locations={n:tuple(nd[n].location)for n in sorted(created)},source_model=SPEC[slug],old_original_material_nodes_and_nonterminal_links_unchanged=True,old_scene_geometry_and_original_chronology_not_modified=True,scope='Additive native editable material source, requires independent native readback and matched optical confirmation; not rendered or approved.')
 # Exact canonical scalar metadata, not unsupported nested RNA dict.
 ma['v252_periderm_source_contract_json']=json.dumps(contract,sort_keys=True,separators=(',',':'));return contract
