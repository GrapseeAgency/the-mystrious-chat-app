"""Feather the young leaves; midribs and pinnae stay on their actual rachis."""
silk=member('06').copy();silk.name='06B · Veined juvenile leaf • bronze to gold'
nodes=silk.node_tree.nodes;links=silk.node_tree.links
def shader(kind,x,y):
 n=nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def mathnode(op,a,b,x,y):
 n=shader('Math',x,y);n.operation=op
 for sock,val in zip(n.inputs,(a,b)):
  if isinstance(val,(float,int)):sock.default_value=val
  else:links.new(val,sock)
 return n.outputs[0]
atv=shader('Attribute',-1870,-1200);atv.attribute_name='Ibuki · lamina'
sep=shader('SeparateXYZ',-1670,-1200);links.new(atv.outputs['Vector'],sep.inputs[0])
t,w,var=sep.outputs
q=mathnode('MULTIPLY',t,7.47,-1490,-1110)
v=mathnode('MULTIPLY',w,1.14,-1490,-1250)
a=mathnode('SUBTRACT',q,v,-1310,-1110)
a=mathnode('MULTIPLY',a,pi,-1130,-1110)
a=mathnode('SINE',a,0,-950,-1110)
a=mathnode('ABSOLUTE',a,0,-770,-1110)
a=mathnode('MULTIPLY',a,-7,-590,-1110)
a=mathnode('ADD',a,1,-410,-1110)
a=mathnode('MAXIMUM',a,0,-230,-1110)
veins=mathnode('MULTIPLY',a,.344,-50,-1110)
tint=mathnode('ADD',veins,var,135,-1110)
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');inp=bs.inputs[0].links[0].from_socket
mix=shader('MixRGB',350,-1020);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.79
links.new(inp,mix.inputs[1]);links.new(tint,mix.inputs[2])
for n in nodes:
 if n.type in {'BSDF_PRINCIPLED','BSDF_TRANSLUCENT'}:links.new(mix.outputs[0],n.inputs[0])
bs.inputs['Roughness'].default_value=.506
bump=shader('Bump',560,-1110);bump.inputs['Strength'].default_value=.117;bump.inputs['Distance'].default_value=.00016
links.new(veins,bump.inputs['Height'])
if bs.inputs['Normal'].links:links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
links.new(bump.outputs[0],bs.inputs['Normal'])
def lamina(o):
 # Each 61-vertex group has 8 × 5 blade points followed by seven triangular midrib rings.
 m=o.data;n=o['Leaflets'];N=len(m.vertices)-n*61
 assert N%5==0 and N>=20,(o.name,n,N)
 assert m.users==1,(o.name,m.users)
 q=rng(o.name+' bronze');m.materials[0]=silk
 uv=np.zeros((len(m.vertices),3),dtype='f');uv[:,2]=1.
 a=uv[N:].reshape(-1,61,3)[:,:40].reshape(n,8,5,3)
 a[:,:,:,0]=np.array([0,.115,.277,.46,.645,.79,.924,1.])[None,:,None]
 a[:,:,:,1]=np.array([1.,.52,0,.52,1.])[None,None,:]
 a[:,:,:,2]=np.asarray([q.uniform(.788,1.163) for _ in range(n)])[:,None,None]
 atv=m.attributes.new('Ibuki · lamina','FLOAT_VECTOR','POINT')
 atv.data.foreach_set('vector',uv.ravel());m.update()
 return N
