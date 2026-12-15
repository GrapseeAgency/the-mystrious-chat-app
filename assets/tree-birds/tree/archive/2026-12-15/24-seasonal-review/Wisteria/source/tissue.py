"""Cuticle, petal surface and bark gloss tied to the existing living fields.
No old keys, shapes, object names or material assignments are replaced."""
def weather(material,purpose):
    tree=material.node_tree; nodes=tree.nodes;link=tree.links.new
    shader=nodes['Principled BSDF'];x0,y0=shader.location
    def new(name,tag,x,y):
        n=nodes.new('ShaderNode'+name)
        n.label='Hibiki · '+tag;n.location=(x0+218*x,y0+196*y)
        return n
    def put(v,port):
        if hasattr(v,'node'):link(v,port)
        else:port.default_value=v
    def old(inlet):
        p=shader.inputs[inlet]
        return p.links[0].from_socket if p.links else float(p.default_value)
    def op(name,tag,x,y,a,b):
        n=new('Math',tag,x,y);n.operation=name;put(a,n.inputs[0]);put(b,n.inputs[1])
        return n.outputs[0]
    def range_map(a,x,y,l,h,lo,hi,tag):
        n=new('MapRange',tag,x,y);n.interpolation_type='SMOOTHSTEP';n.clamp=True
        for k,v in enumerate((a,l,h,lo,hi)):put(v,n.inputs[k])
        return n.outputs[0]
    def tissue_attr(name):
        return next(a for a in nodes if a.type=='ATTRIBUTE'and a.attribute_name==name)
    def noise(coord,scale,squash,name,x=0,y=0):
        a=new('VectorMath','Coordinates follow the organ',x,y);a.operation='MULTIPLY';put(coord,a.inputs[0]);a.inputs[1].default_value=squash
        n=new('TexNoise',name,x+1,y)
        put(a.outputs[0],n.inputs['Vector'])
        for key,p in (('Scale',scale),('Detail',3.1),('Roughness',.62),('Lacunarity',2.1)):
            n.inputs[key].default_value=p
        return n.outputs['Fac']
    prior=old('Roughness')
    if purpose=='leaf':
        coords=tissue_attr('Mizue · blade').outputs['Vector']
        keys=new('ObjectInfo','Each compound leaf ages separately',0,1.7)
        rgb=new('SeparateXYZ','Retained chlorophyll sets the tone',1,1.7)
        put(keys.outputs['Color'],rgb.inputs[0])
        local=range_map(rgb.outputs[0],2,2,.311,.53,0.,1.,'Drier autumn coat')
        wave=noise(coords,14.5,(.68,1.93,7.0),'Waxy islands mixed with dull veins',0,0)
        surface=range_map(wave,3,0,.20,.78,.383,.61,'Break the continuous reflection')
        dry=op('MULTIPLY','Dry edges lift the roughness a little',4,1.7,local,.175)
        finish=op('ADD','Individual surface state',5,.8,surface,dry)
        spec=range_map(local,5,2.5,0.,1.,.305,.19,'Lower dry reflections')
    elif purpose=='petal':
        coords=tissue_attr('Lamina').outputs['Vector']
        silk=tissue_attr('silk_age').outputs['Fac']
        wave=noise(coords,27.6,(2.21,.9,3.3),'Broken ridges within the petal')
        gloss=range_map(wave,3,0,.21,.79,.46,.659,'Diffuse along the tissue')
        delta=range_map(silk,3,1.8,.16,.85,.011,.084,'Tissue dries toward the margin')
        finish=op('ADD','Dry sheen instead of polished white',5,.8,gloss,delta)
        spec=range_map(silk,5,2.5,.18,.82,.28,.235,'Petal highlights stay soft')
    else:
        coords=tissue_attr('Kioku • pith coordinates').outputs['Vector']
        pause=next(a for a in nodes if a.label=='Set wood').outputs[0]
        wave=noise(coords,36.5,(1.8,1.8,.294),'Rain and sun break up bark shine')
        rough=range_map(pause,3,1.8,.095,.891,.554,.768,'Green stem to seasoned wood')
        patch=range_map(wave,3,0,.12,.83,-.041,.092,'Bark roughness follows the grain')
        finish=op('ADD','Hardening, not varnish',5,.8,rough,patch)
        spec=range_map(pause,5,2.5,.14,.87,.306,.23,'Old wood reflects softly')
    prior=op('MULTIPLY','Keep a little of the earlier finish',5,-1.4,prior,.086)
    finish=op('MULTIPLY','Finish follows the tissue field',6,.8,finish,.914)
    finish=op('ADD','Inherited and new roughness',7,.8,finish,prior)
    put(finish,shader.inputs['Roughness'])
    put(spec,shader.inputs['Specular IOR Level'])
    for n in nodes:
        if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','MIX_SHADER','OUTPUT_MATERIAL'):
            n.location.x+=1950
