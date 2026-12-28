"""Material-only artist correction: identified actual adaxial lamina donor
normals, original phase and body tint, subtle paler abaxial body. Old
adaxial/dry appearance exactly retained; existing petiole/vein/cilia
material remains untouched. No measured cultivar optical constants claimed.
"""
import numpy as np
def facet_slots(tissue):
    return np.asarray(np.asarray(tissue)=='blade',dtype='<i4')
def factor(backfacing,dry,old=.68):
    if not 0<=dry<=1 or backfacing not in (0,1):raise ValueError('source age and actual side')
    return old*(1.-.5*backfacing*(1.-dry))
def build_lamina_material(existing,bp):
    """Prospective Blender adapter; called after existing material age bridge.
    Shared original image/phase keys remain intact; only copied blade
    material multiplies existing Body tint less on its true back face.
    Original vein/petiole material is never modified.
    """
    m=existing.copy();m.name=existing.name+' | true two-sided lamina'
    t=m.node_tree;mix=[n for n in t.nodes if n.bl_idname=='ShaderNodeMixRGB' and n.blend_type=='MULTIPLY' and abs(float(n.inputs[0].default_value)-.68)<1e-6 and len(n.inputs[2].links)==1 and n.inputs[2].links[0].from_node.bl_idname=='ShaderNodeVertexColor' and n.inputs[2].links[0].from_node.layer_name=='Body tint']
    info=[n for n in t.nodes if n.bl_idname=='ShaderNodeObjectInfo' and n.label=='Actual individual source leaf age weights R/G']
    if len(mix)!=1 or len(info)!=1 or mix[0].inputs[0].is_linked or len(info[0].outputs['Color'].links)!=1:raise ValueError('actual original leaf shader and age bridge required')
    mix=mix[0];sep=info[0].outputs['Color'].links[0].to_node
    if sep.bl_idname!='ShaderNodeSeparateColor':raise ValueError('actual original actor age RGB separator')
    geo=bp.node(t,'ShaderNodeNewGeometry',-1050,-630);geo.label='Actual qualified donor lamina side'
    def math(op,label,x,y):
        n=bp.node(t,'ShaderNodeMath',-750,-600);n.operation=op;n.label=label
        for i,v in enumerate((x,y)):
            if isinstance(v,(float,int)):n.inputs[i].default_value=v
            else:bp.link(t,v,n.inputs[i])
        return n.outputs[0]
    live=math('SUBTRACT','Actual living tissue age',1.,sep.outputs['Green'])
    side=math('MULTIPLY','Abaxial only while viable',geo.outputs['Backfacing'],live)
    loss=math('MULTIPLY','Artist paler lower-face tint strength',side,.34)
    weight=math('SUBTRACT','Preserve original upper and dry tint strengths',.68,loss)
    bp.link(t,weight,mix.inputs[0]);return m
def assign_lamina_material(mesh,old_material,lamina_material,tissues):
    if len(mesh.polygons)!=len(tissues) or len(mesh.materials)!=1 or mesh.materials[0]!=old_material:raise ValueError('actual original donor faces/material')
    mesh.materials.append(lamina_material);mesh.polygons.foreach_set('material_index',facet_slots(tissues))
