"""Add local breakdown to the edges of the Maple's already-landed, weathered leaves."""
from pathlib import Path
import bpy,sys,json,hashlib
D=bpy.data
BASE='d206151efa2dda24c0ddd7b582854d541d3d1a5ede8923d30545058c9d2fb77f'
BASE_GIT='18914ea390547a47f5ae7d3aac9d245eca25bcee'
PARENT='f2f81faea8b959cba54d63a1c2e81107a5a75a88'
SCENE='Maple | Between the Lobes'
NS='Maple | Where Years Settle · '
LITTER='Windrows | a winter on the lawn'
LIVING='Maple | At the Leaf Seat · Lamina at the vascular fan'
DRY_STALK='Windrows | faded petiole'
GROUP='Maple | Staying with the Moss · Same autumn, weathered in plac'
PALETTE='21 | In the litter · nineteen folded fans'
AMPLITUDE=.97
def H(q):return hashlib.file_digest(Path(q).open('rb'),'sha256').hexdigest()
def ED(g):return sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links)
def HG(l):return hashlib.sha256(json.dumps(l,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def edit(survey):
 assert H(D.filepath)==BASE
 x=json.loads(Path(survey).read_text());assert x['parent_sha256']==BASE
 live=D.materials[LIVING];mat=D.materials[LITTER];M=mat.node_tree;N=M.nodes;old=ED(M)
 assert len(D.collections[PALETTE].objects)==19 and all(LITTER in {d.name for d in o.data.materials if d}for o in D.collections[PALETTE].objects)
 assert not any(o.name.startswith(NS)for o in N)and not any(o.name.startswith(NS)for o in live.node_tree.nodes)
 g=D.node_groups[GROUP];point=g.nodes['Remember the arrival day']
 assert point.domain=='POINT'and point.inputs['Name'].default_value=='windrow_days' and point.inputs['Value'].links[0].from_node.name=='Days on the grass'
 assert g.nodes['A leaf remains after the tree moves on'].inputs['Selection'].links[0].from_node.name=='Resting on the leaves'
 def new(t,l,u,v):
  z=N.new(t);z.name=z.label=NS+l;z.location=(u,v);return z
 def put(z,k,a):
  if hasattr(a,'node'):M.links.new(a,z.inputs[k])
  else:z.inputs[k].default_value=a
 def math(t,l,u,v,a,b):
  z=new('ShaderNodeMath',l,u,v);z.operation=t;put(z,0,a);put(z,1,b);return z.outputs[0]
 def span(l,u,v,a,lo,hi,start=0.,end=1.):
  z=new('ShaderNodeMapRange',l,u,v);z.interpolation_type='SMOOTHERSTEP';z.clamp=True
  for i,k in enumerate((a,lo,hi,start,end)):put(z,i,k)
  return z.outputs[0]
 guard=N['windrow_days'];assert guard.attribute_name=='windrow_days'and guard.attribute_type=='INSTANCER'
 assert N['wr_shelter'].attribute_type=='INSTANCER'
 day=guard.outputs['Fac'];effective=N['Frost and rain'].outputs[0]
 geo=N['Lobe coordinates'];assert geo.inputs['Vector'].links[0].from_node.name=='sv_bands'
 age0=span('Newly fallen paper is exact',-1880,-17390,day,8.8,24.)
 age1=span('Continue the inherited exposure clock',-1880,-17730,effective,11.5,32.)
 age=math('MULTIPLY','Aged after its own landing',-1630,-17460,age0,age1)
 assert N['Drying in winter'].type=='VALUE'
 annual=span('Only under the original dormant drying',-1640,-17140,N['Drying in winter'].outputs[0],.45,.90)
 age=math('MULTIPLY','Keep old remnants exact in summer',-1400,-17520,age,annual)

 rim=span('Ragged margins before the interior',-1880,-18090,geo.outputs['Y'],.55,.94)
 tissue=span('Only the actual lamina',-1880,-18450,geo.outputs['Z'],.34,.91)
 seam=span('Preserve the major rib and sinus',-1880,-18800,N['Away from the seam'].outputs[0],.18,.72)
 branch=span('Even the secondary ribs remain legible',-1880,-19140,N['Tissue beside each rib'].outputs[0],.23,.81,1.,.07)
 den=math('MULTIPLY','Thin margin on the real blade',-1630,-18170,rim,tissue)
 rib=math('MULTIPLY','Paper still follows its vein',-1630,-18830,seam,branch)
 geometry=math('MULTIPLY','Keep the original leaf structure',-1390,-18390,den,rib)
 uv=N['Unchanging rest tissue coordinates'];assert uv.attribute_name=='bladeRestFan'
 n=new('ShaderNodeTexNoise','Stable fray in the old leaf coordinates',-1880,-19510)
 n.noise_dimensions='3D';put(n,'Vector',uv.outputs['Vector']);put(n,'Scale',12.7);put(n,'Detail',2.);put(n,'Roughness',.64);put(n,'Distortion',.21)
 O=N['Object Info.001'];j=span('Different leaves do not fray in step',-1880,-19880,O.outputs['Random'],0.,1.,-.121,.121)
 t=math('ADD','A few stable irregular openings',-1600,-19640,n.outputs['Fac'],j)
 hole=span('Weathering reaches some margins first',-1360,-19640,t,.421,.662)
 f=math('MULTIPLY','Only small porous areas',-1130,-18560,geometry,hole)
 u=math('MULTIPLY','Only after the inherited drying stage',-890,-18360,age,f)
 k=math('MULTIPLY','Do not remove any whole leaf',-665,-18360,u,AMPLITUDE)
 surf=N['Material Output'].inputs['Surface'];src=surf.links[0].from_socket
 assert src.node.name=='Mix Shader'and len(surf.links)==1
 z=new('ShaderNodeBsdfTransparent','Moss visible through the weathered edge',-660,-18720)
 blend=new('ShaderNodeMixShader','Existing blade or a small opening',-408,-18380)
 put(blend,0,k);put(blend,1,src);put(blend,2,z.outputs[0]);M.links.new(blend.outputs[0],surf)
 links=[w for w in ED(M)if not w[0].startswith(NS)and not w[2].startswith(NS)]
 edge=(src.node.name,src.identifier,surf.node.name,surf.identifier);links.append(edge);assert sorted(links)==old
 R=dict(parent_commit=PARENT,parent_sha256=BASE,parent_git_blob=BASE_GIT,current_live_material_unchanged=LIVING,current_dry_stalk_unchanged=DRY_STALK,active_material=LITTER,old_surface_reconnected_for_audit=list(edge),
   previous_shader_sha256=HG(old),new_nodes=[o.name for o in N if o.name.startswith(NS)],registered_old_litter_group=g.name,original_ground_selection='Resting on the leaves',
   original_windrow_clock='windrow_days',preserved_transforms='original exact landing, post-release maps, worn footprint and branch geometry',
   local_edge_weight=dict(landed_age_transition=[8.8,24.],existing_moisture_clock=[11.5,32.],rim_coordinate=[.55,.94],inherited_dry_clock_range=[.45,.90],maximum_opacity_loss=AMPLITUDE),
   scope='Render-only patchy late margin breakdown on the previously animated, already-fallen leaves. The original dormant drying clock also bypasses residual litter outside its winter phase. This preserves the original physical meshes and uses an artistic porosity mask, not a modeled decay rate or applied ecological prediction.')
 print('SETTLED EDGE IN MEMORY',len(R['new_nodes']),edge,flush=True)
 return R
if __name__=='__main__':
 survey,dest,receipt=map(Path,sys.argv[sys.argv.index('--')+1:])
 assert not dest.exists() and not receipt.exists()
 T=edit(survey);D.texts.new(NS+'Native porosity ledger').from_string(json.dumps(T,indent=2,ensure_ascii=False))
 D.texts.new(NS+'Author code').from_string(Path(__file__).read_text())
 bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
 bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True)
 with receipt.open('x')as f:json.dump(T,f,indent=2,ensure_ascii=False);f.write('\n')
 print('SAVED NATIVE SETTLED EDGE',dest.stat().st_size,flush=True)
