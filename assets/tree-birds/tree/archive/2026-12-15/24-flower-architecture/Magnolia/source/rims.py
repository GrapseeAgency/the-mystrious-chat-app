"""Magnolia × soulangeana: Ivory Rims.
Preserve Silver Skin. Add shared, reversible local rim sculpture to its 144
native tepal instance sources, not any assemblage, timeline or plant cage."""
import hashlib,json,bpy,numpy as np,math,sys
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
D.mkdir(parents=True,exist_ok=True)
REF='332181b54d6203581fdbb0b96a1bdc2736e8d9962c9aff400789bfc35cab1b25'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==REF
assert not (D/'Magnolia-Ivory-Rims.blend').exists()
A='Ivory • rim offset m';B='Ivory • thickness reserve';C='Ivory • side of the cup'
def ar(a,k='co',n=3,dtype='f'):
 q=np.empty(len(a)*n,dtype=dtype);a.foreach_get(k,q);return q.reshape(-1,n)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def store(m,n,t,q):
 p=m.attributes.new(n,t,'POINT').data
 p.foreach_set('vector' if t=='FLOAT_VECTOR'else'value',np.asarray(q,'f').ravel())
def attr_group():
 g=bpy.data.node_groups.new('Ivory Rims • free rounded edge','GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=g.nodes;l=g.links
 i=n.new('NodeGroupInput');i.location=(-420,150)
 a=n.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=A;a.location=(-420,-30)
 s=n.new('GeometryNodeSetPosition');s.location=(-90,146)
 o=n.new('NodeGroupOutput');o.location=(160,148)
 l.new(i.outputs[0],s.inputs['Geometry']);l.new(a.outputs['Attribute'],s.inputs['Offset']);l.new(s.outputs[0],o.inputs[0])
 return g

def flower_material(old,outside):
 mat=old.copy();mat.name='Ivory Rims • '+('rose outside' if outside else 'ivory inside')
 mat['Source wax']=old.name;mat['Purpose']='Only the rim response is added after the inherited local blush and age inputs.'
 old.use_fake_user=True
 t=mat.node_tree
 # Keep an independent slot but do not write any inherited animation.
 if t.animation_data and t.animation_data.action:t.animation_data.action=t.animation_data.action.copy()
 ns=t.nodes;ln=t.links
 def N(tp,label,x,y):
  a=ns.new(tp);a.name=a.label=label;a.location=(x,y);return a
 def put(v,s):
  if isinstance(v,bpy.types.NodeSocket):ln.new(v,s)
  else:s.default_value=v
 def mathx(op,label,x,y,a,b):
  n=N('ShaderNodeMath',label,x,y);n.operation=op;put(a,n.inputs[0]);put(b,n.inputs[1]);return n.outputs[0]
 def add(a,b,label,x,y):return mathx('ADD',label,x,y,a,b)
 def multiply(a,b,label,x,y):return mathx('MULTIPLY',label,x,y,a,b)
 def mix(f,a,b,label,x,y):
  z=N('ShaderNodeMixRGB',label,x,y);put(f,z.inputs[0]);put(a,z.inputs[1]);put(b,z.inputs[2]);return z.outputs[0]
 bs=next(n for n in ns if n.bl_idname=='ShaderNodeBsdfPrincipled')
 tx=next(n for n in ns if n.bl_idname=='ShaderNodeBsdfTranslucent')
 shade=ns['Backlit tissue'];x,y=bs.location
 a=N('ShaderNodeAttribute','Thinner, rounded rim',x-990,y-560);a.attribute_name=B;r=a.outputs['Fac']
 ratio=mathx('SUBTRACT','Thinness past the fleshy center',x-801,y-533,1.,r)
 fade=multiply(ratio,ns['Dry opacity'].outputs[0],'The fresh margin passes the most light',x-619,y-530)
 prev=shade.inputs[0].links[0].from_socket
 halo=add(prev,multiply(fade,.31,'A measured tissue gain, not foam',x-427,y-550),'Longitudinal light through the skin',x-250,y-587)
 ln.new(halo,shade.inputs[0])
 col=bs.inputs['Base Color'].links[0].from_socket
 # A tiny ivory transition at the thin edge. This is a layer on the
 # existing pigment/bruise network and does not neutralize its basal color.
 tone=(.83,.48,.53,1.) if outside else (.93,.84,.77,1.)
 col2=mix(multiply(fade,.34,'Weak tint at the thinnest edge',x-431,y-756),col,tone,'Light in the thinning tissue',x-248,y-780)
 ln.new(col2,bs.inputs['Base Color']);ln.new(col2,tx.inputs['Color'])
 old_rough=bs.inputs['Roughness'].links[0].from_socket
 # Less uniform wax, especially looking along the edge. The inherited
 # dry roughness still applies intact at the heel and after senescence.
 soft=add(old_rough,multiply(fade,.135,'Fresh rim roughness',x-430,y-923),'Satin margin',x-240,y-958)
 ln.new(soft,bs.inputs['Roughness'])
 # Cut the uniform plastic sheen a little while keeping all older bumps.
 bs.inputs['Specular IOR Level'].default_value=min(bs.inputs['Specular IOR Level'].default_value,.35 if outside else .32)
 return mat

def register(o):
 m=o.data;X=ar(m.vertices).astype('d');assert X.shape==(126,3)
 loops=ar(m.loops,'vertex_index',1,'i').ravel()
 c=ar(m.uv_layers['Surface'].data,'uv',2)
 uv=np.empty((126,2));uv[loops]=c
 assert np.max(abs(uv[loops]-c))<.00001
 assert np.max(abs(uv[:63]-uv[63:]))<.00001
 UV=uv[:63].reshape(9,7,2)
 expect=np.stack(np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,7),indexing='ij'),axis=-1)
 assert abs(UV-expect).max()<.00001
 P=X[:63].reshape(9,7,3);Q=X[63:].reshape(9,7,3)
 line=.5*(P+Q)
 gap=Q-P
 u,v=UV.transpose(2,0,1)
 side=2*v-1;edge=abs(side)
 n=unit(np.cross(np.gradient(line,axis=0),np.gradient(line,axis=1)))
 n*=np.where(np.sum(n*gap,axis=2)<0,-1.,1.)[...,None]
 long=smooth(.19,.86,u)
 freeside=.80*(edge**3.4)
 tip=.63*smooth(.72,1.,u)
 zone=long*np.clip(freeside+tip-.47*freeside*tip,0.,1.)
 # Distinct local phases at each original site, paired across its two
 # skins. Lifts vary irregularly rather than turning every lobe into
 # the same frill. Keep the central ridge and the two heel rows intact.
 vphase=2*math.pi*(int.from_bytes(hashlib.blake2s(o.name.encode(),digest_size=4).digest(),'little')/2**32)
 w=2*math.pi
 sweep=(.55*np.sin(w*(1.28*u+.32*side)+vphase)+.31*np.sin(w*(2.05*u-.44*side)+vphase*.81)+.14*np.sin(w*(.64*u+1.4*side)-vphase*.63))
 span=float(np.ptp(line[:,:,0]))
 amplitude=min(.00194,.014*span)
 shift=n*((amplitude*zone*sweep))[...,None]
 reserve=1.-.62*zone
 # Retain a closed rib of positive thickness at the outer boundary.
 assert reserve.min()>.35
 P1=line+shift-.5*gap*reserve[...,None];Q1=line+shift+.5*gap*reserve[...,None]
 target=np.concatenate([P1.reshape(-1,3),Q1.reshape(-1,3)],axis=0)
 delta=target-X
 assert np.max(np.linalg.norm(delta[uv[:,0]<=.125],axis=1))<1e-12
 assert np.linalg.norm(delta,axis=1).max()<.0032
 assert np.linalg.norm(Q1-P1,axis=2).min()>0.00024
 store(m,A,'FLOAT_VECTOR',delta)
 store(m,B,'FLOAT',np.concatenate([reserve.ravel()]*2))
 store(m,C,'FLOAT',np.concatenate([side.ravel()]*2))
 assert len(m.materials)>=2 and m.materials[0].name=='Wax • rose reverse' and m.materials[1].name=='Wax • porcelain lining'
 m.materials[0]=M[0];m.materials[1]=M[1]
 old=o.modifiers[0]
 assert old.name=='Soften wax' and old.type=='SUBSURF'
 mod=o.modifiers.new('Ivory Rims • attached before smoothing','NODES')
 mod.node_group=G
 o.modifiers.move(len(o.modifiers)-1,0)
 mod.show_viewport=True
 g0=np.linalg.norm(gap,axis=2)
 g1=np.linalg.norm(Q1-P1,axis=2)
 h=zone>=.68
 return dict(source=o.name,form=o['Cup source'],rim_points=int(h.sum()*2),control_points=len(X),protected_heel_points=int((uv[:,0]<=.125).sum()),
  min_reserve=float(reserve.min()),max_shift_mm=float(np.linalg.norm(delta,axis=1).max()*1000),
  min_native_thickness_mm=float(g0.min()*1000),min_authored_thickness_mm=float(g1.min()*1000),
  through_midline_delta_mm=float(np.max(np.linalg.norm(delta[(abs(uv[:,1]-.5)<.01)&(uv[:,0]<.72)],axis=1))*1000))
M=[flower_material(bpy.data.materials[x],b)for x,b in [('Wax • rose reverse',True),('Wax • porcelain lining',False)]]
G=attr_group()
S=next(s for s in bpy.data.scenes if s.name.startswith('03'))
morph=sorted([o for o in S.objects if o.name.startswith('Tepal ') and 'Cup source' in o],key=lambda o:o.name)
assert len(morph)==144 and len({o.data.name for o in morph})==144
rows=[register(o)for o in morph]
assert len({r['form']for r in rows})==16
for sc in bpy.data.scenes:
 if not sc.name.startswith(('01','04')):continue
 sc['Ivory Rims source']=REF
 sc['Ivory Rims provenance']='GrapseeAgency/the-mystrious-chat-app @ 646622b9367123fdf8075773e4ff0a7c476da80f'
 sc['Edition']='Ivory Rims • Silver Skin continued'
tx=bpy.data.texts.new('Ivory Rims • read me')
tx.write('Same Magnolia Silver Skin and source flowers. The added first modifier on each named Tepal prototype is reversible. The real branch, origins and supplied trajectories remain. A shallow curl and thin, fleshy rim use the original closed-shell UV. Tiny local highlights and blushing are a layer on the exact original maturity and spent-tissue shaders. See README.md for the evidence.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.preferences.filepaths.save_version=0
out=D/'Magnolia-Ivory-Rims.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
p=dict(parent_file_SHA256=REF,output_SHA256=hashlib.sha256(out.read_bytes()).hexdigest(),bark_masters_retained=True,sources=len(rows),source_flower_forms=16,points=sum(r['control_points']for r in rows),
 preserve_heel_points=sum(r['protected_heel_points']for r in rows),max_local_shift_mm=max(r['max_shift_mm']for r in rows),flat_midline_max_mm=max(r['through_midline_delta_mm']for r in rows),records=rows)
(D/'rim-authoring.json').write_text(json.dumps(p,indent=2,ensure_ascii=False)+'\n')
print('Saved',out.name,out.stat().st_size,p['output_SHA256'],len(rows),flush=True)
