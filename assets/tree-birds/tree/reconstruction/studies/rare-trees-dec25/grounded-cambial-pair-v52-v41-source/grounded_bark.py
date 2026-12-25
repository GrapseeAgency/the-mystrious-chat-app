"""Species-specific bark for the exact existing cambial wood surface only.

Stable per-vertex adult rest coordinates and actual axial tangent vectors turn
the grain through root shoulders, branch collars and short shoots. The texture
does not slide across the seasonal movement. Soft age-dependent ridges, not
the prior large cellular Voronoi stains or dark segmented root slabs.
"""
from __future__ import annotations
import numpy as np
def need(v,m):
 if not bool(v):raise RuntimeError(m)
P="cambial_bark_rest_m";D="cambial_bark_axis_flow";A="cambial_bark_birth_age"
PALETTES={
 "ginkgo":[
  {"young":(132,130,119),"tones":((95,92,86),(127,122,111),(153,147,134)),"fiss":(84,80,75),"cross":27.0,"along":3.7,"relief":.0029,"shade":.21,"fine":.00065,"age":(.065,.54),"rough":(.68,.86)},
  {"young":(131,125,111),"tones":((97,91,83),(125,116,103),(149,138,121)),"fiss":(86,81,75),"cross":31.0,"along":5.0,"relief":.0017,"shade":.18,"fine":.00048,"age":(.055,.40),"rough":(.66,.84)},
  {"young":(138,128,102),"tones":((106,96,80),(126,116,94),(148,138,113)),"fiss":(99,89,74),"cross":38.0,"along":8.0,"relief":.00065,"shade":.11,"fine":.00027,"age":(.055,.37),"rough":(.63,.78)},
  {"young":(104,97,85),"tones":((82,77,69),(105,96,84),(129,118,103)),"fiss":(76,70,63),"cross":44.0,"along":10.0,"relief":.00085,"shade":.16,"fine":.0003,"age":(.035,.24),"rough":(.70,.86)}],
 "sweetgum":[
  {"young":(135,121,99),"tones":((97,87,74),(129,115,97),(155,139,118)),"fiss":(86,74,62),"cross":34.0,"along":4.6,"relief":.0046,"shade":.28,"fine":.00085,"age":(.065,.55),"rough":(.69,.90)},
  {"young":(141,117,96),"tones":((100,84,71),(133,112,92),(157,137,110)),"fiss":(89,73,61),"cross":36.0,"along":5.7,"relief":.0027,"shade":.24,"fine":.00056,"age":(.055,.43),"rough":(.67,.87)},
  {"young":(145,122,100),"tones":((112,93,75),(136,112,90),(158,137,112)),"fiss":(97,80,67),"cross":43.0,"along":8.6,"relief":.0010,"shade":.14,"fine":.00035,"age":(.05,.32),"rough":(.63,.79)}]}
def unit(x):
 a=np.asarray(x,dtype=np.float64);l=np.linalg.norm(a,axis=-1,keepdims=True)
 return a/np.maximum(l,1e-12)
def fields(meta,dense,adult):
 """Exact stable original axes, ring connectivity and newly seated adult root shape."""
 nv=len(adult);axes=meta["axes"];flow=np.zeros((nv,3),dtype=np.float32);birth=np.zeros(nv,dtype=np.float32);seen=np.zeros(nv,dtype=bool)
 centers=[];directions=[]
 for a in axes:
  i=a["id"];r=a["rings"];s=a["sides"];o=meta["offset"][i]
  ids=np.asarray(dense[o:o+r*s],dtype=np.int32).reshape(r,s)
  mask=ids>=0;cnt=mask.sum(axis=1);x=np.zeros((r,3),dtype=np.float64)
  for k in range(r):
   if cnt[k]:x[k]=adult[ids[k,mask[k]]].mean(axis=0)
  valid=np.flatnonzero(cnt)
  need(len(valid)>=1,"original axis has surviving ring vertices")
  if len(valid)!=r:
   for j in range(3):x[:,j]=np.interp(np.arange(r),valid,x[valid,j])
  centers.append(x);v=np.zeros_like(x)
  v[0]=x[1]-x[0];v[-1]=x[-1]-x[-2];v[1:-1]=x[2:]-x[:-2]
  fallback=np.array([0.,0.,1.]) if a["order"]==0 else unit((np.cos(a["angle"]),np.sin(a["angle"]),-.18 if a["order"]==-1 else a["rise"]))
  v[np.linalg.norm(v,axis=1)<1e-8]=fallback;v=unit(v);directions.append(v)
  ll=np.linspace(0.,1.,r)
  aa=(.02+.68*ll**1.12) if a["order"]==0 else np.minimum(.97,a["start"]+.32*(a["full"]-a["start"])*ll)
  for k in range(r):
   z=ids[k,mask[k]]
   need(not np.any(seen[z]),"no change to original unique wood identity");flow[z]=v[k];birth[z]=aa[k];seen[z]=True
 # Continuous tangent blending through each already welded two- or one-ring
 # parent collar; no per-axis texture UV seam or independent tube material.
 for a in axes[1:]:
  i=a["id"];pa=a["parent"];cols=meta["collar_offsets"][i];s=a["sides"]
  if not cols:continue
  nearest=int(np.argmin(np.linalg.norm(centers[pa]-centers[i][0],axis=1)));pv=directions[pa][nearest];cv=directions[i][0]
  pb=axes[pa]["start"];cb=a["start"]
  for j,o in enumerate(cols):
   z=np.asarray(dense[o:o+s],dtype=np.int32);z=z[z>=0];t=(.16,.64)[j] if len(cols)==2 else .5
   q=(1-t)*pv+t*cv;v=unit(q) if np.linalg.norm(q)>1e-8 else cv
   need(not np.any(seen[z]),"exact existing collar only")
   flow[z]=v;birth[z]=(1-t)*pb+t*cb;seen[z]=True
 need(np.all(seen) and np.all(np.isfinite(adult)) and np.all(np.isfinite(flow)) and np.all((birth>=0)&(birth<=1)) and np.max(np.abs(np.linalg.norm(flow,axis=1)-1))<2e-6,"complete finite normalized living bark field")
 return np.ascontiguousarray(adult,dtype=np.float32),flow,birth
def srgb(rgb):
 def f(q):
  x=q/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*map(f,rgb),1.)
def build(mesh,scene,kind,arrays):
 # Blender imports only during the separately coordinated native author.
 import bpy
 rest,flow,birth=arrays;need(len(mesh.vertices)==len(rest),"original exact wood surface")
 for name,k,v in ((P,"FLOAT_VECTOR",rest),(D,"FLOAT_VECTOR",flow),(A,"FLOAT",birth)):
  need(name not in mesh.attributes,"no overwrite of earlier data")
  attr=mesh.attributes.new(name=name,type=k,domain="POINT")
  attr.data.foreach_set("vector" if k=="FLOAT_VECTOR" else "value",np.asarray(v,dtype=np.float32).reshape(-1))
 specs=PALETTES[kind];need(len(mesh.materials)==len(specs),"existing exact woody roles")
 for role,mat in enumerate(mesh.materials):
  need(mat is not None and mat.name.startswith(f"Historical wood {role} |") and mat.use_nodes,"only existing woody material slots")
  cfg=specs[role];nt=mat.node_tree;nt.animation_data_clear();nt.nodes.clear()
  def node(t,label):
   n=nt.nodes.new(t);n.label=label;n.location=((len(nt.nodes)//6)*205,-(len(nt.nodes)%6)*150);return n
  def bind(sock,v):
   if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,sock)
   else:sock.default_value=v
  def V(op,x,y=None,label=""):
   n=node("ShaderNodeVectorMath",label or op);n.operation=op;bind(n.inputs[0],x)
   if y is not None:bind(n.inputs["Scale"] if op=="SCALE" else n.inputs[1],y)
   return n.outputs["Value"] if op=="DOT_PRODUCT" else n.outputs["Vector"]
  def M(op,x,y,label=""):
   n=node("ShaderNodeMath",label or op);n.operation=op;bind(n.inputs[0],x);bind(n.inputs[1],y);return n.outputs[0]
  def attr(name,socket):
   a=node("ShaderNodeAttribute",name);a.attribute_name=name;a.attribute_type="GEOMETRY";return a.outputs[socket]
  def noise(v,scale,detail,rough,label):
   n=node("ShaderNodeTexNoise",label);n.noise_dimensions="3D";bind(n.inputs["Vector"],v)
   n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough
   return n
  def maps(v,l,h,label):
   n=node("ShaderNodeMapRange",label);n.clamp=True;n.interpolation_type="SMOOTHERSTEP";bind(n.inputs["Value"],v)
   n.inputs["From Min"].default_value=l;n.inputs["From Max"].default_value=h;return n.outputs["Result"]
  def ramp(v,tones,label):
   n=node("ShaderNodeValToRGB",label);c=n.color_ramp
   for i,(at,col) in enumerate(zip((.18,.52,.83),tones)):
    e=c.elements[i] if i<2 else c.elements.new(at);e.position=at;e.color=srgb(col)
   bind(n.inputs[0],v);return n.outputs["Color"]
  def color_mix(t,a,b,label):
   q=node("ShaderNodeMixRGB",label);q.blend_type="MIX";bind(q.inputs[0],t);bind(q.inputs[1],a);bind(q.inputs[2],b);return q.outputs[0]
  p=node("ShaderNodeBsdfPrincipled","Non-glossy species bark");out=node("ShaderNodeOutputMaterial","Editable wood output");bind(out.inputs["Surface"],p.outputs["BSDF"])
  rest=attr(P,"Vector");d=V("NORMALIZE",attr(D,"Vector"),label="Actual growth-axis direction")
  born=attr(A,"Fac");age=node("ShaderNodeValue","Persistent structural growth age, not seasons")
  f=age.outputs[0].driver_add("default_value");driver=f.driver;driver.type="SCRIPTED";v=driver.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Growth age"]';driver.expression="v"
  mature=maps(M("SUBTRACT",age.outputs[0],born,"Local tissue age"),*cfg["age"],"Young tissue stays smooth")
  parallel=V("SCALE",d,V("DOT_PRODUCT",rest,d),"Axial component")
  perp=V("SUBTRACT",rest,parallel,"Transverse physical position")
  fg=V("ADD",V("SCALE",perp,cfg["cross"]),V("SCALE",parallel,cfg["along"]),"Longitudinal ridges in actual wood direction")
  warp=noise(rest,3.7,2.2,.62,"Slow irregular cambial grain warp")
  field=V("ADD",fg,V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5)),.73),"No regular polygonal bark cells")
  layer=noise(field,1.,2.5,.57,"Soft irregular axial fissure field")
  tint=noise(rest,4.8,2.9,.66,"Grey-brown broad tonal variation")
  tree_tone=ramp(tint.outputs["Fac"],cfg["tones"],"Botanical mature bark tones")
  youth=color_mix(.10,srgb(cfg["young"]),tree_tone,"Smooth grey juvenile wood")
  old=color_mix(mature,youth,tree_tone,"Actual tissue aging")
  ridge=maps(layer.outputs["Fac"],.24,.45,"Variable shallow longitudinal fissures")
  dark=M("MULTIPLY",mature,M("MULTIPLY",M("SUBTRACT",1.,ridge),cfg["shade"]),"Limited mature shadow pigment, no black cracks")
  bind(p.inputs["Base Color"],color_mix(dark,old,srgb(cfg["fiss"]),"Subtle age-dependent bark pigment"))
  # Moderate shallow normal relief in metres, not raised slab geometry.
  b0=node("ShaderNodeBump","Directional shallow cambial fissures");b0.inputs["Distance"].default_value=cfg["relief"];bind(b0.inputs["Strength"],M("MULTIPLY",mature,.30));bind(b0.inputs["Height"],ridge)
  micro=noise(rest,76.0,2.0,.57,"Fine grain and weathered pores")
  b1=node("ShaderNodeBump","Fine surface, even smooth nursery tissue");b1.inputs["Distance"].default_value=cfg["fine"];bind(b1.inputs["Strength"],M("ADD",.06,M("MULTIPLY",mature,.12)));bind(b1.inputs["Height"],micro.outputs["Fac"]);bind(b1.inputs["Normal"],b0.outputs["Normal"]);bind(p.inputs["Normal"],b1.outputs["Normal"])
  r0,r1=cfg["rough"];bind(p.inputs["Roughness"],M("ADD",r0,M("MULTIPLY",mature,r1-r0)))
  mat.diffuse_color=srgb(cfg["tones"][1])
  need(not any(n.bl_idname=="ShaderNodeTexVoronoi" for n in nt.nodes),"no prior slab-cell noise")
