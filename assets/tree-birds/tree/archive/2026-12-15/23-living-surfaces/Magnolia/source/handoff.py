"""Blend the matched first-year lateral back into the exact inherited twig
surface during the last winter weeks, before its identical mesh hands back."""
import bpy

def palette(train):
    # Make a reusable node group of the new plain material's surface. No
    # output displacement or downstream shader exists on the small shoot.
    g=bpy.data.node_groups.new('Silver Skin • rind on the first lateral','ShaderNodeTree')
    g.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
    off=g.nodes.new('NodeGroupOutput')
    origin={}; drivers=[]
    for n in train.node_tree.nodes:
        if n.bl_idname=='ShaderNodeOutputMaterial':continue
        t=g.nodes.new(n.bl_idname);origin[n.name]=t;t.location=n.location;t.name=n.name;t.label=n.label
        for k in ('operation','attribute_name','attribute_type','blend_type','noise_dimensions','noise_type','normalize','voronoi_dimensions','feature','distance'):
            if hasattr(n,k) and hasattr(t,k):setattr(t,k,getattr(n,k))
        if hasattr(n,'color_ramp'):
            R=t.color_ramp;S=n.color_ramp;R.interpolation=S.interpolation
            assert len(S.elements)>=2
            for i,e in enumerate(S.elements):
                q=R.elements[i] if i<2 else R.elements.new(e.position)
                q.position=e.position;q.color=e.color
        for a,b in zip(n.inputs,t.inputs):
            if hasattr(a,'default_value') and hasattr(b,'default_value'):
                try:
                    b.default_value=a.default_value
                except (AttributeError,TypeError,ValueError):
                    pass
        if n.bl_idname=='ShaderNodeValue':
            orig=n.outputs[0];new=t.outputs[0]
            new.default_value=orig.default_value
            f=next(f for f in train.node_tree.animation_data.drivers if f.data_path==orig.path_from_id('default_value'))
            q=new.driver_add('default_value');q.driver.type=f.driver.type;q.driver.expression=f.driver.expression
    for l in train.node_tree.links:
        a=origin[l.from_node.name]
        p=next(i for i,x in enumerate(l.from_node.outputs)if x==l.from_socket)
        if l.to_node.bl_idname=='ShaderNodeOutputMaterial':
            g.links.new(a.outputs[p],off.inputs[0])
        else:
            b=origin[l.to_node.name]
            q=next(i for i,x in enumerate(l.to_node.inputs)if x==l.to_socket)
            g.links.new(a.outputs[p],b.inputs[q])
    return g

def seat(o,old,newgroup,slots):
    # The first winter is already brown well before the scene transits.
    # At the handoff the last 4 frames use the same old bark shader, no
    # authored geometry or branch motion is changed.
    M=old.copy();M.name=o.name+' • winter handoff';T=M.node_tree
    if T.animation_data and T.animation_data.action:
        T.animation_data.action=T.animation_data.action.copy()
    N=T.nodes;L=T.links
    out=next(n for n in N if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output)
    raw=out.inputs['Surface'].links[0].from_socket
    ins=N.new('ShaderNodeGroup');ins.node_tree=newgroup;ins.label='Branch-attached young cork';ins.location=(out.location.x-440,out.location.y-270)
    mx=N.new('ShaderNodeMixShader');mx.label='The same surface at the winter join';mx.location=(out.location.x-205,out.location.y)
    L.new(ins.outputs['Surface'],mx.inputs[1]);L.new(raw,mx.inputs[2]);L.new(mx.outputs[0],out.inputs['Surface'])
    for f,v in [(1093,0.),(1104,.08),(1118,.49),(1130,.94),(1140,1.)]:
        mx.inputs[0].default_value=v;mx.inputs[0].keyframe_insert(data_path='default_value',frame=f)
    for i in slots:o.data.materials[i]=M
    return M.name
