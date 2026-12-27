#!/usr/bin/env python3
"""Source-only Blender material helpers for organic Fagus ground habitat.
Copy existing material first. Actual terrain geometry, grade, existing
grass silhouettes and seasonal keys remain exact. Packed generated atlas
has no external texture dependency. No true displacement. No native import
or execution at module import.
"""
def need(c,m):
 if not c:raise RuntimeError(m)
def node(t,typ,label):
 q=t.nodes.new(typ);q.label=label;return q
def wire(t,q,s,v):
 if hasattr(v,'is_output'):t.links.new(v,q.inputs[s])
 else:q.inputs[s].default_value=v
def mix(t,w,a,b,label):
 q=node(t,'ShaderNodeMixRGB',label);q.blend_type='MIX';wire(t,q,0,w);wire(t,q,1,a);wire(t,q,2,b);return q.outputs[0]
def noise(t,coord,scale,detail,rough,label):
 q=node(t,'ShaderNodeTexNoise',label);wire(t,q,'Vector',coord);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;return q.outputs['Fac']
def ramp(t,fac,lin,stops,label):
 q=node(t,'ShaderNodeValToRGB',label);q.color_ramp.elements[0].position=stops[0][0];q.color_ramp.elements[0].color=lin(stops[0][1]);q.color_ramp.elements[1].position=stops[-1][0];q.color_ramp.elements[1].color=lin(stops[-1][1])
 for f,c in stops[1:-1]:q.color_ramp.elements.new(f).color=lin(c)
 wire(t,q,'Fac',fac);return q.outputs['Color']
def add_soil_material(mat,atlas,extent,lin):
 t=mat.node_tree;p=[q for q in t.nodes if q.bl_idname=='ShaderNodeBsdfPrincipled'];need(len(p)==1,'actual original terrain dielectric');p=p[0];color=list(p.inputs['Base Color'].links);normal=list(p.inputs['Normal'].links);need(len(color)==len(normal)==1,'actual original soil color and normal inputs')
 oldcol=color[0].from_socket;oldnorm=normal[0].from_socket;oldbumps=[q for q in t.nodes if q.bl_idname=='ShaderNodeBump'];need(oldbumps and not any(q.inputs['Distance'].is_linked for q in oldbumps),'actual existing original terrain bumps can be restrained on copy only')
 # Existing soil bump scale was too broad at root macro. Preserve old
 # original material source, temper coarse bump in new material copy.
 for q in oldbumps:q.inputs['Distance'].default_value*=.44
 geo=node(t,'ShaderNodeNewGeometry','Actual unchanged terrain shading world location');world=geo.outputs['Position']
 plus=node(t,'ShaderNodeVectorMath','Actual local grade atlas origin');plus.operation='ADD';wire(t,plus,0,world);wire(t,plus,1,(extent,extent,0.))
 remap=node(t,'ShaderNodeVectorMath','Exact source atlas world extent');remap.operation='SCALE';wire(t,remap,0,plus.outputs[0]);remap.inputs['Scale'].default_value=1/(2*extent)
 tex=node(t,'ShaderNodeTexImage','Packed original-grade compressed Fagus old litter');tex.image=atlas;tex.extension='CLIP';tex.interpolation='Linear';wire(t,tex,'Vector',remap.outputs[0])
 base=mix(t,tex.outputs['Alpha'],oldcol,tex.outputs['Color'],'Soft actual terrain humus and compressed leaf pigment; no geometry')
 # Avoid rigid radial dirt/grass boundary and procedural cellular shapes.
 # Irregular real-world centimeter and millimeter granularity, muted.
 patch=noise(t,world,19.5,2.,.67,'Fagus irregular centimetric organic soil crumbs')
 pigment=ramp(t,patch,lin,[(.13,'534739'),(.43,'685640'),(.70,'7b654a'),(.86,'93795b')],'Weathered decomposed loam, no repeated geometric cells')
 base=mix(t,.18,base,pigment,'Uneven soil minerals and darker humus islands')
 fine=noise(t,world,175.,2.,.66,'Fagus real millimeter soil texture')
 bump=node(t,'ShaderNodeBump','Micro relief in material only; original grade untouched');bump.inputs['Distance'].default_value=.00065;bump.inputs['Strength'].default_value=.21;wire(t,bump,'Height',fine);wire(t,bump,'Normal',oldnorm)
 t.links.remove(color[0]);t.links.new(base,p.inputs['Base Color']);t.links.remove(normal[0]);t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 need(not any(o.inputs['Displacement'].is_linked for o in t.nodes if o.bl_idname=='ShaderNodeOutputMaterial'),'actual no true grade displacement')
def add_grass_material(mat,lin):
 t=mat.node_tree;p=[q for q in t.nodes if q.bl_idname=='ShaderNodeBsdfPrincipled'];tr=[q for q in t.nodes if q.bl_idname=='ShaderNodeBsdfTranslucent'];need(len(p)==len(tr)==1,'actual original grass material graph roles')
 p=p[0];tr=tr[0];sock=(p.inputs['Base Color'],tr.inputs['Color']);ln=[list(s.links) for s in sock];need(all(len(z)==1 for z in ln) and ln[0][0].from_socket==ln[1][0].from_socket,'actual same original individual blade/season color source')
 old=ln[0][0].from_socket;geo=node(t,'ShaderNodeNewGeometry','Actual unchanged grass world shading location')
 grain=noise(t,geo.outputs['Position'],5.5,2.,.67,'Fagus irregular shade patches across real grass blades');c=ramp(t,grain,lin,[(.14,'435039'),(.42,'566646'),(.70,'77845b'),(.89,'91946e')],'Quiet shaded grass from leaf sheath to old faded blade')
 out=mix(t,.15,old,c,'Modest nonuniform clump pigment, original rooted seasonal data retained')
 for s,l in zip(sock,ln):t.links.remove(l[0]);t.links.new(out,s)
