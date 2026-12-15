"""Stable colours in rest space: no projection through moving wood."""
def skin(tag,early,dry,gloss,vein,fade,nap,amber):
    m=bpy.data.materials.new('Grain · '+tag)
    m.use_nodes=True;m.diffuse_color=(*dry,1.)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    def add(kind,x,y,name):
        q=n.new(kind);q.location=(x,y);q.label=name;return q
    def noise(x,y,coords,scale,detail,rough,name):
        a=add('ShaderNodeTexNoise',x,y,name)
        link(coords,a.inputs['Vector']);a.inputs['Scale'].default_value=scale
        a.inputs['Detail'].default_value=detail;a.inputs['Roughness'].default_value=rough
        a.inputs['Distortion'].default_value=.175;return a.outputs['Fac']
    def colour(a,b,fac,x,y,name):
        q=add('ShaderNodeMixRGB',x,y,name);q.blend_type='MIX'
        for i,c in ((0,fac),(1,a),(2,b)):
            if hasattr(c,'node'):link(c,q.inputs[i])
            else:q.inputs[i].default_value=c
        return q.outputs[0]
    rest=add('ShaderNodeAttribute',-1680,65,'Threads travel with the valve')
    rest.attribute_name='Grain · rest'
    ripen=add('ShaderNodeAttribute',-1180,800,'Local season')
    ripen.attribute_name='Grain · season'
    sp=add('ShaderNodeVectorMath',-1440,41,'Fibres run along the axis')
    sp.operation='MULTIPLY';sp.inputs[1].default_value=vein
    link(rest.outputs['Vector'],sp.inputs[0])
    grain=noise(-1080,193,sp.outputs[0],158.,3.9,.65,'Braided threads')
    fuzz=noise(-1080,-163,rest.outputs['Vector'],2020.,2.,.6,'Velour')
    tint=noise(-1080,492,rest.outputs['Vector'],33.,3.55,.65,'Patchy drying')
    ramp=add('ShaderNodeValToRGB',-717,601,'Small broken differences')
    ramp.color_ramp.elements[0].position=.301;ramp.color_ramp.elements[0].color=(.51,.438,.356,1.)
    ramp.color_ramp.elements[1].position=.677;ramp.color_ramp.elements[1].color=(1.43,1.398,1.289,1.)
    link(grain,ramp.inputs[0])
    tone=colour((*early,1.),(*dry,1.),ripen.outputs['Fac'],-673,1000,'Green through bronze')
    s=add('ShaderNodeMixRGB',-342,914,'Along the grain');s.blend_type='MULTIPLY'
    s.inputs[0].default_value=fade;link(tone,s.inputs[1]);link(ramp.outputs[0],s.inputs[2])
    fac=add('ShaderNodeMath',-239,520,'Sunward flecks');fac.operation='MULTIPLY';fac.inputs[1].default_value=.26
    link(tint,fac.inputs[0])
    col=colour(s.outputs[0],(*amber,1.),fac.outputs[0],70,716,'Sunward face')
    b=add('ShaderNodeBump',-362,-75,'Lengthwise folds')
    link(grain,b.inputs['Height']);b.inputs['Strength'].default_value=.245;b.inputs['Distance'].default_value=.00047
    bb=add('ShaderNodeBump',30,-2,'Fine overlapping nap')
    link(b.outputs['Normal'],bb.inputs['Normal']);link(fuzz,bb.inputs['Height'])
    bb.inputs['Strength'].default_value=.083+.34*nap;bb.inputs['Distance'].default_value=.000124
    bs=n['Principled BSDF'];bs.location=(418,711)
    link(bb.outputs[0],bs.inputs['Normal']);link(col,bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=gloss
    bs.inputs['Specular IOR Level'].default_value=.28
    bs.inputs['Sheen Weight'].default_value=nap
    bs.inputs['Sheen Tint'].default_value=(.94,.762,.527,1.)
    bs.inputs['Sheen Roughness'].default_value=.73
    n['Material Output'].location=(840,665)
    return m
def palette():
    s=skin('Outer velvet',(.112,.187,.049),(.294,.144,.052),.722,(2.7,1.6,.62),.78,.59,(.417,.3,.149))
    p=skin('Papery lining',(.503,.431,.191),(.53,.384,.197),.471,(2.3,1.4,.265),.689,.11,(.823,.648,.356))
    e=skin('Dry rim',(.21,.219,.069),(.121,.044,.009),.597,(3.95,1.7,.326),.85,.176,(.314,.146,.044))
    f=skin('Short pile',(.349,.337,.174),(.473,.287,.094),.696,(1.,1.,1.),.18,.32,(.537,.363,.197))
    b=skin('Polished testa',(.059,.0205,.0098),(.048,.016,.006),.298,(.932,1.7,1.37),.53,.038,(.122,.049,.016))
    h=skin('Hilum',(.353,.221,.077),(.371,.18,.063),.551,(.79,1.4,.86),.55,.08,(.334,.138,.042))
    return s,p,e,f,b,h
