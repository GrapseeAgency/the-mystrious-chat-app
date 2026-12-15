"""A material-only surface progression from sap to concentric wood;
the axis and changing radius are still the existing living skeleton."""
def cane_layer(material,fine=False):
    n=material.node_tree.nodes;link=material.node_tree.links.new
    p=n['Principled BSDF'];x0,y0=p.location
    rgb=p.inputs['Base Color'].links[0].from_socket
    up=p.inputs['Normal'].links[0].from_socket
    age=next(a for a in n if a.label=='Set wood').outputs[0]
    tex=next(a for a in n if a.type=='ATTRIBUTE'and a.attribute_name=='Kioku • pith coordinates').outputs['Vector']
    def node(t,x,y,k):
        a=n.new('ShaderNode'+t);a.location=(x0+x*220,y0+y*197);a.label='Clasp · '+k;return a
    def port(a,b):
        if hasattr(a,'node'):link(a,b)
        else:b.default_value=a
    def op(kind,x,y,a,b,k):
        q=node('Math',x,y,k);q.operation=kind;port(a,q.inputs[0]);port(b,q.inputs[1]);return q.outputs[0]
    def f(x,y,co,v,detail,k):
        q=node('TexNoise',x,y,k)
        port(co,q.inputs['Vector']);q.inputs['Scale'].default_value=v
        q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=.641
        return q
    def diff(x,y,xyz,s,k):
        a=node('VectorMath',x,y,k);a.operation='MULTIPLY'
        port(xyz,a.inputs[0]);port(s,a.inputs[1]);return a.outputs[0]
    def smooth(x,y,a,b,c,k):
        q=node('MapRange',x,y,k);q.interpolation_type='SMOOTHERSTEP';q.clamp=True
        for i,v in enumerate((a,b,c,0.,1.)):port(v,q.inputs[i])
        return q.outputs[0]
    def blend(x,y,a,b,t,k,mode='MIX'):
        q=node('MixRGB',x,y,k);q.blend_type=mode
        for i,v in enumerate((t,a,b)):port(v,q.inputs[i])
        return q.outputs[0]
    # Bind-space coordinates are cylindrical pith x/y and axial z.
    # Long, sometimes interrupted, grain; some ridges merge below a scar.
    xyz=diff(0,1.,tex,(7.2,7.2,.22 if not fine else .74),'Along the local cane')
    stain=f(1,1.,tex,16. if not fine else 47.,2.11,'Diffuse sap richness').outputs[0]
    line=f(1,-1.1,xyz,4.8 if not fine else 14.,2.39,'Shallow longitudinal fibres').outputs[0]
    turn=f(1,-3.3,tex,31.7 if not fine else 78.6,2.2,'Occasional interruption').outputs[0]
    loaded=op('MULTIPLY',2,-3.3,turn,.13,'Connect short neighbouring furrows')
    c=op('ADD',3,-1.3,line,loaded,'Weathered grain')
    shallows=smooth(4,-1.4,c,.4,.735,'Darker lines')
    young=smooth(4,2.,age,.61,.17,'Soft coloured shoot')
    dry=smooth(4,0.,age,.43,.84,'Silvery skin persists in winter')
    a=op('MULTIPLY',5,3.,young,stain,'Uneven wax')
    b=op('MULTIPLY',6,3.,a,.26 if fine else .20,'Soften young wood only')
    ln=op('MULTIPLY',5,-.4,shallows,dry,'Cold bark')
    dark=op('MULTIPLY',6,-.4,ln,.29 if fine else .46,'Lateral trace tints')
    reach=op('MULTIPLY',6,-2.,dry,.33 if fine else .54,'Age along this piece of wood')
    base=blend(7,2.,rgb,(.138,.167,.058,1.),b,'New sap on the sunlit face')
    contrast=blend(8,1.,base,(.23,.32,.39,1.),dark,'Grey-brown fissures','MULTIPLY')
    grey=blend(9,1.,contrast,(.263,.241,.214,1.),op('MULTIPLY',8,-1.9,reach,.096,'Fine weathering only'),'Interrupted silver')
    normal=node('Bump',9,-1.3,'Relief on the old side')
    port(up,normal.inputs['Normal']);port(c,normal.inputs['Height']);port(reach,normal.inputs['Strength'])
    normal.inputs['Distance'].default_value=.00016 if fine else .00053
    port(grey,p.inputs['Base Color'])
    port(normal.outputs[0],p.inputs['Normal'])
    p.location.x+=2400;n['Material Output'].location.x+=2400
