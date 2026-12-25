"""Local near-root loam after the two actual r2 native art rejections.

No camera-distance-driven pigment trick, external bitmap, fake stones, moved
terrain, or decorative soil cap. The exact existing authored grade and far
meadow/haze remain. Only near-root material inputs are blended through a broad
irregular metre-space patch. Native source-only operation, no launch/save.
"""
from __future__ import annotations
import inspect,hashlib,json
import numpy as np
from grounded_bark import srgb
import author_grounded_cambial as prior
GROUND="Continuous textured near soil through far meadow"
MAT="Layered dry soil and broken meadow haze"
PREFIX="Grounded loam | "
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def protected_except_soil(scene,wood):
 s=inspect.getsource(prior.protected_scene)
 def rep(a,b):
  nonlocal s
  need(s.count(a)==1,"exact old protected scene source anchor");s=s.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_soil(s,wood):")
 # Include *all* original woody materials, excluding only this exact targeted
 # ground material graph. Ground object geometry and material slot stay hashed.
 rep(" excluded={m.name for m in wood.data.materials}"," excluded={SOIL_MATERIAL}")
 ns=dict(vars(prior),SOIL_MATERIAL=MAT);exec(compile(s,"exact_protection_except_existing_soil_shader.py","exec"),ns)
 return ns["protected_soil"](scene,wood)
def apply_near_loam(scene,kind,expected_prior_sha):
 import bpy
 need(kind in ("ginkgo","sweetgum"),"only original two species")
 src=prior.Path(bpy.data.filepath).resolve();need(prior.sha(src)==expected_prior_sha,"independently bound exact accepted predecessor required")
 frame=scene.frame_current;scene.frame_set(frame);bpy.context.view_layer.update()
 wood=scene.objects[prior.TREE];soil=scene.objects[GROUND];need(soil.type=="MESH" and len(soil.data.materials)==1 and soil.data.materials[0].name==MAT,"only exact existing same terrain shader")
 mat=soil.data.materials[0];nt=mat.node_tree;need(mat.use_nodes and not any(q.label.startswith(PREFIX) for q in nt.nodes),"fresh additive loam network only")
 before=protected_except_soil(scene,wood);original_graph=hashlib.sha256(json.dumps(prior.ngraph(nt),sort_keys=True,separators=(",",":")).encode()).hexdigest()
 M=[q for q in nt.nodes if q.bl_idname=="ShaderNodeBsdfPrincipled"];B=[q for q in nt.nodes if q.bl_idname=="ShaderNodeBump"];T=[q for q in nt.nodes if q.bl_idname=="ShaderNodeTexCoord"];F=[q for q in nt.nodes if q.bl_idname=="ShaderNodeEmission"]
 need(len(M)==len(B)==len(T)==len(F)==1,"exact existing original soil shader, no hidden material or new ground")
 p,old_bump,tex=M[0],B[0],T[0]
 need(len(p.inputs["Base Color"].links)==1 and len(old_bump.inputs["Height"].links)==1 and len(p.inputs["Normal"].links)==1 and p.inputs["Normal"].links[0].from_node==old_bump and not p.inputs["Roughness"].is_linked,"exact original ground input topology")
 old_color=p.inputs["Base Color"].links[0].from_socket;old_height=old_bump.inputs["Height"].links[0].from_socket;old_rough=float(p.inputs["Roughness"].default_value)
 old_bump_params=(float(old_bump.inputs["Strength"].default_value),float(old_bump.inputs["Distance"].default_value));need(old_bump_params[0]>0 and old_bump_params[1]>0,"existing physical ground relief")
 old_nodes={n.name for n in nt.nodes}
 def node(t,label):
  n=nt.nodes.new(t);n.label=PREFIX+label;n.location=(300+(len(nt.nodes)//7)*180,-250-(len(nt.nodes)%7)*130);return n
 def bind(q,v):
  if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,q)
  else:q.default_value=v
 def m(op,a,b=None):
  n=node("ShaderNodeMath",op);n.operation=op;bind(n.inputs[0],a)
  if b is not None:bind(n.inputs[1],b)
  return n.outputs[0]
 def noise(scale,detail,r,label):
  n=node("ShaderNodeTexNoise",label);n.noise_dimensions="3D";bind(n.inputs["Vector"],tex.outputs["Object"]);n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=r
  return n.outputs["Fac"]
 def smooth(v,l,h,label):
  n=node("ShaderNodeMapRange",label);n.clamp=True;n.interpolation_type="SMOOTHERSTEP";bind(n.inputs["Value"],v);n.inputs["From Min"].default_value=l;n.inputs["From Max"].default_value=h;return n.outputs["Result"]
 def ramp(v,cols,label):
  n=node("ShaderNodeValToRGB",label)
  for i,(z,c) in enumerate(zip((.16,.48,.82),cols)):
   e=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(z);e.position=z;e.color=srgb(c)
  bind(n.inputs[0],v);return n.outputs["Color"]
 def colors(v,a,b,label,mode="MIX"):
  n=node("ShaderNodeMixRGB",label);n.blend_type=mode;bind(n.inputs[0],v);bind(n.inputs[1],a);bind(n.inputs[2],b);return n.outputs["Color"]
 def scalar_mix(a,b,t):return m("ADD",m("MULTIPLY",a,m("SUBTRACT",1.,t)),m("MULTIPLY",b,t))
 # Actual fixed ground-space location: texture does not follow viewpoint,
 # wind, growth or camera zoom. Break up the near-root boundary irregularly.
 radial=node("ShaderNodeVectorMath","Distance from rooted specimen");radial.operation="LENGTH";bind(radial.inputs[0],tex.outputs["Object"])
 outline=noise(.75,2.0,.65,"Irregular transition into existing far meadow")
 near=m("SUBTRACT",1.,smooth(m("ADD",radial.outputs["Value"],m("MULTIPLY",m("SUBTRACT",outline,.5),1.4)),3.0,6.2,"Continuous root-zone loam transition"))
 patch=noise(2.5,3.0,.68,"Metre-scale irregular moisture and earth patches")
 grain=noise(82.,2.0,.64,"Centimetric fine heterogeneous earth granules")
 medium=noise(19.,2.5,.66,"Small crumb structure")
 moss=noise(3.8,2.1,.62,"Scattered restrained botanical green")
 basecols=((88,73,57),(116,98,76),(151,129,100)) if kind=="ginkgo" else ((92,72,53),(123,99,75),(158,132,99))
 earth=ramp(patch,basecols,"Grey-brown and ochre loam instead of uniform olive fabric")
 living=ramp(medium,((79,85,53),(99,105,69),(130,132,89)),"Subtle existing grassy soil patches")
 mixed=colors(m("MULTIPLY",smooth(moss,.56,.79,"Small discontinuous vegetated patches"),.48),earth,living,"Natural irregular green/earth variation")
 gray=ramp(grain,((177,171,159),(219,211,194),(252,245,232)),"Dry fine mineral pigment variation")
 detailed=colors(.36,mixed,gray,"Soft fine earth color breakup","MULTIPLY")
 crumb=m("ADD",m("MULTIPLY",grain,.63),m("MULTIPLY",medium,.37))
 # Preserve original farther bump but keep local fine soil relief genuinely
 # millimetric at the actual portrait scale, not inflated rock-scale noise.
 h=m("ADD",.5,m("MULTIPLY",m("SUBTRACT",crumb,.5),.34))
 rough=m("ADD",.83,m("MULTIPLY",grain,.145))
 # Remove precisely the existing target links; old input graphs remain and
 # are the exact far contribution. No nested bump or terrain displacement.
 nt.links.remove(p.inputs["Base Color"].links[0]);nt.links.remove(old_bump.inputs["Height"].links[0])
 bind(p.inputs["Base Color"],colors(near,old_color,detailed,"Exact far source; physical local loam"))
 bind(old_bump.inputs["Height"],scalar_mix(old_height,h,near))
 bind(p.inputs["Roughness"],scalar_mix(old_rough,rough,near))
 need(set(old_nodes)<{n.name for n in nt.nodes} and sum(n.bl_idname=="ShaderNodeBump" for n in nt.nodes)==1 and p.inputs["Normal"].links[0].from_node==old_bump and old_bump_params==(float(old_bump.inputs["Strength"].default_value),float(old_bump.inputs["Distance"].default_value)),"original terrain normal strength, atmosphere and all old nodes retained")
 need(protected_except_soil(scene,wood)==before and prior.sha(src)==expected_prior_sha,"original geometry, roots, grass, camera, clocks, sky and other material graphs unchanged")
 return {"schema":"anuxeve.rare-trees.local-root-loam-operation.v1","species":kind,"native_predecessor_sha256":expected_prior_sha,"protected_except_soil_sha256":before,"original_ground_graph_sha256":original_graph,"new_ground_graph_sha256":hashlib.sha256(json.dumps(prior.ngraph(nt),sort_keys=True,separators=(",",":")).encode()).hexdigest(),"scope":"Exact old terrain mesh and far haze retained; only fixed irregular metre-local root-zone color/normal-height input and roughness blended. No native author, new visual proof, app integration or transfer from this source operation."}
