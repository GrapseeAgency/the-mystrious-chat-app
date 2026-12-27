"""Camellia japonica smooth living periderm and real welded-collar tissue.
Flora of China/International Camellia Register: glabrous purplish-brown
current shoots; gray-brown older wood, small older flakes expose smooth bark.
No geometry overlays, no displacement, no additional native objects.
Art-calibrated millimetric details, not measured microscopic claims."""
import math,heapq
def camellia_collar_fields(skin):
 """Actual source atlas field, no age-shape evaluation. A branch collar
 seed exists only on a real mixed-axis zipper face. Smooth metric falloff
 uses existing adult raw vertex coordinates over its parent/child edges.
 Roots and unrelated axes are never painted. Field does not move vertices."""
 assert not skin.rho
 desc=skin.descriptors;faces=skin.faces;axes=skin.axes
 adj=[set()for _ in desc];seeds={}
 for f,fi in zip(faces,skin.face_axis):
  ids={desc[i][0]for i in f}
  if len(ids)>1 and axes[fi].kind=='wood':
   assert axes[fi].parent>=0 and ids=={fi,axes[fi].parent}
   seeds.setdefault(fi,set()).update(f)
  for i,j in zip(f,f[1:]+f[:1]):
   if axes[desc[i][0]].kind=='root' or axes[desc[j][0]].kind=='root':continue
   adj[i].add(j);adj[j].add(i)
 assert set(seeds)=={i for i in skin.holes if axes[i].kind=='wood'}
 position={};metric_edge={};weight=[0.]*len(desc)
 def point(i):
  if i not in position:position[i]=skin.adult_point(desc[i])
  return position[i]
 def length(i,j):
  key=(min(i,j),max(i,j))
  if key not in metric_edge:metric_edge[key]=math.dist(point(i),point(j))
  return metric_edge[key]
 counts={}
 for axis,initial in sorted(seeds.items()):
  # A short local collar shoulder disappears into actual parent/child wood,
  # not a uniform colored ring or a fake bark seam.
  parent=axes[axis].parent;allowed={axis,parent}
  reach=max(.003,min(.045,axes[axis].radii[0]*2.1))
  queue=[(0.,i)for i in initial];heapq.heapify(queue);dist={i:0. for i in initial}
  while queue:
   d,i=heapq.heappop(queue)
   if d!=dist[i]:continue
   t=max(0.,min(1.,d/reach));w=1-t*t*(3-2*t);weight[i]=max(weight[i],w)
   for j in adj[i]:
    if desc[j][0]not in allowed:continue
    dd=d+length(i,j)
    if dd<reach and dd<dist.get(j,math.inf):dist[j]=dd;heapq.heappush(queue,(dd,j))
  counts[axis]=(len(initial),len(dist),reach)
 # Actual immutable source axis orientation at each retained ring station.
 # It guides subtle longitudinal texture and softens at existing collar
 # bridges; no assumption that a slanted branch is globally vertical.
 tangent_cache={};tangents=[]
 for i,k,j in desc:
  key=(i,k)
  if key not in tangent_cache:tangent_cache[key]=tuple(skin.paths[i].at(skin.plans[i]['us'][k])[1])
  tangents.append(tangent_cache[key])
 assert all(0<=w<=1 for w in weight)
 assert all(weight[i]==0 for i,d in enumerate(desc)if axes[d[0]].kind=='root')
 assert all(weight[i]==1. for q in seeds.values()for i in q)
 assert all(abs(math.sqrt(sum(v*v for v in t))-1.)<1e-7 for t in tangents)
 return weight,tangents,counts

def refine_camellia_wood_surface(materials,M,color):
 def context(name):
  ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  def node(t,label):
   n=nd.new(t);n.label=label;return n
  def put(n,k,v):
   if isinstance(v,(int,float,tuple)):n.inputs[k].default_value=v
   else:lk.new(v,n.inputs[k])
  def mathnode(op,x,y,label):
   n=node('ShaderNodeMath',label);n.operation=op;put(n,0,x);put(n,1,y);return n.outputs[0]
  def span(x,a,b,c,d,label):
   n=node('ShaderNodeMapRange',label);n.clamp=True;n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;lk.new(x,n.inputs['Value']);return n.outputs['Result']
  def rgb(h,label):
   n=node('ShaderNodeRGB',label);n.outputs[0].default_value=color(h);return n.outputs[0]
  def mix(x,y,f,label):
   n=node('ShaderNodeMixRGB',label);put(n,0,f);put(n,1,x);put(n,2,y);return n.outputs[0]
  def ramp(x,lo,hi,a,b,label):
   n=node('ShaderNodeValToRGB',label);n.color_ramp.elements[0].position=a;n.color_ramp.elements[0].color=color(lo);n.color_ramp.elements[1].position=b;n.color_ramp.elements[1].color=color(hi);lk.new(x,n.inputs[0]);return n.outputs['Color']
  def noise(q,s,d,label):
   n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=.58;lk.new(q,n.inputs['Vector']);return n.outputs['Fac']
  def vector(op,x,y,label):
   n=node('ShaderNodeVectorMath',label);n.operation=op;put(n,0,x)
   if op=='SCALE':put(n,'Scale',y)
   elif y is not None:put(n,1,y)
   return n.outputs['Value']if op=='DOT_PRODUCT'else n.outputs['Vector']
  def bump(q,s,d,label,previous=None,invert=False):
   n=node('ShaderNodeBump',label);put(n,'Strength',s);n.inputs['Distance'].default_value=d;n.invert=invert;lk.new(q,n.inputs['Height'])
   if previous is not None:lk.new(previous,n.inputs['Normal'])
   return n.outputs['Normal']
  def prior(socket):return bs.inputs[socket].links[0].from_socket if bs.inputs[socket].is_linked else None
  def attr(name,kind):
   n=node('ShaderNodeAttribute',name);n.attribute_name=name;return n.outputs[kind]
  def mul(x,y,label):return mathnode('MULTIPLY',x,y,label)
  def sub(x,y,label):return mathnode('SUBTRACT',x,y,label)
  def coord():return node('ShaderNodeTexCoord','Real local metric bark coordinates').outputs['Object']
  def lenticels(q,scale,label):
   n=node('ShaderNodeTexVoronoi',label);n.voronoi_dimensions='3D';n.feature='F1';n.inputs['Scale'].default_value=scale;lk.new(q,n.inputs['Vector'])
   d=span(n.outputs['Distance'],.035,.13,1.,0.,'Small understated lenticel spots')
   sparse=span(noise(q,81,2.,'Uneven lenticel occurrence'),.56,.80,0.,1.,'Sparse natural occurrence')
   return mul(d,sparse,'Unobtrusive irregular short lenticels')
  return locals()
 # Core: original 116-axis closed welded Camellia wood and real tapered
 # junctions remain untouched. Material reads their actual collar field.
 c=context('cam_bark');nd=c['nd'];lk=c['lk'];bs=c['bs'];q=c['coord']()
 collar=c['attr']('cam_collar_tissue','Fac');axis=c['vector']('NORMALIZE',c['attr']('cam_bark_axis_tangent','Vector'),None,'Actual local axis grain orientation')
 birth=c['attr']('living_tissue_birth','Fac');frame=nd.get('V268R native biological scene time').outputs[0]
 age=c['sub'](frame,birth,'Real tissue-local age')
 older=c['mul'](c['span'](age,15.,132.,0.,1.,'Gradual local periderm maturity'),c['span'](frame,45.,285.,0.,1.,'Native growth age'),'Actual local and whole-stem maturity')
 young=c['sub'](1.,older,'Living young tissue')
 along=c['vector']('SCALE',axis,c['vector']('DOT_PRODUCT',q,axis,'Axial metric distance'),'Actual stem-axis component')
 radial=c['vector']('SUBTRACT',q,along,'Transverse metric coordinates')
 directional=c['vector']('ADD',radial,c['vector']('SCALE',along,.38,'Faint longitudinal grain'),'Branch-aligned fine grain')
 # Suppress directional contrast across actual living welded collars,
 # not a painted dark outline around parent tissue.
 qgrain=c['vector']('ADD',c['vector']('SCALE',directional,c['sub'](1.,collar,'Continuous non-collar tissue'),'Axis aligned away from collar'),c['vector']('SCALE',q,collar,'Quiet isotropic collar surface'),'Natural transition across welded junction')
 mottle=c['noise'](q,48,2.,'Subtle irregular gray-brown stem complexion')
 youngcol=c['ramp'](mottle,'65524f','94796c',.18,.84,'Living purplish-gray current-shoot periderm')
 mature=c['ramp'](mottle,'736a61','a8a194',.20,.82,'Older pale gray smooth bark')
 col=c['mix'](youngcol,mature,older,'Local living gray-brown stem development')
 # Real collar tissue has a subtly warmer living complexion, at only
 # small weight and age dependent; existing shoulder/taper supplies shape.
 col=c['mix'](col,c['rgb']('887368','Subtle living collar tissue'),c['mul'](c['mul'](collar,young,'Young actual collar'),.11,'Very subtle collar transition'),'Quiet living collar surface, no black seam')
 grain=c['noise'](qgrain,350,2.,'Fine scale smooth bark micrograin')
 col=c['mix'](col,c['ramp'](grain,'81746a','a29a8c',.21,.80,'Small gray-brown surface variation'),.13,'Fine skin color texture')
 # Small understated lenticels aligned across local bark, not generic deep
 # cracks. The physical older bark plates already exist on real source shell.
 lq=c['vector']('ADD',radial,c['vector']('SCALE',along,3.1,'Short transverse lenticel coordinate'),'Real branch-relative lenticel scale')
 lent=c['lenticels'](lq,235,'Small irregular bark lenticels')
 col=c['mix'](col,c['rgb']('685b50','Muted tiny lenticel tone'),c['mul'](lent,.26,'Unobtrusive lenticels'),'Natural fine short marks')
 old=c['prior']('Base Color')
 if old is not None:col=c['mix'](col,old,.20,'Retain subtle existing biological material context')
 sep=c['node']('ShaderNodeSeparateXYZ','Actual low stem moisture');lk.new(q,sep.inputs[0])
 col=c['mix'](col,c['rgb']('51453b','Damp lower stem'),c['mul'](c['span'](sep.outputs['Z'],0.,.13,1.,0.,'Actual groundward dampness'),.18,'Subdued grade tone'),'Natural base transition')
 lk.new(col,bs.inputs['Base Color'])
 rough=c['span'](older,0.,1.,.61,.80,'Matte but living smooth bark')
 rough=c['sub'](rough,c['mul'](c['mul'](collar,young,'Real soft young collar'),.045,'Small collar roughness change'),'No shiny plastic collar rings')
 lk.new(rough,bs.inputs['Roughness']);bs.inputs['Specular IOR Level'].default_value=.27
 # Replace original broad rough relief with actual smooth Camellia scale;
 # retained real flake shell geometry still creates visible irregularity.
 normal=c['bump'](grain,.19,.00014,'Fine shallow living bark microrelief')
 normal=c['bump'](lent,.22,.000095,'Tiny shallow lenticel relief',normal,True);lk.new(normal,bs.inputs['Normal'])
 ma=c['ma'];ma['cam_native_collar_tissue_surface']='Actual welded branch local collar field, age-dependent subtle living tone; geometry preserved'
 # Glabrous gray/purplish-brown visible distal stems and leafy branchlets.
 # Object coordinates in metres, no hairs, no rough bark on new shoots.
 for name,low,high in (('cam_twig_brown','735c56','a08a7a'),('twig_cam','77695b','a09879')):
  c=context(name);bs=c['bs'];lk=c['lk'];q=c['coord']()
  grain=c['noise'](q,280,2.,'Fine glabrous branchlet complexion')
  col=c['ramp'](grain,low,high,.20,.82,'Gray-brown and purplish-brown young periderm')
  lent=c['lenticels'](q,340,'Sparse fine branchlet marks')
  col=c['mix'](col,c['rgb']('69594c','Subtle tiny branchlet spots'),c['mul'](lent,.19,'Very low contrast spots'),'Glabrous living twig surface')
  lk.new(col,bs.inputs['Base Color']);lk.new(c['span'](grain,.18,.82,.53,.68,'Satin young branchlet roughness'),bs.inputs['Roughness']);bs.inputs['Specular IOR Level'].default_value=.30
  normal=c['bump'](grain,.15,.000065,'Nearly smooth current-shoot microrelief');normal=c['bump'](lent,.16,.00005,'Tiny branchlet marks',normal,True);lk.new(normal,bs.inputs['Normal'])
  c['ma']['cam_native_collar_tissue_surface']='Glabrous smooth living gray/purplish-brown stem, tiny subdued marks'
 # Sparse existing actual older shell flakes: pale gray splitting skin
 # over smooth newer underlying bark, no new physical geometry.
 c=context('actual_species_bark_flake');bs=c['bs'];lk=c['lk'];q=c['coord']()
 grain=c['noise'](q,560,2.,'Fine weathered old Camellia shell')
 col=c['ramp'](grain,'8c8478','c0b8a8',.22,.79,'Pale gray older flaking skin')
 lk.new(col,bs.inputs['Base Color']);lk.new(c['span'](grain,.18,.82,.76,.88,'Dry subtle old shell'),bs.inputs['Roughness'])
 lk.new(c['bump'](grain,.13,.000085,'Small physical older shell texture'),bs.inputs['Normal'])
 c['ma']['cam_native_collar_tissue_surface']='Pale older actual closed bark shell, original geometry and age unchanged'
