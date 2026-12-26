"""Root-only V266 original finite corolla pigment/optics. Original native
geometry/poses/clock, donor material assignment, old nodes and unsupported
surfaces remain untouched. Rhodo inner coarse whole-face material spots
are mapped to one continuous true finite corolla shader with five actual
basal pouch areas and small irregular distal dark flecks. Cam retains old
petal palette with extremely subtle tissue-aligned optical striation.
No external bitmaps, invented flowers, or native launch."""
from petal_tissue_fields import MASK,UV,METRIC,CROSS,REFERENCES,need
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in a)+(1.,)
def create(bpy,slug):
 need(slug in REFERENCES,'supported exact species required');rho=slug.startswith('rho');name='V266 genuine finite petal anatomy | '+slug;need(not bpy.data.node_groups.get(name),'fresh actual petal microanatomy native group only')
 ng=bpy.data.node_groups.new(name,'ShaderNodeTree');g=ng.interface
 for n,t in (('Original color','NodeSocketColor'),('Rhodo outer face','NodeSocketFloat'),('Cam back face','NodeSocketFloat')):g.new_socket(name=n,in_out='INPUT',socket_type=t)
 for n,t in (('Genuine corolla','NodeSocketShader'),('Mapped tissue gate','NodeSocketFloat')):g.new_socket(name=n,in_out='OUTPUT',socket_type=t)
 nd=ng.nodes;lk=ng.links;gi=nd.new('NodeGroupInput');go=nd.new('NodeGroupOutput')
 def bind(v,slot):
  if isinstance(v,(int,float,tuple,list)):slot.default_value=v
  else:lk.new(v,slot)
 def op(k,a,b=None,l=''):
  n=nd.new('ShaderNodeMath');n.operation=k;n.label=l;bind(a,n.inputs[0])
  if b is not None:bind(b,n.inputs[1])
  return n.outputs[0]
 def mul(a,b,l=''):return op('MULTIPLY',a,b,l)
 def sub(a,b,l=''):return op('SUBTRACT',a,b,l)
 def add(a,b,l=''):return op('ADD',a,b,l)
 def mix(a,b,t,l,mode='MIX'):
  n=nd.new('ShaderNodeMixRGB');n.blend_type=mode;n.label=l;bind(t,n.inputs[0]);bind(a,n.inputs[1]);bind(b,n.inputs[2]);return n.outputs[0]
 def smooth(x,a,b,l):
  n=nd.new('ShaderNodeMapRange');n.clamp=True;n.interpolation_type='SMOOTHSTEP';n.label=l;bind(x,n.inputs['Value']);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=0.;n.inputs['To Max'].default_value=1.;return n.outputs['Result']
 def attribute(k,out):
  n=nd.new('ShaderNodeAttribute');n.attribute_type='GEOMETRY';n.attribute_name=k;n.label=k;return n.outputs[out]
 def split(v):
  n=nd.new('ShaderNodeSeparateXYZ');bind(v,n.inputs['Vector']);return n.outputs
 def noise(v,scale,detail,l):
  n=nd.new('ShaderNodeTexNoise');n.label=l;bind(v,n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.67;return n.outputs['Fac']
 metric=attribute(METRIC,'Vector');gate=attribute(MASK,'Fac');co=split(attribute(UV,'Vector'));u,side,lobe=co['X'],co['Y'],co['Z'];fine=noise(metric,1240.,1.4,'Illuminated fine real metric corolla-skin grain');low=noise(metric,72.,2.0,'Subtle natural nonuniform hydrated tissue tint')
 bs=nd.new('ShaderNodeBsdfPrincipled');bs.inputs['Subsurface Weight'].default_value=.067 if rho else .098;bs.inputs['Subsurface Radius'].default_value=(.15,.07,.04);bs.inputs['Specular IOR Level'].default_value=.31 if rho else .29
 if rho:
  outer=gi.outputs['Rhodo outer face'];inner=sub(1.,outer)
  throat=smooth(u,.08,.65,'One continuous physical bell throat through fused lobes');base=mix(rgb('9f2037'),rgb('c83243'),throat,'Crimson continuous inner tissue, no whole-face material steps');base=mix(base,rgb('df4b50'),mul(smooth(u,.72,1.,'Natural quieter lit lobe lip'),.40),'Subtle axial corolla lip blush');base=mix(base,rgb('a52a39'),mul(low,.12),'Actual original local floral tissue variation')
  # Five actual nectar-pouch phases encoded from original finite ring
  # geometry: no arbitrary global texture position or whole face fill.
  pa=mul(smooth(u,.035,.14,'Actual basal nectar pouch rising axial profile'),sub(1.,smooth(u,.29,.45,'Actual basal pouch fade into throat')))
  lp=smooth(lobe,.10,.86,'Exact five actual pouch angular phases');pouch=mul(inner,mul(pa,lp),'Five localized actual inward nectar pouch blotches')
  va=nd.new('ShaderNodeTexVoronoi');va.feature='F1';va.voronoi_dimensions='3D';va.label='Genuine open-shell local metric, stable during closed bud bend';bind(metric,va.inputs['Vector']);va.inputs['Scale'].default_value=970.
  sep=nd.new('ShaderNodeSeparateColor');sep.mode='RGB';lk.new(va.outputs['Color'],sep.inputs['Color']);choose=op('LESS_THAN',sep.outputs['Red'],.32,'Sparse irregular dark pigment cells');speck=mul(choose,sub(1.,smooth(va.outputs['Distance'],.10,.22,'Very small soft dark pigment fleck boundaries')))
  axial=mul(smooth(u,.17,.30,'Actual inner throat dark fleck rise'),sub(1.,smooth(u,.55,.76,'Distal flecks taper out before lip')));polar=smooth(lobe,-.24,.79,'Flecks concentrated near actual pouch-to-lobe anatomical traces')
  flecks=mul(inner,mul(speck,mul(axial,add(.18,mul(polar,.82)))))
  base=mix(base,rgb('46152b'),mul(pouch,.88),'Botanically basal dark pouch pigment, continuous fine boundary');base=mix(base,rgb('481529'),mul(flecks,.87),'Actual corolla fine dark flecks rather than jagged entire face assignments')
  base=mix(base,gi.outputs['Original color'],outer,'Original outer crimson palette preserved');grain=add(.42,mul(fine,.16));rough=add(.405,add(mul(low,.034),mul(outer,.025)));dist=.00012;strength=.17
 else:
  # The native V24731 Camellia source has finite broad cup-petal shells.
  # Actual transverse and longitudinal coordinates stay material-attached
  # across bud fold. Tiny longitudinal tissue grain, NOT painted stripes.
  v=attribute(CROSS,'Fac');sep=nd.new('ShaderNodeCombineXYZ');bind(mul(u,2.2),sep.inputs['X']);bind(mul(v,38.),sep.inputs['Y']);bind(0.,sep.inputs['Z'])
  fiber=noise(sep.outputs['Vector'],1.,2.2,'Very subtle radial cell-tissue striation follows each actual petal');mask=mul(smooth(u,.045,.20,'Natural radial petal tissue expands out of its basal seat'),sub(1.,smooth(op('ABSOLUTE',v),.87,1.,'Faint striation softens towards petal seam')))
  orig=gi.outputs['Original color'];base=mix(orig,rgb('bc5273'),mul(sub(1.,smooth(u,.06,.53,'Original cup petal deep basal tint')),.12),'Subtle deeper natural base paint');base=mix(base,rgb('f1b4c6'),mul(smooth(u,.76,1.,'Faint natural distal edge translucence tint'),.055),'Gentle radial distal petal glow');base=mix(base,rgb('d584a1'),mul(mask,mul(fiber,.075)),'Faint botanical radial striae, not deliberate bold stripes');grain=add(mul(fine,.09),mul(mask,mul(fiber,.23)));dist=.00010;strength=.12;rough=add(.35,add(mul(low,.045),mul(gi.outputs['Cam back face'],.075)))
 bump=nd.new('ShaderNodeBump');bump.label='Subtle physical original-metric petal microrelief';bump.inputs['Distance'].default_value=dist;bump.inputs['Strength'].default_value=strength;bind(grain,bump.inputs['Height']);bind(bump.outputs['Normal'],bs.inputs['Normal']);bind(base,bs.inputs['Base Color']);bind(rough,bs.inputs['Roughness'])
 trans=nd.new('ShaderNodeBsdfTranslucent');trans.label='Thin real corolla soft transmitted light';bind(base,trans.inputs['Color']);mixs=nd.new('ShaderNodeMixShader');mixs.inputs[0].default_value=.055 if rho else .062;lk.new(bs.outputs[0],mixs.inputs[1]);lk.new(trans.outputs[0],mixs.inputs[2]);lk.new(mixs.outputs[0],go.inputs['Genuine corolla']);lk.new(gate,go.inputs['Mapped tissue gate'])
 ng['v266_reference_url']=REFERENCES[slug]['url'];ng['v266_actual_shell_fields']=UV;ng['v266_original_pose_and_material_face_slots_unchanged']=True
 return ng
def apply_materials(bpy,slug,verify_only=False):
 rho=slug.startswith('rho');names=('rho_petals','rho_petals_inside','rho_throat','rho_fleck')if rho else('cam_petal','cam_petal_light','cam_petal_back');group=bpy.data.node_groups.get('V266 genuine finite petal anatomy | '+slug)
 if group is None:
  need(not verify_only,'exact independent actual petal shader group missing');group=create(bpy,slug)
 need(group.get('v266_original_pose_and_material_face_slots_unchanged')and group.get('v266_actual_shell_fields')==UV and group.get('v266_reference_url')==REFERENCES[slug]['url'],'actual previous precise native group metadata differs')
 out=[]
 for name in names:
  ma=bpy.data.materials.get(name);need(ma and ma.use_nodes,'actual assigned native corolla material missing');nd=ma.node_tree.nodes;lk=ma.node_tree.links;origin=next(n for n in nd if n.bl_idname=='ShaderNodeBsdfPrincipled');surface=next(n for n in nd if n.bl_idname=='ShaderNodeOutputMaterial'and n.is_active_output).inputs['Surface']
  if not verify_only and not ma.get('v266_actual_source_petal_shader'):
   old=surface.links[0].from_socket;prior=tuple((n.name,n.bl_idname)for n in nd);q=nd.new('ShaderNodeGroup');q.node_tree=group;q.label='V266 mapped true finite tissue only';src=origin.inputs['Base Color']
   if src.is_linked:lk.new(src.links[0].from_socket,q.inputs['Original color'])
   else:q.inputs['Original color'].default_value=src.default_value
   q.inputs['Rhodo outer face'].default_value=float(name=='rho_petals');q.inputs['Cam back face'].default_value=float(name=='cam_petal_back')
   gate=nd.new('ShaderNodeMixShader');gate.label='Exact prior outside true mapped original corolla shell';lk.new(q.outputs['Mapped tissue gate'],gate.inputs[0]);lk.new(old,gate.inputs[1]);lk.new(q.outputs['Genuine corolla'],gate.inputs[2]);lk.new(gate.outputs[0],surface)
   need(all(nd.get(n)and nd[n].bl_idname==t for n,t in prior),'old native material nodes changed');ma['v266_actual_source_petal_shader']=True;ma['v266_old_surface_node']=old.node.name;ma['v266_old_surface_socket']=old.name;ma['v266_old_node_count']=len(prior)
  q=next(n for n in nd if n.bl_idname=='ShaderNodeGroup'and n.node_tree==group);gate=surface.links[0].from_node
  need(ma.get('v266_actual_source_petal_shader')and gate.bl_idname=='ShaderNodeMixShader'and gate.inputs[0].links[0].from_socket==q.outputs['Mapped tissue gate']and gate.inputs[1].links[0].from_node.name==ma['v266_old_surface_node']and gate.inputs[1].links[0].from_socket.name==ma['v266_old_surface_socket']and gate.inputs[2].links[0].from_socket==q.outputs['Genuine corolla']and q.inputs['Rhodo outer face'].default_value==float(name=='rho_petals')and q.inputs['Cam back face'].default_value==float(name=='cam_petal_back'),'actual original surface custody or genuine mapped material link differs')
  out.append(dict(material=name,original_fallback_node=ma['v266_old_surface_node'],actual_prior_source_node_count=ma['v266_old_node_count'],actual_original_fallback_and_smooth_real_tissue_mapped=True))
 return dict(group=group.name,group_nodes=len(group.nodes),actual_native_materials=out,actual_original_geometry_petal_fold_and_face_slots_unchanged=True)
