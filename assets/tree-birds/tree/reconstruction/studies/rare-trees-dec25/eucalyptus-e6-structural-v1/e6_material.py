"""Rainbow eucalyptus E6 local layered bark optics.
Native node construction only when called by exact guarded author. Retains green
fresh exposure, blue/purple succession, and russet weather. Distinct thin rind
outer/under/rim shaders, measured grade contact, visible centimeter grain.
"""
import math,numpy as np
from e6_surface import E6_PALETTE
TAU=math.tau
UV='E3 persistent bark rest coordinates'
IMG_NAMES=('E6 actual phase one · irregular feathered exposure','E6 actual phase two · powdery margin and oxidation')
def material(bpy,name,color,rough):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');p=t.nodes.new('ShaderNodeBsdfPrincipled');t.links.new(p.outputs['BSDF'],out.inputs['Surface'])
    p.inputs['Base Color'].default_value=color;p.inputs['Roughness'].default_value=rough;m.diffuse_color=color
    return m,t,p
def driver(sock,clock,prop,expr,key):
    d=sock.driver_add('default_value').driver;d.type='SCRIPTED';d.expression=expr
    q=d.variables.new();q.name=key;q.type='SINGLE_PROP';q.targets[0].id=clock;q.targets[0].data_path='["'+prop+'"]'
    return d
def ramp(t,x,stops,label):
    n=t.nodes.new('ShaderNodeValToRGB');n.label=label;r=n.color_ramp;r.interpolation='EASE'
    r.elements[0].position=stops[0][0];r.elements[0].color=stops[0][1];r.elements[1].position=stops[-1][0];r.elements[1].color=stops[-1][1]
    for f,c in stops[1:-1]:r.elements.new(f).color=c
    t.links.new(x,n.inputs['Fac']);return n.outputs['Color']
def helpers(t):
    def mathn(op,a,b=None):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for k,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(float,int)):n.inputs[k].default_value=v
            else:t.links.new(v,n.inputs[k])
        return n.outputs[0]
    def scale(p,f):
        n=t.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';t.links.new(p,n.inputs[0]);n.inputs[1].default_value=f;return n.outputs[0]
    def noise(p,f,detail=3.,rough=.64,label=''):
        n=t.nodes.new('ShaderNodeTexNoise');n.label=label;n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;t.links.new(p,n.inputs['Vector']);return n.outputs['Fac']
    def mix(a,b,v,kind='MIX'):
        n=t.nodes.new('ShaderNodeMixRGB');n.blend_type=kind
        for i,x in enumerate((v,a,b)):
            if isinstance(x,(int,float,tuple)):n.inputs[i].default_value=x
            else:t.links.new(x,n.inputs[i])
        return n.outputs[0]
    def smooth(a,f0,f1):
        n=t.nodes.new('ShaderNodeMapRange');n.clamp=True;n.interpolation_type='SMOOTHSTEP';t.links.new(a,n.inputs['Value']);n.inputs['From Min'].default_value=f0;n.inputs['From Max'].default_value=f1;n.inputs['To Min'].default_value=0.;n.inputs['To Max'].default_value=1.;return n.outputs[0]
    def attr(name,vector=False):
        n=t.nodes.new('ShaderNodeAttribute');n.attribute_name=name;return n.outputs['Vector'if vector else 'Fac']
    return mathn,scale,noise,mix,smooth,attr
def pattern(t,p,mn,sc,no):
    # Rooted native rest coordinates in metres, not camera-generated pixels.
    longitudinal=no(sc(p,(3.2,3.2,.31)),12.,4.,.69,'Visible centimetre longitudinal bark grain')
    mottle=no(sc(p,(1.1,1.1,.68)),22.,3.5,.67,'Organic mottles in weathered local pigment')
    powder=no(sc(p,(1.4,1.4,.84)),6.2,4.,.66,'Patchy older powder/oxidation, no uniform wash')
    fine=no(sc(p,(1.7,1.7,.55)),128.,3.,.63,'Fine bark fibre and micrograin')
    q=t.nodes.new('ShaderNodeTexVoronoi');q.feature='F1';q.label='Sparse actual scale lenticel depressions';q.inputs['Scale'].default_value=99.;t.links.new(sc(p,(1.,1.,.55)),q.inputs['Vector'])
    pores=mn('MAXIMUM',0.,mn('SUBTRACT',1.,mn('DIVIDE',q.outputs['Distance'],.14)))
    phase_shift=mn('ADD',mn('MULTIPLY',mn('SUBTRACT',mottle,.5),.055),mn('MULTIPLY',mn('SUBTRACT',longitudinal,.5),.036))
    return longitudinal,mottle,powder,fine,pores,phase_shift
def shared_images(bpy,A,B):
    out=[]
    for name,X in zip(IMG_NAMES,(A,B)):
        assert X.shape==(3072,768,4)and X.dtype==np.uint8
        im=bpy.data.images.new(name,width=768,height=3072,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set((X.astype(np.float32)/255.).ravel());im.pack();assert im.packed_file;out.append(im)
    return out
def living(bpy,images,clock):
    m,t,p=material(bpy,'E6 Rainbow eucalyptus · living torn tissue and powdery weather',(.104,.167,.061,1),.73);mn,sc,no,mix,smooth,attr=helpers(t)
    v=attr('bark_rest_position',True);h=attr('E6 actual rest height above local soil');ori=t.nodes.new('ShaderNodeUVMap');ori.uv_map=UV
    long,mottle,powder,fine,pores,phase_shift=pattern(t,v,mn,sc,no)
    day=t.nodes.new('ShaderNodeValue');day.label='Exact original humid local day';driver(day.outputs[0],clock,'Day','d/365+1','d')
    layers=[]
    for im in images:
        n=t.nodes.new('ShaderNodeTexImage');n.image=im;n.interpolation='Linear';n.extension='REPEAT';t.links.new(ori.outputs['UV'],n.inputs['Vector'])
        c=t.nodes.new('ShaderNodeSeparateColor');c.mode='RGB';t.links.new(n.outputs['Color'],c.inputs[0]);R,G,B=c.outputs[:3]
        ph=mn('DIVIDE',mn('ARCTAN2',mn('SUBTRACT',mn('MULTIPLY',G,2),1),mn('SUBTRACT',mn('MULTIPLY',R,2),1)),TAU)
        age=mn('FRACT',mn('ADD',mn('ADD',ph,day.outputs[0]),phase_shift))
        pig=ramp(t,age,E6_PALETTE,'Actual local exposed age: jade, green, powder blue, purple, rust');layers.append((pig,B,age))
    z=layers[0][1];edge=mn('MULTIPLY',mn('MULTIPLY',4.,z),mn('SUBTRACT',1.,z))
    feather=mn('MINIMUM',1.,mn('MAXIMUM',0.,mn('ADD',z,mn('MULTIPLY',mn('MULTIPLY',edge,.19),mn('SUBTRACT',mottle,.5)))))
    col=mix(layers[0][0],layers[1][0],feather)
    # Powdery old tissue varies *inside* a patch by actual metric age/texture.
    # Preserve coherent vivid cores, use weather only at their torn margin
    # and older local oxidized tissue, not globally reduce chroma.
    w=layers[1][1];sage=mn('ADD',mn('MULTIPLY',layers[0][2],mn('SUBTRACT',1.,feather)),mn('MULTIPLY',layers[1][2],feather))
    older=smooth(sage,.21,.86)
    shade=mn('ADD',.49,mn('ADD',mn('MULTIPLY',long,.54),mn('MULTIPLY',mottle,.31)))
    col=mix(col,shade,1.,'MULTIPLY')
    dusty=mn('MINIMUM',.39,mn('ADD',mn('MULTIPLY',mn('MULTIPLY',w,older),.45),mn('MULTIPLY',mn('MULTIPLY',powder,edge),.14)))
    gray=ramp(t,powder,[(.15,(.085,.083,.073,1)),(.50,(.191,.184,.162,1)),(.85,(.277,.266,.229,1))],'Weathered powder and dry fibre')
    col=mix(col,gray,dusty)
    col=mix(col,(.049,.036,.025,1),mn('MULTIPLY',pores,.42))
    young=t.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.070,.180,.043,1);driver(young.inputs[0],clock,'Years','min(1,max(0,(a-2)/6))','a');t.links.new(col,young.inputs[2])
    # Physical local soil contact feathered with actual terrain height.
    damp=mn('SUBTRACT',1.,smooth(mn('ADD',h,mn('MULTIPLY',mn('SUBTRACT',mottle,.5),.047)),.015,.26))
    soil=ramp(t,powder,[(.10,(.027,.018,.010,1)),(.45,(.060,.039,.023,1)),(.80,(.109,.083,.052,1))],'Organic moisture and terrestrial deposits')
    col=mix(young.outputs[0],soil,mn('MULTIPLY',damp,.68));t.links.new(col,p.inputs['Base Color'])
    rough=mn('MINIMUM',.91,mn('ADD',.58,mn('ADD',mn('MULTIPLY',w,.19),mn('MULTIPLY',mottle,.13))));t.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.19
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0038;bump.inputs['Strength'].default_value=.68
    relief=mn('ADD',mn('MULTIPLY',long,.52),mn('ADD',mn('MULTIPLY',fine,.38),mn('MULTIPLY',pores,-.10)));t.links.new(relief,bump.inputs['Height']);t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m
def rind(bpy,clock,kind):
    assert kind in ('outer','inner','rim')
    m,t,p=material(bpy,'E6 true thin peeling cork · '+kind,(.141,.088,.046,1),.77);mn,sc,no,mix,smooth,attr=helpers(t)
    v=attr('bark_rest_position',True);ph=attr('peel_phase');lip=attr('peel_lip');long,mottle,powder,fine,pores,phase_shift=pattern(t,v,mn,sc,no)
    d=t.nodes.new('ShaderNodeValue');driver(d.outputs[0],clock,'Day','d/365','d');age=mn('FRACT',mn('ADD',mn('ADD',ph,d.outputs[0]),phase_shift))
    base=ramp(t,age,E6_PALETTE,'Same actual local exposed skin age')
    base=mix(base,mn('ADD',.52,mn('ADD',mn('MULTIPLY',long,.51),mn('MULTIPLY',mottle,.28))),1.,'MULTIPLY')
    if kind=='outer':
        dry=ramp(t,powder,[(.13,(.075,.049,.029,1)),(.45,(.149,.102,.060,1)),(.84,(.229,.169,.103,1))],'Irregular dry old outer cork')
        col=mix(base,dry,mn('ADD',.08,mn('MULTIPLY',lip,.35)))
    elif kind=='inner':
        dry=ramp(t,powder,[(.12,(.102,.067,.035,1)),(.50,(.183,.133,.078,1)),(.87,(.253,.186,.113,1))],'Fresh fibrous underside of physically lifted thin bark')
        col=mix(base,dry,mn('ADD',.29,mn('MULTIPLY',lip,.42)))
    else:
        dry=ramp(t,powder,[(.10,(.049,.032,.018,1)),(.50,(.129,.092,.052,1)),(.87,(.211,.155,.090,1))],'Hairline dark torn edge of real closed thin rind')
        col=mix(base,dry,.61)
    t.links.new(col,p.inputs['Base Color']);t.links.new(mn('ADD',.64,mn('MULTIPLY',lip,.19)),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.16
    n=t.nodes.new('ShaderNodeBump');n.inputs['Distance'].default_value=.00165;n.inputs['Strength'].default_value=.66;t.links.new(mn('ADD',mn('MULTIPLY',long,.56),mn('MULTIPLY',fine,.44)),n.inputs['Height']);t.links.new(n.outputs['Normal'],p.inputs['Normal'])
    return m
def loam(bpy):
    m,t,p=material(bpy,'E6 eucalyptus · damp layered leaf mould and mineral crumbs',(.075,.052,.034,1),.94);mn,sc,no,mix,smooth,attr=helpers(t)
    tc=t.nodes.new('ShaderNodeTexCoord');x=tc.outputs['Object'];a=no(x,2.8,4.,.67);b=no(x,25.,4.,.72);c=no(x,112.,3.,.70);d=no(x,211.,2.,.65)
    soil=ramp(t,a,[(.10,(.024,.017,.009,1)),(.36,(.055,.037,.021,1)),(.57,(.086,.059,.033,1)),(.78,(.137,.106,.062,1)),(.90,(.078,.082,.038,1))],'Actual organic loam and mineral variation')
    stone=ramp(t,b,[(.15,(.029,.020,.012,1)),(.49,(.072,.050,.027,1)),(.83,(.148,.117,.071,1))],'Centimetre-sized organic crumbs')
    micro=ramp(t,c,[(.15,(.030,.020,.010,1)),(.50,(.066,.046,.025,1)),(.84,(.126,.094,.051,1))],'Fine mixed leaf mould')
    col=mix(mix(soil,stone,.38),micro,.21);t.links.new(col,p.inputs['Base Color'])
    p.inputs['Specular IOR Level'].default_value=.12;n=t.nodes.new('ShaderNodeBump');n.inputs['Distance'].default_value=.008;n.inputs['Strength'].default_value=.65
    t.links.new(mn('ADD',mn('MULTIPLY',b,.44),mn('ADD',mn('MULTIPLY',c,.40),mn('MULTIPLY',d,.16))),n.inputs['Height']);t.links.new(n.outputs['Normal'],p.inputs['Normal'])
    return m
