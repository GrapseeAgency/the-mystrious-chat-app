"""Species-specific metric curvilinear bark field for the exact old wood.
Actual r3 optics showed blotchy gray broad pigment, not living longitudinal
furrows. The prior global position projection twisted through curved axes.
Use authentic original native ring centers, normal section radius and physical
centerline length; exact existing collars blend parent/child charts. One
shallow native bump and age-tied longitudinal pigment, no bark image, camera
trick, fake polygons or change to the small twig/short-shoot materials.
"""
from __future__ import annotations
import hashlib
import numpy as np
from grounded_bark import unit,srgb,A
RAD="living_bark_radial_metres";AX="living_bark_axial_metres"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def ring_frame(a,dense,meta,adult):
 o=meta["offset"][a["id"]];r=a["rings"];s=a["sides"]
 ids=np.asarray(dense[o:o+r*s],dtype=np.int32).reshape(r,s);mask=ids>=0;cent=np.zeros((r,3),dtype=np.float64);known=np.zeros(r,dtype=bool);pairs=[]
 for j in range(r):
  row=ids[j];ok=mask[j];q=adult[row[ok]].astype(np.float64)
  if len(q)==s:
   cent[j]=q.mean(0);known[j]=True;pairs.append(s//2)
  elif s%2==0:
   m=ok[:s//2]&ok[s//2:];count=int(m.sum());pairs.append(count)
   # Remaining ring-loop points around branch socket can be one-sided.
   # Surviving opposite pairs give existing physical center estimates rather
   # than simply dragging the wood axis toward uncut parent-ring vertices.
   if count>=2:
    cent[j]=(.5*(adult[row[:s//2][m]].astype(np.float64)+adult[row[s//2:][m]].astype(np.float64))).mean(0);known[j]=True
  else:
   pairs.append(0)
   if len(q)>=max(3,s-2):cent[j]=q.mean(0);known[j]=True
 good=np.flatnonzero(known)
 if not len(good):
  for j in range(r):
   if mask[j].any():cent[j]=adult[ids[j,mask[j]]].astype(np.float64).mean(0);known[j]=True
  good=np.flatnonzero(known)
 need(len(good)>0,"actual original source axis survived")
 if len(good)!=r:
  for k in range(3):cent[:,k]=np.interp(np.arange(r),good,cent[good,k])
 d=np.gradient(cent,axis=0)
 f=(0.,0.,1.) if a["order"]==0 else (np.cos(a["angle"]),np.sin(a["angle"]),-.18 if a["order"]==-1 else a["rise"])
 d[np.linalg.norm(d,axis=1)<1e-8]=unit(f)
 d=unit(d);along=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))]
 return ids,mask,cent,d,along,pairs
def fields(meta,dense,off,flat,roles,adult):
 # Only existing material roles trunk/root and primary/secondary scaffold
 # consume this chart. Cover their actual native shared face vertices,
 # including the first recorded collar into the smaller original branch.
 nv=len(adult);active=np.zeros(nv,dtype=bool);act_faces=roles<2
 active[np.asarray(flat)[np.repeat(act_faces,np.diff(off))]]=True
 radial=np.zeros((nv,3),np.float32);ax=np.zeros(nv,np.float32);assigned=np.zeros(nv,dtype=bool)
 fs={};axes=meta["axes"]
 # Exact face incidence determines required charts. Original source hierarchy
 # can attach an order-4 fine axis directly to a primary scaffold, and a
 # material-1 annulus can include its first native vertex loop. Preserve
 # that real geometry and cover only the parent/child chart closure.
 selected=set()
 for a in axes:
  i=a["id"];o=meta["offset"][i];rows=[dense[o:o+a["rings"]*a["sides"]]]
  rows.extend(dense[j:j+a["sides"]] for j in meta["collar_offsets"][i])
  ix=np.concatenate(rows);ix=ix[ix>=0]
  if np.any(active[ix]):selected.add(i)
 for i in tuple(selected):
  p=axes[i]["parent"]
  while p>=0:selected.add(p);p=axes[p]["parent"]
 def put(z,R,S):
  z=np.asarray(z,dtype=np.int32);need(len(z)==len(np.unique(z)) and not np.any(assigned[z]),"exact unique actual original chart vertex")
  radial[z]=np.asarray(R,dtype=np.float32);ax[z]=np.asarray(S,dtype=np.float32);assigned[z]=True
 for a in axes:
  i=a["id"];order=a["order"]
  if i not in selected:continue
  # Exact face-incidence chart closure only. Later unrelated twig and
  # short-shoot material graphs are not changed.
  ids,mask,C,D,L,pairs=ring_frame(a,dense,meta,adult)
  if i==0:offset=0.;par_i=None
  else:
   p=a["parent"];need(p in fs,"actual original parent chart before child")
   pc,pd,pl,poffset=fs[p];par_i=int(np.argmin(np.linalg.norm(pc-C[0],axis=1)))
   offset=float(pl[par_i]+poffset+np.linalg.norm(pc[par_i]-C[0]))
  fs[i]=(C,D,L,offset)
  for j in range(len(C)):
   z=ids[j,mask[j]];u=adult[z].astype(np.float64)-C[j];h=u@D[j]
   put(z,u-h[:,None]*D[j],offset+L[j]+h)
  if i==0:continue
  p=a["parent"];pc,pd,pl,poffset=fs[p]
  cs=meta["collar_offsets"][i]
  for j,o in enumerate(cs):
   z=np.asarray(dense[o:o+a["sides"]],dtype=np.int32);z=z[z>=0];u=adult[z].astype(np.float64)
   parent_vec=u-pc[par_i];child_vec=u-C[0]
   ph=parent_vec@pd[par_i];ch=child_vec@D[0]
   pr=parent_vec-ph[:,None]*pd[par_i];cr=child_vec-ch[:,None]*D[0]
   t=(.16,.64)[j] if len(cs)==2 else .5
   R=(1-t)*pr+t*cr;S=(1-t)*(poffset+pl[par_i]+ph)+t*(offset+ch)
   put(z,R,S)
 need(np.all(assigned[active]) and np.all(np.isfinite(radial)) and np.all(np.isfinite(ax)),"actual original role0/1 vertex coverage and finite physical local charts")
 w={"active_native_material_faces":int(act_faces.sum()),"covered_active_native_vertices":int(active.sum()),"source_assigned_existing_vertices":int(assigned.sum()),"exact_existing_original_scaffold_axes":len(fs),"maximum_chart_radius_m":float(np.max(np.linalg.norm(radial[active],axis=1))),"actual_axial_m_range":[float(ax[active].min()),float(ax[active].max())],
    "radial":{"bytes":radial.nbytes,"sha256":digest(radial)},"axial":{"bytes":ax.nbytes,"sha256":digest(ax)},"scope":"Actual source ring-based physical radius and centerline arc station plus existing collar blend. Material charts physically follow authored tissue; arbitrary subpixel bark texture and photorealism await actual native optics."}
 return (radial,ax),w
# Species differentiation is morphology-led. These are chosen art scales in
# metres, not measurements of a particular specimen. Narrow, deep longitudinal
# older Sweetgum ridges versus gray-brown fissured Ginkgo with finer shoulders.
# https://research.fs.usda.gov/feis/species-reviews/liqsty
# https://plants.ces.ncsu.edu/plants/liquidambar-styraciflua/
# https://arboretum.harvard.edu/plant-bios/ginkgo/
# https://plants.ces.ncsu.edu/plants/ginkgo-biloba/common-name/ginkgo/
PALETTE={
 "ginkgo":[{"young":(145,138,127),"tones":((126,118,107),(140,131,119),(152,143,130)),"fiss":(78,72,65),"cross":63.,"along":4.8,"fine_cross":154.,"fine_along":24.,"warp":.50,"bump":.0051,"strength":.60,"shade":.44,"age":(.065,.54),"rough":(.70,.86)},
 {"young":(144,133,117),"tones":((122,112,99),(138,126,110),(150,137,119)),"fiss":(85,74,63),"cross":77.,"along":6.4,"fine_cross":178.,"fine_along":30.,"warp":.43,"bump":.0033,"strength":.49,"shade":.36,"age":(.055,.40),"rough":(.68,.84)}],
 "sweetgum":[{"young":(147,130,109),"tones":((118,101,85),(140,121,101),(153,133,111)),"fiss":(70,57,45),"cross":44.,"along":3.0,"fine_cross":119.,"fine_along":17.,"warp":.61,"bump":.0075,"strength":.68,"shade":.56,"age":(.065,.55),"rough":(.72,.89)},
 {"young":(148,126,103),"tones":((122,104,85),(141,121,100),(153,132,109)),"fiss":(79,63,51),"cross":59.,"along":4.2,"fine_cross":144.,"fine_along":22.,"warp":.49,"bump":.0046,"strength":.56,"shade":.46,"age":(.055,.43),"rough":(.69,.87)}]}
def build(wood,scene,species,coord):
 import bpy
 mesh=wood.data;R,U=coord;need(R.shape==(len(mesh.vertices),3) and U.shape==(len(mesh.vertices),),"exact existing native ring chart dimensions")
 for n,kind,v in ((RAD,"FLOAT_VECTOR",R),(AX,"FLOAT",U)):
  need(n not in mesh.attributes,"fresh separate curvilinear material fields")
  at=mesh.attributes.new(name=n,type=kind,domain="POINT");pr="vector" if kind=="FLOAT_VECTOR" else "value";at.data.foreach_set(pr,np.asarray(v,dtype=np.float32).reshape(-1))
  tmp=np.empty(v.size,np.float32);at.data.foreach_get(pr,tmp);need(np.array_equal(tmp,v.reshape(-1)),"actual exact persisted real chart")
 for role,p in enumerate(PALETTE[species]):
  mat=mesh.materials[role];need(mat and mat.use_nodes and mat.name.startswith(f"Historical wood {role} |"),"actual existing role0/1 only")
  t=mat.node_tree;t.animation_data_clear();t.nodes.clear()
  def node(k,label):
   n=t.nodes.new(k);n.label=label;n.location=((len(t.nodes)//7)*210,-(len(t.nodes)%7)*165);return n
  def set_(sock,v):
   if isinstance(v,bpy.types.NodeSocket):t.links.new(v,sock)
   else:sock.default_value=v
  def attr(name,port):
   n=node("ShaderNodeAttribute",name);n.attribute_name=name;n.attribute_type="GEOMETRY";return n.outputs[port]
  def M(op,x,y,label):
   n=node("ShaderNodeMath",label);n.operation=op;set_(n.inputs[0],x);set_(n.inputs[1],y);return n.outputs[0]
  def V(op,x,y,label):
   n=node("ShaderNodeVectorMath",label);n.operation=op;set_(n.inputs[0],x);set_(n.inputs["Scale"] if op=="SCALE" else n.inputs[1],y);return n.outputs["Vector"]
  def N(v,w,detail,rough,label):
   n=node("ShaderNodeTexNoise",label);n.noise_dimensions="4D";set_(n.inputs["Vector"],v);set_(n.inputs["W"],w);n.inputs["Scale"].default_value=1.;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough;return n
  def map_(v,lo,hi,label):
   n=node("ShaderNodeMapRange",label);n.clamp=True;n.interpolation_type="SMOOTHERSTEP";set_(n.inputs["Value"],v);n.inputs["From Min"].default_value=lo;n.inputs["From Max"].default_value=hi;return n.outputs["Result"]
  def mix(v,x,y,label):
   n=node("ShaderNodeMixRGB",label);n.blend_type="MIX";set_(n.inputs[0],v);set_(n.inputs[1],x);set_(n.inputs[2],y);return n.outputs[0]
  def ramp(v,palette,label):
   n=node("ShaderNodeValToRGB",label);r=n.color_ramp
   for j,(x,c) in enumerate(zip((.18,.50,.82),palette)):
    e=r.elements[j] if j<2 else r.elements.new(x);e.position=x;e.color=srgb(c)
   set_(n.inputs[0],v);return n.outputs["Color"]
  R=attr(RAD,"Vector");U=attr(AX,"Fac");born=attr(A,"Fac")
  age=node("ShaderNodeValue","Persistent structural tissue age")
  dr=age.outputs[0].driver_add("default_value").driver;dr.type="SCRIPTED";v=dr.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Growth age"]';dr.expression="v"
  mature=map_(M("SUBTRACT",age.outputs[0],born,"Actual local wood age"),*p["age"],"Smooth young tissue; older genuine fissures")
  warp=N(V("SCALE",R,p["cross"]*.27,"Slow transverse curvature"),M("MULTIPLY",U,p["along"]*.58,"Slow axial curvature"),1.2,.63,"Small irregular branch-grain warp")
  radial=V("ADD",V("SCALE",R,p["cross"],"True transverse physical distance"),V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5),"Centered curvature"),p["warp"],"Modest grain warping"),"Unwrapped seam-free ring grain")
  ridge_noise=N(radial,M("MULTIPLY",U,p["along"],"Longitudinal physical growth progress"),1.55,.58,"Long narrow natural bark furrow field")
  f=ridge_noise.outputs["Fac"]
  shoulders=map_(f,.31,.68,"Rounded longitudinal ridges")
  deep=M("POWER",M("SUBTRACT",1.,map_(f,.28,.46,"Narrow recessed irregular furrows"),"Low natural groove"),1.4,"Deepest narrow fissures, never broad pigment blotch")
  interrupt=map_(warp.outputs["Fac"],.29,.71,"Actual irregular interrupted longitudinal grain")
  cracks=M("MULTIPLY",deep,M("ADD",.51,M("MULTIPLY",interrupt,.49,"Variable fissure length"),"Continuous nonuniform furrows"),"Living lengthwise fissures")
  micro=N(V("SCALE",R,p["fine_cross"],"Fine local ring grain"),M("MULTIPLY",U,p["fine_along"],"Fine axial grain"),1.3,.59,"Fine bark fibers and pores")
  micro_v=map_(micro.outputs["Fac"],.32,.69,"Shallow fine grain")
  bark=ramp(shoulders,p["tones"],"Species-specific grey-brown longitudinal ridge tissue")
  color=mix(mature,srgb(p["young"]),bark,"Physical tissue age pigment without isotropic stains")
  shade=M("ADD",M("MULTIPLY",cracks,p["shade"],"Only true fissure localized darker pigment"),M("MULTIPLY",M("SUBTRACT",1.,micro_v,"Fine grain shade"),.045,"Moderate fine texture"),"Fissure and fine texture pigment")
  pbr=node("ShaderNodeBsdfPrincipled","Native weathered wood");out=node("ShaderNodeOutputMaterial","Editable original wood output");set_(out.inputs["Surface"],pbr.outputs["BSDF"])
  set_(pbr.inputs["Base Color"],mix(M("MULTIPLY",mature,shade,"Local mature fissures"),color,srgb(p["fiss"]),"True longitudinal age-dependent pigment"))
  height=M("SUBTRACT",M("ADD",M("MULTIPLY",shoulders,.76,"Broad natural ridges"),M("MULTIPLY",micro_v,.12,"Fine fibrous height"),"Ridge and pores"),M("MULTIPLY",cracks,.57,"Recessed physical narrow furrow"),"Continuous real-scale bark height")
  bump=node("ShaderNodeBump","One millimetric wood relief");bump.inputs["Distance"].default_value=p["bump"];set_(bump.inputs["Height"],height);set_(bump.inputs["Strength"],M("ADD",.065,M("MULTIPLY",mature,p["strength"],"Mature relief"),"Quiet young bark relief"));set_(pbr.inputs["Normal"],bump.outputs["Normal"])
  lo,hi=p["rough"];set_(pbr.inputs["Roughness"],M("ADD",lo,M("MULTIPLY",mature,hi-lo,"Tissue weathering"),"Natural bark roughness"))
  mat.diffuse_color=srgb(p["tones"][1])
  need(sum(n.bl_idname=="ShaderNodeBump" for n in t.nodes)==1 and sum(n.bl_idname=="ShaderNodeTexNoise" for n in t.nodes)==3 and not any(n.bl_idname=="ShaderNodeTexVoronoi" for n in t.nodes),"one bounded physical bark relief, no fake cellular slabs or imported pixels")
