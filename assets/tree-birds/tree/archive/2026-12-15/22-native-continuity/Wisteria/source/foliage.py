"""Subtle shifts of colour within a single pinna, driven by its owner's
keyed colour and the same per-blade coordinate as the original fine veins.
The attached leaf, the moving leaf and the litter stay on a single clock."""
def living_skin(material,blade):
    nt=material.node_tree
    links=nt.links
    n=nt.nodes
    p=n['Principled BSDF']
    prior=p.inputs['Base Color'].links[0].from_socket
    destinations=[q.to_socket for q in prior.links if q.to_node.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')]
    assert destinations
    x0=p.location.x-20
    y0=p.location.y
    def node(typ,x,y,label):
        nd=n.new('ShaderNode'+typ)
        nd.location=(x0+228*x,y0+210*y)
        nd.label='Grain · '+label
        return nd
    def setport(socket,value):
        if hasattr(value,'node'):links.new(value,socket)
        else:socket.default_value=value
    def op(typ,x,y,a,b,title):
        m=node('Math',x,y,title);m.operation=typ
        setport(m.inputs[0],a);setport(m.inputs[1],b)
        return m.outputs[0]
    def smooth(x,y,a,u,v,title):
        m=node('MapRange',x,y,title)
        m.interpolation_type='SMOOTHSTEP';m.clamp=True
        for i,w in enumerate((a,u,v,0.,1.)):setport(m.inputs[i],w)
        return m.outputs[0]
    def mix(x,y,a,b,t,title,style='MIX'):
        m=node('MixRGB',x,y,title)
        m.blend_type=style
        for i,w in enumerate((t,a,b)):setport(m.inputs[i],w)
        return m.outputs[0]
    def factor(x,y,v,scale,detail,title):
        a=node('TexNoise',x,y,title)
        setport(a.inputs['Vector'],v)
        for key,k in [('Scale',scale),('Detail',detail),('Roughness',.59),('Distortion',.23)]:
            setport(a.inputs[key],k)
        return a.outputs['Fac']
    coord=next(q for q in n if q.type=='ATTRIBUTE' and q.attribute_name==('Mizue · blade'if blade else 'Lamina')).outputs['Vector']
    uv=node('SeparateXYZ',0,-1.8,'The original lamina')
    links.new(coord,uv.inputs[0])
    if blade:
        ages=node('ObjectInfo',0,3.5,'No global season')
        split=node('SeparateXYZ',1,3.5,'Pigment follows the leaf clock')
        links.new(ages.outputs['Color'],split.inputs[0])
        # Red gain after chlorophyll withdrawal. Above the modest bronze of
        # opening spring leaves, and below the peak ochre of an old leaflet.
        red=split.outputs['X']
        tissue=node('VectorMath',1,-2.4,'Across the pinna')
        tissue.operation='MULTIPLY'
        links.new(coord,tissue.inputs[0]);tissue.inputs[1].default_value=(2.56,.71,5.83)
        fog=factor(2,-2.4,tissue.outputs[0],3.46,3.2,'Broken islands of pigment')
        r=op('ABSOLUTE',1,-.7,uv.outputs['Y'],0.,'Margin')
        tip=op('MULTIPLY',1,-1.5,uv.outputs['X'],.085,'Old tip')
        edge=op('MULTIPLY',2,-.7,r,.116,'Thinning edge')
        scatter=op('MULTIPLY',3,-2.4,fog,.356,'Small variations')
        vein=op('ADD',3,-1.,edge,tip,'Tip and margins')
        shift=op('ADD',4,-1.4,scatter,vein,'Tissue phase')
        field=op('ADD',5,-1.4,shift,red,'Local season')
        old=smooth(3,3.5,red,.339,.526,'After summer')
        dry=smooth(6,-2.,field,.879,1.04,'Dry tips')
        yellow=smooth(6,0,field,.646,.871,'Clear amber')
        reserve=smooth(6,2.,field,.935,.613,'Remaining chlorophyll')
        strength=op('MULTIPLY',7,2.,reserve,old,'Cool islands')
        s1=op('MULTIPLY',8,2.,strength,.53,'Keep veins legible')
        hue=mix(9,2.1,prior,(.117,.176,.034,1.),s1,'Retained green')
        s2=op('MULTIPLY',7,0,old,yellow,'Map to old leaves')
        s3=op('MULTIPLY',8,0,s2,.42,'Warm late light')
        gold=mix(10,1.,hue,(1.16,1.032,.773,1.),s3,'Late chroma','MULTIPLY')
        s4=op('MULTIPLY',7,-2.,old,dry,'The last stage')
        s5=op('MULTIPLY',8,-2.,s4,.69,'Interrupted rust')
        tint=mix(11,.3,gold,(.424,.217,.082,1.),s5,'Paper margin','MULTIPLY')
    else:
        # A subtle irregularity at the open rim: additive translucency
        # without changing the hue at the centre or the attachment.
        silk=next(q for q in n if q.type=='ATTRIBUTE'and q.attribute_name=='silk_age')
        lift=factor(1,-2.8,coord,12.7,3.4,'Unevenness travels with each flower')
        edge=op('ABSOLUTE',1,-1.,uv.outputs['X'],0.,'Width')
        high=op('MAXIMUM',2,-1.,edge,uv.outputs['Y'],'Free margin')
        stretch=op('MULTIPLY',2,-2.7,lift,.118,'Fine edge breakup')
        tissue=op('ADD',3,-1.,high,stretch,'Lip')
        tip=smooth(4,-1.,tissue,.856,1.065,'Feathered rim')
        age=op('MULTIPLY',3,2.,silk.outputs['Fac'],.026,'A little more when dry')
        power=op('ADD',4,2.,age,.055,'Pale margin')
        tint=mix(6,1.,prior,(.826,.662,.907,1.),op('MULTIPLY',5,.5,tip,power,'Penumbra'),'Worn outer tissue')
    shift=228*(13 if blade else 8)
    for k in (q for q in n if q.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','MIX_SHADER','OUTPUT_MATERIAL')):
        k.location.x+=shift
    for socket in destinations:links.new(tint,socket)
