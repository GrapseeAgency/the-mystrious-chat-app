"""Round only the lamina. Leave the original stalk, vein, curves and all cages.
The material and the old blade coordinates describe what should be refined;
the new vertices are derived on demand in Blender, not baked."""
import bpy
D=bpy.data

def lamina_graph(material):
    g=D.node_groups.new('Clasp · Lamina along the living centre', 'GeometryNodeTree')
    g.is_modifier=True
    for side in ('INPUT','OUTPUT'):g.interface.new_socket(name='Leaf',in_out=side,socket_type='NodeSocketGeometry')
    n=g.nodes;wire=g.links.new
    def node(typ,name,x,y):
        o=n.new(typ);o.location=(x,y);o.label=name
        return o
    gi=node('NodeGroupInput','Original leaf and petiolules',-900,310)
    sep=node('GeometryNodeSeparateGeometry','Keep the stalk intact',-600,310);sep.domain='FACE'
    mat=node('GeometryNodeMaterialSelection','Only the blade tissue',-900,85)
    mat.inputs['Material'].default_value=material
    wire(gi.outputs[0],sep.inputs[0]);wire(mat.outputs[0],sep.inputs['Selection'])
    uv=node('GeometryNodeInputNamedAttribute','Original position along and across each leaflet',-900,-175)
    uv.data_type='FLOAT_VECTOR';uv.inputs['Name'].default_value='Mizue · blade'
    xyz=node('ShaderNodeSeparateXYZ','Pinna coordinates',-650,-162)
    wire(uv.outputs['Attribute'],xyz.inputs[0])
    def less(a,x,y,thr,note,abs=False):
        inp=a
        if abs:
            o=node('ShaderNodeMath','Either side of the midrib',x-222,y)
            o.operation='ABSOLUTE';wire(a,o.inputs[0]);inp=o.outputs[0]
        o=node('ShaderNodeMath',note,x,y);o.operation='LESS_THAN'
        wire(inp,o.inputs[0]);o.inputs[1].default_value=thr
        return o.outputs[0]
    ridge=less(xyz.outputs[1],-190,-490,.0021,'Seated along its own thin vein',True)
    base=less(xyz.outputs[0],-410,-125,.011,'Original line at the stalk')
    o=node('ShaderNodeMath','Do not move these stations',34,-95)
    o.operation='MAXIMUM';wire(ridge,o.inputs[0]);wire(base,o.inputs[1])
    sub=node('GeometryNodeSubdivisionSurface','Round only the free tissue',256,300)
    wire(sep.outputs['Selection'],sub.inputs['Mesh'])
    wire(o.outputs[0],sub.inputs['Vertex Crease'])
    sub.inputs['Level'].default_value=1
    # Boundary row follows the leaf's real contour; other components keep
    # their original object-space positions, topology and local shape keys.
    join=node('GeometryNodeJoinGeometry','Carry the unchanged rachis and fine veins',518,304)
    wire(sep.outputs['Inverted'],join.inputs[0]);wire(sub.outputs[0],join.inputs[0])
    out=node('NodeGroupOutput','Attached blade',743,305)
    wire(join.outputs[0],out.inputs[0])
    return g

def leaf_candidates(plant):
    materials=[m for m in D.materials if m.name.startswith(('06 · ','06B · '))]
    count={}
    for o in sorted(plant.all_objects,key=lambda q:q.name):
        if o.type!='MESH' or 'Leaflets' not in o or any(m.type in ('NODES','SUBSURF') and m.show_render for m in o.modifiers):continue
        assert o.data.attributes.get('Mizue · blade') is not None
        matches=[m for m in materials if m.name in o.data.materials]
        assert len(matches)==1,(o.name,matches)
        m=matches[0]
        if m.name not in count:count[m.name]=[lamina_graph(m),0]
        group,count_before=count[m.name]
        mod=o.modifiers.new('Clasp · Veins held, lamina rounded','NODES')
        mod.node_group=group;mod.show_viewport=False
        count[m.name][1]+=1
    assert sum(i for _,i in count.values())==566
    return count
