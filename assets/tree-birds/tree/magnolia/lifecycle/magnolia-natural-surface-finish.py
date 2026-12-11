"""Editable Blender surface materials for true original Magnolia geometry.
No displacement. No external textures. No model or camera transform changes.
"""
import json, re, sys
from pathlib import Path
import bpy

src,out,receipt=sys.argv[sys.argv.index('--')+1:]
if Path(out).exists() or Path(receipt).exists():raise ValueError('new output paths only')
bpy.ops.wm.open_mainfile(filepath=src,load_ui=False)
scene=bpy.context.scene
nodes_original={o.name:(len(o.data.vertices),tuple(tuple(x) for x in o.matrix_world))for o in scene.objects if o.type=='MESH'}
twigs=('oldBark','youngBark','flowerStalk','petiole')
flower=('outer','inner','innerBase','tip','center')
leaf=('young','summer','amber','gold','flush','dryOchre')
def prefix(m):
 return re.sub(r'\.\d{3}$','', m.name)
def role(name):
 if name in twigs:return 'wood'
 if name in flower:return 'tepal'
 if name=='bud':return 'casing'
 if any(name==kind or name.startswith(kind+'_') for kind in leaf):return 'blade'
 return None
def ramp(nodes, a,b, pa=.22,pb=.81):
 node=nodes.new("ShaderNodeValToRGB")
 x,y=node.color_ramp.elements
 x.position=pa;x.color=a;y.position=pb;y.color=b
 return node
def mult(color,s):
 return tuple(min(1,max(0,c*s)) for c in color[:3])+(1,)
changed={}
for m in bpy.data.materials:
 name=prefix(m);family=role(name)
 if not family:continue
 m.use_nodes=True;tree=m.node_tree;ns=tree.nodes;ls=tree.links
 bs=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
 output=next((n for n in ns if n.type=='OUTPUT_MATERIAL'),None)
 if not bs or not output:continue
 base=tuple(bs.inputs["Base Color"].default_value)
 geo=ns.new("ShaderNodeNewGeometry");geo.label="Actual surface positions"
 scale=ns.new("ShaderNodeVectorMath");scale.operation="MULTIPLY"
 scale.inputs[1].default_value=(1.12,1.12,.34) if family=="wood" else (1.,1.,1.)
 ls.new(geo.outputs["Position"],scale.inputs[0])
 tex=ns.new("ShaderNodeTexNoise");tex.noise_dimensions="3D";tex.inputs["Detail"].default_value=2.75
 tex.inputs["Scale"].default_value={"wood":83.0,"tepal":123.0,"blade":150.0,"casing":630.0}[family]
 ls.new(scale.outputs[0],tex.inputs["Vector"])
 cmin,cmax={"wood":(.83,1.11),"tepal":(.92,1.04),"blade":(.92,1.07),"casing":(.81,1.10)}[family]
 if name=="oldBark":
  ls0=(base[0]+base[1]+base[2])/3
  base=tuple(.78*x+.22*ls0 for x in base[:3])+(1.0,)
 pigment=ramp(ns,mult(base,cmin),mult(base,cmax))
 ls.new(tex.outputs["Fac"],pigment.inputs["Fac"]);ls.new(pigment.outputs["Color"],bs.inputs["Base Color"])
 bs.inputs["Roughness"].default_value={"wood":.78,"tepal":.60,"blade":.54,"casing":.82}[family]
 bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value={"wood":.24,"tepal":.11,"blade":.09,"casing":.19}[family]
 bump.inputs["Distance"].default_value={"wood":.00082,"tepal":.00016,"blade":.00013,"casing":.00020}[family]
 ls.new(tex.outputs["Fac"],bump.inputs["Height"]);ls.new(bump.outputs["Normal"],bs.inputs["Normal"])
 if family in ("tepal","blade"):
  transluc=ns.new("ShaderNodeBsdfTranslucent");ls.new(pigment.outputs["Color"],transluc.inputs["Color"])
  mix=ns.new("ShaderNodeMixShader");mix.inputs[0].default_value=.14 if family=="tepal" else .10
  ls.new(bs.outputs[0],mix.inputs[1]);ls.new(transluc.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],output.inputs["Surface"])
 changed[name]=family
smooth={}
for o in scene.objects:
 if o.type!="MESH" or o.name=="Neutral review ground":continue
 name=o.name
 for face in o.data.polygons:face.use_smooth=True
 smooth[name]=len(o.data.polygons)
result={o.name:(len(o.data.vertices),tuple(tuple(x) for x in o.matrix_world))for o in scene.objects if o.type=='MESH'}
if result!=nodes_original:raise RuntimeError("material changes must not touch geometry")
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
Path(receipt).write_text(json.dumps({'meshMatricesAndVerticesCountsUnchanged':True,'editedMaterials':changed,'softNormalMeshes':len(smooth),'smoothEdgesAlteredVertices':False,'geometryDisplacement':False,'usesExternalTexture':False,'archiveOnly':True},indent=2)+'\n')
