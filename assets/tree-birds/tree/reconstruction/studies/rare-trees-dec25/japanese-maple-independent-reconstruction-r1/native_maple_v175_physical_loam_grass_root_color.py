"""Actual naturally low-scale root grade cortex, damp loam material,
true physical microhabitat grains and young curved existing meadow blades.
Root-only source native patch helpers; no render or save here."""
import json,hashlib,math
from pathlib import Path
import numpy as np
from native_maple_v14_leaf_fields import *
def H(b):return hashlib.sha256(b).hexdigest()
def load(p,name,hkey):
 r=(p/'source-proof.json').read_bytes();q=json.loads(r);b=(p/name).read_bytes();assert q['actual_candidate_ready']and H(b)==q[hkey];return r,json.loads(b)
def mat(bpy,n,c,rough=.85):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.14;return m
def soil_and_root_material(bpy,S,clock):
 root=bpy.data.objects['Visible continuous wood with actual event caps'].data.materials[0];g=root.node_tree;p=g.nodes.get('Principled BSDF');old=p.inputs['Base Color'].links[0].from_socket
 geo=g.nodes.new('ShaderNodeNewGeometry');sep=g.nodes.new('ShaderNodeSeparateXYZ');link(g,geo.outputs['Position'],sep.inputs[0]);x,y,z=sep.outputs['X'],sep.outputs['Y'],sep.outputs['Z'];r=mathnode(g,'SQRT',mathnode(g,'ADD',multiply(g,x,x),multiply(g,y,y)));s=window(g,r,0.,.42)
 terrain=mathnode(g,'ADD',-.026,multiply(g,s,mathnode(g,'ADD',multiply(g,.025,multiply(g,mathnode(g,'SINE',mathnode(g,'ADD',multiply(g,1.47,x),multiply(g,.78,y))),mathnode(g,'COSINE',multiply(g,.9,y)))),multiply(g,.009,mathnode(g,'SINE',subtract(g,multiply(g,4.4,x),multiply(g,2.3,y)))))))
 h=subtract(g,z,terrain);a=g.nodes.new('ShaderNodeValue');clock_driver(a.outputs[0],clock,'Years');young=subtract(g,1.,window(g,a.outputs[0],.85,3.85));rootf=multiply(g,young,subtract(g,1.,window(g,h,.0008,.014)));mix=g.nodes.new('ShaderNodeMixRGB');mix.label='Actual young root tissue brown at existing shallow soil grade';link(g,rootf,mix.inputs[0]);link(g,old,mix.inputs[1]);mix.inputs[2].default_value=(.102,.076,.042,1);link(g,mix.outputs[0],p.inputs['Base Color'])
 soil=bpy.data.objects['Triangulated actual independent source grade'].data.materials[0];g=soil.node_tree;p=g.nodes.get('Principled BSDF');geo=g.nodes.new('ShaderNodeNewGeometry');v=geo.outputs['Position']
 def noise(scale,detail):
  n=g.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.72;link(g,v,n.inputs['Vector']);return n.outputs['Fac']
 broad=noise(32.,2.5);medium=noise(220.,2.8);micro=noise(950.,1.8);r=mathnode(g,'ADD',multiply(g,broad,.53),multiply(g,medium,.47));ramp=g.nodes.new('ShaderNodeValToRGB');ramp.label='Real metric damp loam aggregates and fine organic matter';ramp.color_ramp.elements[0].position=.11;ramp.color_ramp.elements[0].color=(.047,.031,.019,1);ramp.color_ramp.elements[1].position=.87;ramp.color_ramp.elements[1].color=(.125,.087,.047,1);ramp.color_ramp.elements.new(.48).color=(.079,.055,.031,1);link(g,r,ramp.inputs[0]);link(g,ramp.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.89;p.inputs['Specular IOR Level'].default_value=.13
 bump=g.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00045;bump.inputs['Strength'].default_value=.56;link(g,mathnode(g,'ADD',multiply(g,medium,.65),multiply(g,micro,.35)),bump.inputs['Height']);link(g,bump.outputs['Normal'],p.inputs['Normal'])
def install_microhabitat(bpy,S,clock,source):
 r,rows=load(source,'actual-seedling-microhabitat-source.json','actual_microhabitat_source_sha256');V=[];F=[];M=[];A={k:[]for k in ('id','local','start','end','depth')};mats=[];palette=sorted(set(tuple(x['actual_material_rgb'])for x in rows))
 for i,c in enumerate(palette):mats.append(mat(bpy,f'V175 actual damp loam mineral or organic grain {i}',c))
 for q in rows:
  j=len(V);v=q['actual_vertices'];f=q['actual_faces'];V.extend(v);F.extend(tuple(j+i for i in x)for x in f);M.extend([palette.index(tuple(q['actual_material_rgb']))]*len(f));n=len(v)
  for k,val in dict(id=q['id'],start=q['actual_burial_start_age'],end=q['actual_burial_end_age'],depth=q['actual_burial_depth_m']).items():A[k].extend([val]*n)
  A['local'].extend(range(n))
 o=geometry(bpy,S,'V175 actual physical seeded loam grain litter moss microhabitat',V,F,mats[0]);me=o.data
 for m in mats[1:]:me.materials.append(m)
 for f,j in zip(me.polygons,M):f.material_index=j;f.use_smooth=True
 for k,v in A.items():attr(me,'v175_loam_'+k,'INT'if k in ('id','local')else'FLOAT','POINT',v)
 g,geo,out,age,_=graph(bpy,o,clock,False);get=lambda k:field(g,'v175_loam_'+k,'FLOAT');progress=smooth(g,quotient(g,subtract(g,age,get('start')),mathnode(g,'MAXIMUM',1e-6,subtract(g,get('end'),get('start')))));sep=g.nodes.new('ShaderNodeCombineXYZ');link(g,multiply(g,-1.,multiply(g,get('depth'),progress)),sep.inputs['Z']);sp=g.nodes.new('GeometryNodeSetPosition');link(g,geo,sp.inputs['Geometry']);link(g,sep.outputs[0],sp.inputs['Offset']);link(g,delete(g,sp.outputs[0],mathnode(g,'GREATER_THAN',age,get('end')),'POINT'),out);S['actual_v175_microhabitat_source_receipt_sha256']=H(r);return o
def install_grass(bpy,S,clock,source):
 r,rows=load(source,'actual-curved-shade-grass-source.json','actual_source_mesh_sha256');old=bpy.data.objects['Sparse meadow diagnostic habitat'];old.hide_render=True;old.hide_set(True);V=[];F=[];M=[];A={k:[]for k in ('id','local','pivot')};mats=[mat(bpy,f'V175 actual softly curved meadow blade {i}',c,.76)for i,c in enumerate(((.070,.105,.034),(.094,.138,.047),(.055,.084,.025),(.120,.142,.053)))]
 for q in rows:
  j=len(V);v=q['actual_physical_blade_vertices'];f=q['actual_physical_faces'];V.extend(v);F.extend(tuple(j+i for i in x)for x in f);M.extend([q['actual_material_group']]*len(f));A['id'].extend([q['id']]*len(v));A['local'].extend(range(len(v)));A['pivot'].extend([q['actual_true_terrain_pivot']]*len(v))
 o=geometry(bpy,S,'V175 true small young curved original meadow grass anchors',V,F,mats[0]);me=o.data
 for m in mats[1:]:me.materials.append(m)
 for f,j in zip(me.polygons,M):f.material_index=j;f.use_smooth=True
 for k,v in A.items():attr(me,'v175_grass_'+k,'FLOAT_VECTOR'if k=='pivot'else'INT','POINT',v)
 g,geo,out,age,_=graph(bpy,o,clock,False);pivot=field(g,'v175_grass_pivot','FLOAT_VECTOR');p=g.nodes.new('GeometryNodeInputPosition').outputs[0];gain=mathnode(g,'ADD',.32,multiply(g,.68,window(g,age,.85,3.85)));pos=vector(g,'ADD',pivot,vector(g,'SCALE',vector(g,'SUBTRACT',p,pivot),gain));sp=g.nodes.new('GeometryNodeSetPosition');link(g,geo,sp.inputs['Geometry']);link(g,pos,sp.inputs['Position']);link(g,sp.outputs[0],out);S['actual_v175_curved_grass_source_receipt_sha256']=H(r);return o
