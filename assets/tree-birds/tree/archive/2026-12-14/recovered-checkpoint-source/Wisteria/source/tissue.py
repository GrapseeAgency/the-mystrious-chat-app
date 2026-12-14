"""Nectar guide on the face rather than the reverse. Preserve the
existing Lamina coordinates even as a banner leaves its flower."""
def retint(label):
 m=member(label);g=m.node_tree;n=g.nodes;L=g.links
 def find(name):return next(p for p in n if p.label==name)
 def add(t,y,x,text=''):
  p=n.new('ShaderNode'+t);p.location=(x*211.-5320.,-3610.-y*227.);p.label=text;return p
 def put(o,k):
  if hasattr(o,'node'):L.new(o,k)
  else:k.default_value=o
 def op(t,u,v,x,y,ttl=''):
  p=add('Math',y,x,ttl);p.operation=t;put(u,p.inputs[0]);put(v,p.inputs[1]);return p.outputs[0]
 def blend(mode,w,a,b,x,y,ttl):
  p=add('MixRGB',y,x,ttl);p.blend_type=mode
  for k,r in enumerate((w,a,b)):put(r,p.inputs[k])
  return p.outputs[0]
 def rgb(x,y,v,entries,title):
  p=add('ValToRGB',y,x,title);p.width=185
  q=p.color_ramp;q.interpolation='EASE'
  for i,(f,c) in enumerate(entries):
   a=q.elements[i]if i<2 else q.elements.new(f);a.position=f
   if type(c)!=tuple:c=(c,c,c)
   a.color=(*c,1.)
  put(v,p.inputs[0]);return p.outputs[0]
 base=find('Petal colour').inputs[1].links[0].from_socket
 attr=find('Local coordinates on the living fan')
 u,v=find('Across, length').outputs[0:2]
 tooth=find('Petal crepe').outputs[0]
 ridge=op('SUBTRACT',tooth,.5,0,2)
 warp=op('ADD',op('MULTIPLY',ridge,.141,1,2),u,2,2,'A pressed fold')
 f=op('ADD',op('MULTIPLY',v,.43,1,1),.718,2,1)
 field=op('MULTIPLY',f,warp,3,1);yy=op('MULTIPLY',v,.224,3,2)
 z=add('CombineXYZ',1.7,4,'Silk fibres');put(field,z.inputs[0]);put(yy,z.inputs[1])
 texture=add('TexVoronoi',1,5,'Irregular forking ribs')
 texture.voronoi_dimensions='2D';texture.feature='DISTANCE_TO_EDGE'
 texture.inputs['Scale'].default_value=11.3 if label=='10' else 6.31
 texture.inputs['Randomness'].default_value=.848;put(z.outputs[0],texture.inputs['Vector'])
 forks=texture.outputs['Distance']
 guide=rgb(6,1,forks,[(.0,.97),(.043,.611),(.102,.176),(.217,.024),(.302,0.)],'Branching strands')
 fold=rgb(6,3,forks,[(.018,1.),(.156,.265),(.542,0.)],'High relief near ribs')
 start=rgb(6,5,v,[(0.,.274),(.314,.788),(.609,.875),(.92,.312),(1.,.118)],'Veins fade at the rim')
 wid=op('MULTIPLY',guide,start,7,2)
 ab=op('ABSOLUTE',u,0,3,9)
 fill=rgb(8,1,v,[(0.,(.63,.442,.72)),(.211,(.843,.68,.87)),(.74,(1.085,1.009,1.073)),(.94,(1.084,1.15,1.151)),(1.,(1.22,1.249,1.204))],'Cool marginal diffusion')
 fin=blend('MULTIPLY',.81,base,fill,9,1,'Tone through length')
 heat=rgb(8,3,wid,[(0.,(1.04,1.047,1.04)),(.262,(.86,.802,.95)),(.783,(.68,.519,.807)),(.996,(.54,.379,.714))],'Pigment pools beside a vein')
 fin=blend('MULTIPLY',.532 if label=='10' else .441,fin,heat,10,1,'A tissue grain')
 fine=add('TexNoise',7,6,'Translucent epidermis');fine.inputs['Scale'].default_value=68.2;fine.inputs['Detail'].default_value=2.4
 put(attr.outputs['Vector'],fine.inputs['Vector'])
 mott=rgb(8,6,fine.outputs[0],[(.226,(.834,.753,.87)),(.461,(.946,.942,.941)),(.766,(1.149,1.158,1.139))],'Broken satin')
 fin=blend('MULTIPLY',.404,fin,mott,11,1,'Fine variation')
 h=blend('MIX',.358,fold,fine.outputs[0],10,4,'Minute undulations')
 edge=rgb(9,8,ab,[(.637,(1.,1.,1.)),(.917,(.867,.816,.892)),(1.,(1.128,1.152,1.18))],'Faint rim margin')
 fin=blend('MULTIPLY',.432,fin,edge,12,1,'A thin rim')
 if label=='10':
  side=add('NewGeometry',12,10,'Outside and inside').outputs['Backfacing']
  x=op('SUBTRACT',ab,.132,4,10)
  x=op('MULTIPLY',x,.818,5,10);xx=op('MULTIPLY',x,x,6,10)
  y=op('SUBTRACT',v,.327,4,11)
  y=op('MULTIPLY',y,1.284,5,11);yy=op('MULTIPLY',y,y,6,11)
  shake=op('ADD',op('MULTIPLY',ridge,.077,6,12),op('MULTIPLY',wid,.034,6,13),7,12)
  radius=op('ADD',op('ADD',xx,yy,7,10),shake,8,10,'A pair of uneven pale calluses')
  mark=rgb(9,10,radius,[(.0,(1.12,.525,.027)),(.032,(1.24,.924,.156)),(.068,(1.247,1.113,.798)),(.104,(1.192,1.126,1.12)),(.192,(1.031,.976,1.049)),(.339,(.745,.498,.884))],'Butter-yellow and broken ivory')
  mask=rgb(9,12,radius,[(.058,1.),(.127,.81),(.249,.239),(.322,0.)],'Frayed lobe')
  mix=op('SUBTRACT',1.,op('MULTIPLY',side,.883,11,13),12,13)
  fac=op('MULTIPLY',mask,mix,13,10,'Face, not reverse')
  fin=blend('MIX',fac,fin,mark,14,2,'Fuji • Nectar guide')
  rid=rgb(11,8,radius,[(0.,.953),(.014,.56),(.038,0.)],'Paired calluses')
  h=blend('ADD',.617,h,rid,12,5,'Tactile heel')
 else:
  under=(.73,.484,.87,1.) if label=='11' else (.622,.383,.751,1.)
  shade=rgb(10,8,v,[(0.,.87),(.345,.43),(.858,.26),(1.,.043)],'A darker fold')
  fin=blend('MULTIPLY',shade,fin,under,14,2,'Fuji • Fold')
 bump=add('Bump',6,14,'Fuji • Matte ridges');bump.inputs['Strength'].default_value=.147;bump.inputs['Distance'].default_value=.000071
 put(h,bump.inputs['Height'])
 for e in n:
  if e.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
   put(fin,e.inputs[0]);put(bump.outputs[0],e.inputs['Normal'])
   if e.type=='BSDF_PRINCIPLED':e.inputs['Sheen Weight'].default_value=.054;e.inputs['Roughness'].default_value=.469
  if e.type=='MIX_SHADER':e.inputs[0].default_value=.269 if label=='10' else .213
 used={o for o in n if o.type=='OUTPUT_MATERIAL'};q=list(used)
 for o in q:
  for k in o.inputs:
   for l in k.links:
    if l.from_node not in used:used.add(l.from_node);q.append(l.from_node)
 for e in list(n):
  if e not in used:n.remove(e)
 m['Fuji']='The fan coordinate moves with the flower, even during casting. A broken body of colour, not uniform stripes.'
for lab in ('10','11','12'):retint(lab)
log('Pigment')
