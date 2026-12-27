"""Species-shaped real mature leaf-bearing shoot and young periderm.
Exact original mature stem length, terminal flower axis and central base;
curved original four tube rings and exact translated leaf/branch seats.
No new lifecycle dates, no extra geometry faces or new organ variants."""
import math,random
def mature_shoot_path(rho,cfg,variant):
 S=cfg['shoot_length']*random.Random(cfg['seed']+variant*12407).uniform(.91,1.035)
 phase=variant*2.399963229728653+.41
 # Camellia slightly arched short glabrous shoot; Rhodo stout curved
 # terminal whorl stem. Unequal azimuth and gentle S deviations.
 amp=S*(.032+.010*math.sin(phase)**2) if rho else S*(.038+.012*math.cos(phase)**2)
 c,s=math.cos(phase),math.sin(phase)
 p1=(amp*c,amp*s,S*.32)
 # Cam's old axillary flower seat at .90 S and Rhodo terminal at S
 # must remain exactly centered. Rhodo fork stem can curl back subtly.
 p2=(-amp*.32*s,amp*.32*c,S*.68) if rho else (0.,0.,S*.68)
 return S,((0.,0.,0.),p1,p2,(0.,0.,S))
def shoot_seat(path,z):
 # Original z remains exactly unchanged; lateral coordinates follow the
 # actual physical segment shared with the original four-ring wood tube.
 for a,b in zip(path,path[1:]):
  if z<=b[2]+1e-12:
   f=max(0.,min(1.,(z-a[2])/(b[2]-a[2])))
   return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,z
 return 0.,0.,z
def annotate_shoot(g,first,res,stations):
 for i,u in enumerate(stations):
  for j in range(res):g.shoot_tissue_fraction[first+i*res+j]=float(u)
def refine_leafy_shoot_transition(materials,M,color,rho):
 name='rho_mature_shoot' if rho else 'twig_cam';ma=materials[M[name]];n=ma.node_tree.nodes;l=ma.node_tree.links;bs=n.get('Principled BSDF')
 def node(t,label):q=n.new(t);q.label=label;return q
 def put(q,k,v):
  if isinstance(v,(float,int,tuple)):q.inputs[k].default_value=v
  else:l.new(v,q.inputs[k])
 def calc(op,x,y,label):
  q=node('ShaderNodeMath',label);q.operation=op;put(q,0,x);put(q,1,y);return q.outputs[0]
 def span(x,A,B,C,D,label):
  q=node('ShaderNodeMapRange',label);q.clamp=True
  for k,v in (('From Min',A),('From Max',B),('To Min',C),('To Max',D)):q.inputs[k].default_value=v
  l.new(x,q.inputs['Value']);return q.outputs['Result']
 def mix(x,y,f,label):
  q=node('ShaderNodeMixRGB',label);put(q,0,f);put(q,1,x);put(q,2,y);return q.outputs[0]
 def attr(k):
  q=node('ShaderNodeAttribute',k);q.attribute_name=k;return q.outputs['Fac']
 present=attr('actual_leafy_shoot_present');u=attr('actual_leafy_shoot_fraction')
 tex=node('ShaderNodeTexNoise','Metric living shoot complexion');tex.inputs['Scale'].default_value=225 if rho else 310;tex.inputs['Detail'].default_value=2.0;l.new(node('ShaderNodeTexCoord','Actual stem metres').outputs['Object'],tex.inputs['Vector'])
 grain=span(tex.outputs['Fac'],.18,.82,.62,1.,'Subtly irregular stem complexion')
 tip=calc('MULTIPLY',present,span(u,.10,.95,.08,.92,'Actual younger terminal woody tissue'),'Only real leaf-bearing shoot ring field')
 root=calc('MULTIPLY',present,span(u,0.,.65,1.,0.,'Older proximal periderm fades into shoot'),'Exact stem base layer')
 old=bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].is_linked else tuple(bs.inputs['Base Color'].default_value)
 col=mix(old,color('695c46' if rho else '7c6258'),calc('MULTIPLY',root,.16,'Warm older proximal stem tone'),'Subtle woody base')
 col=mix(col,color('9b9c6b' if rho else '8b9270'),calc('MULTIPLY',tip,calc('MULTIPLY',grain,.26,'Irregular younger green-fawn tissue'),'Living distal color only on actual stem'),'Smooth transition to young leaf-bearing shoot')
 l.new(col,bs.inputs['Base Color'])
 rough=bs.inputs['Roughness'].links[0].from_socket if bs.inputs['Roughness'].is_linked else bs.inputs['Roughness'].default_value
 l.new(calc('SUBTRACT',rough,calc('MULTIPLY',tip,.06,'Glabrous younger tissue slightly smoother'),'Natural older-to-young stem roughness'),bs.inputs['Roughness'])
 ma['leafy_shoot_periderm']='Actual original physical tube ring fraction, muted older base and young distal stem, no new clock'
