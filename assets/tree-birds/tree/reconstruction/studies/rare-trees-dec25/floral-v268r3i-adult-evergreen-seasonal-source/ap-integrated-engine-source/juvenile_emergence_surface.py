"""True welded branch-emergence periderm field for both evergreen species.
Source atlas only: actual mixed parent-child zipper faces and real child
ring stations. No shell/centerline/taper geometry or lifespan edits.
"""
import math
from plant_graph import smooth
def emergence_fields(skin):
 desc=skin.descriptors;weight=[0.]*len(desc);birth=[0.]*len(desc)
 stem=[0.]*len(desc);seed=set();branch_axes=set()
 # Map actual existing child ring IDs, with shorter transition near its
 # measured collar; roots and main trunk alone receive no juvenile stamp.
 for j,(i,k,a) in enumerate(desc):
  axis=skin.axes[i]
  if axis.kind!='wood' or i not in skin.holes:continue
  branch_axes.add(i);p=skin.plans[i];u=p['us'][k];start=skin.start[i]
  birth[j]=float(axis.birth)
  reach=min(.22,max(.06,(1-start)*.23))
  weight[j]=1-smooth((u-start)/reach)
  stem[j]=.28+.72*smooth((u-start)/max(.02,1-start))
 for f,fi in zip(skin.faces,skin.face_axis):
  if fi not in branch_axes:continue
  ids={desc[j][0]for j in f}
  if len(ids)<2:continue
  axis=skin.axes[fi];assert ids=={fi,axis.parent}
  for j in f:
   if desc[j][0]==fi:weight[j]=1.;birth[j]=axis.birth
   else:
    # Real parent interface stays visually continuous; subtle weaker tone.
    if weight[j]<.55:weight[j]=.55;birth[j]=axis.birth
   seed.add(j)
 assert all(0<=w<=1 for w in weight)
 assert all(weight[j]==0 and stem[j]==0 for j,d in enumerate(desc)if skin.axes[d[0]].kind=='root')
 return weight,birth,stem,{'actual_welded_branch_axes':len(branch_axes),'actual_mixed_zipper_vertices':len(seed),'actual_emergence_weight_vertices':sum(w>0 for w in weight),'actual_distal_tissue_vertices':sum(w>0 for w in stem)}

def refine_juvenile_emergence(materials,M,color,rho):
 name='rho_bark' if rho else 'cam_bark';ma=materials[M[name]];n=ma.node_tree.nodes;l=ma.node_tree.links;bs=n.get('Principled BSDF')
 def node(t,label):a=n.new(t);a.label=label;return a
 def put(a,k,v):
  if isinstance(v,(float,int,tuple)):a.inputs[k].default_value=v
  else:l.new(v,a.inputs[k])
 def calc(op,x,y,label):
  a=node('ShaderNodeMath',label);a.operation=op;put(a,0,x);put(a,1,y);return a.outputs[0]
 def span(x,A,B,C,D,label):
  a=node('ShaderNodeMapRange',label);a.clamp=True
  for k,v in (('From Min',A),('From Max',B),('To Min',C),('To Max',D)):a.inputs[k].default_value=v
  l.new(x,a.inputs['Value']);return a.outputs['Result']
 def mix(x,y,f,label):
  a=node('ShaderNodeMixRGB',label);put(a,0,f);put(a,1,x);put(a,2,y);return a.outputs[0]
 def attr(k):
  a=node('ShaderNodeAttribute',k);a.attribute_name=k;return a.outputs['Fac']
 def inp(k):return bs.inputs[k].links[0].from_socket if bs.inputs[k].is_linked else tuple(bs.inputs[k].default_value) if k=='Base Color' else bs.inputs[k].default_value
 # Original existing native frame input applies equally to child and
 # parent tissue, with explicit birth fade to avoid painting future buds.
 frame=n.get('V268R native biological scene time').outputs[0]
 age=calc('SUBTRACT',frame,attr('juvenile_branch_birth'),'Actual original age of branch junction')
 tissue=calc('SUBTRACT',frame,attr('living_tissue_birth'),'Actual ring-local age')
 collar=attr('juvenile_emerging_collar');distal=attr('juvenile_distal_tissue')
 fresh=calc('MULTIPLY',span(age,0.,12.,0.,1.,'New branch visibly emerges'),span(age,38.,125.,1.,0.,'Transition merges gradually with established bark'),'Only actual young branch transition')
 juvenile=calc('MULTIPLY',span(tissue,0.,9.,0.,1.,'Fresh newly exposed tissue'),span(tissue,24.,105.,1.,0.,'Established periderm replaces living tip tissue'),'Actual ring-local youth')
 q=node('ShaderNodeTexCoord','Metric skin complexion').outputs['Object']
 tex=node('ShaderNodeTexNoise','Subtle uneven new periderm');tex.inputs['Scale'].default_value=225 if rho else 290;tex.inputs['Detail'].default_value=2.1;l.new(q,tex.inputs['Vector'])
 grain=span(tex.outputs['Fac'],.18,.83,.60,1.,'Irregular faint organic complexion')
 collarweight=calc('MULTIPLY',collar,calc('MULTIPLY',fresh,grain,'Live actual emergence transition'),'Physical zipper region only')
 tipweight=calc('MULTIPLY',distal,calc('MULTIPLY',juvenile,fresh,'Actual juvenile distal tissue'),'Only original young branch ring region')
 # Camellia young shoots are glabrous purplish gray-brown, Rhodo current
 # shoots olive/fawn with older gray-brown bark, not generic lime green.
 col=mix(inp('Base Color'),color('817951' if rho else '99786b'),calc('MULTIPLY',collarweight,.19,'Subtle developing collar tone'),'Quiet young living collar transition')
 col=mix(col,color('82936a' if rho else '897c60'),calc('MULTIPLY',tipweight,.24,'Fine original distal living shoot tone'),'Young green-fawn or purplish periderm')
 l.new(col,bs.inputs['Base Color'])
 rough=calc('SUBTRACT',inp('Roughness'),calc('MULTIPLY',calc('MAXIMUM',collarweight,tipweight,'Actual living juvenile periderm'),.065 if rho else .075,'Quiet satin new tissue'),'Existing matte bark with soft new shoot finish')
 l.new(rough,bs.inputs['Roughness'])
 ma['juvenile_welded_emergence_surface']='Original mixed zipper/child ring fields, local birth age; no geometry or clock modification'
