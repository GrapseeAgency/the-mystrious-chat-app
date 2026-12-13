"""A washed radiating guide rather than the previous circular dot.
The reverse surface carries less of the guide. Pigment follows the native
Lamina coordinate through both bloom and transfer to the ground."""
for label in ['10','11','12']:
 m=member(label);n=m.node_tree.nodes;l=m.node_tree.links
 def node(t,x,y,a=''):
  e=n.new('ShaderNode'+t);e.location=(x,y);e.label=a;return e
 def put(a,b):
  if isinstance(a,(int,float,tuple)):b.default_value=a
  else:l.new(a,b)
 def op(t,a,b,x,y,title=''):
  e=node('Math',x,y,title);e.operation=t;put(a,e.inputs[0]);put(b,e.inputs[1]);return e.outputs[0]
 def mix(mode,w,a,b,x,y,title):
  e=node('MixRGB',x,y,title);e.blend_type=mode;put(w,e.inputs[0]);put(a,e.inputs[1]);put(b,e.inputs[2]);return e.outputs[0]
 def col(at,items,x,y,title):
  e=node('ValToRGB',x,y,title);q=e.color_ramp;q.interpolation='EASE'
  for j,(v,rgb)in enumerate(items):
   a=q.elements[j]if j<2 else q.elements.new(v)
   a.position=v;a.color=(*rgb,1)
  put(at,e.inputs[0]);return e.outputs[0]
 def named(title):return next(e for e in n if e.label==title)
 x,y=named('Across, length').outputs[0:2]
 mat=named('Petal colour').outputs[0]
 grain=named('Petal crepe').outputs[0]
 geo=node('NewGeometry',-740,-2860,'Two sides of the standard')
 if label=='10':
  # Unequal twin brush strokes, fringed by parallel striae on the banner.
  flare=op('ABSOLUTE',x,0,-2750,-1640)
  u=op('SUBTRACT',flare,.124,-2550,-1640)
  u2=op('MULTIPLY',u,u,-2350,-1640)
  v=op('SUBTRACT',y,.287,-2550,-1850)
  v2=op('MULTIPLY',v,v,-2350,-1850)
  v3=op('MULTIPLY',v2,1.462,-2140,-1850)
  rad=op('ADD',u2,v3,-1940,-1720)
  veins=named('Pigment').outputs[0]
  rough=op('MULTIPLY',grain,.049,-1750,-2090)
  wave=op('MULTIPLY',veins,.026,-1750,-2250)
  value=op('ADD',op('ADD',rough,wave,-1560,-2120),rad,-1370,-1710)
  dye=col(value,[(.023,(1.14,.612,.113)),(.047,(1.045,.818,.314)),(.079,(1.158,1.017,.901)),(.152,(1.064,.93,1.062)),(.348,(.72,.419,.888))],-1130,-1720,'Twin brush marks')
  alpha=col(value,[(.072,(1.,1.,1.)),(.288,(0.,0.,0.))],-1100,-2110,'Ivory fading to violet')
  film=mix('MIX',alpha,mat,dye,-546,-1805,'Guides on the inside')
  # On the face of this source mesh the winding points backwards.
  mat=mix('MIX',geo.outputs['Backfacing'],mix('MIX',.256,mat,film,-332,-2070,'Through tissue'),film,-103,-1830,'Transmitted mark')
 else:
  grad=col(y,[(0.,(.554,.433,.721)),(.235,(.834,.581,.915)),(.673,(1.075,1.051,1.16)),(1.,(.712,.628,.85))],-984,-1704,'Claw and wing')
  mat=mix('MULTIPLY',.72,mat,grad,-332,-1934,'Fold shadow')
 rim=col(y,[(.81,(1,1,1)),(.993,(1.159,1.225,1.124))],131,-1947,'Bright curling edge')
 final=mix('MULTIPLY',.72,mat,rim,391,-1659,'Edge light')
 for e in n:
  if e.type in ['BSDF_PRINCIPLED','BSDF_TRANSLUCENT']:l.new(final,e.inputs[0])
  if e.type=='BSDF_PRINCIPLED':e.inputs['Sheen Weight'].default_value=.089;e.inputs['Roughness'].default_value=.526
log('Throat, wing and keel')

