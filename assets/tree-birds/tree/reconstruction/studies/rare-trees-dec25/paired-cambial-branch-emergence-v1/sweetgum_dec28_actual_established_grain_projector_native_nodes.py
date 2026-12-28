"""Source-only native node composition for the actual physical Sweetgum
projector fields. Blender is not imported/launched here. Call with native
ShaderNodeTree nodes/links and a local metric coordinate socket.
The diagonal/off-diagonal vector attributes interpolate the symmetric
projector components linearly; unlike direction lerp, Q is sign invariant."""
def make_grain_projection(nodes,links,metric_position):
    def vector_socket(node_type,name,operation=None):
        n=nodes.new(node_type);n.label=name
        if operation is not None:n.operation=operation
        return n
    def attribute(name,label):
        a=vector_socket('ShaderNodeAttribute',label);a.attribute_name=name
        return a.outputs['Vector']
    def xyz(socket,label):
        n=vector_socket('ShaderNodeSeparateXYZ',label);links.new(socket,n.inputs['Vector'])
        return tuple(n.outputs[k] for k in ('X','Y','Z'))
    def combine(values,label):
        n=vector_socket('ShaderNodeCombineXYZ',label)
        for k,v in zip(('X','Y','Z'),values):links.new(v,n.inputs[k])
        return n.outputs['Vector']
    def dot(a,b,label):
        n=vector_socket('ShaderNodeVectorMath',label,'DOT_PRODUCT');links.new(a,n.inputs[0]);links.new(b,n.inputs[1])
        return n.outputs['Value']
    xx,yy,zz=xyz(attribute('source_grain_projector_diag','Actual physical grain Q diagonal'),'Qxx, Qyy, Qzz')
    xy,xz,yz=xyz(attribute('source_grain_projector_offdiag','Actual physical grain Q off-diagonal'),'Qxy, Qxz, Qyz')
    row0=combine((xx,xy,xz),'Symmetric Q row X')
    row1=combine((xy,yy,yz),'Symmetric Q row Y')
    row2=combine((xz,yz,zz),'Symmetric Q row Z')
    axial=combine((dot(metric_position,row0,'Actual projected X'),dot(metric_position,row1,'Actual projected Y'),dot(metric_position,row2,'Actual projected Z')),'Actual sign-invariant grain projection')
    cross=vector_socket('ShaderNodeVectorMath','Actual transverse skin coordinate','SUBTRACT')
    links.new(metric_position,cross.inputs[0]);links.new(axial,cross.inputs[1])
    return axial,cross.outputs['Vector']
