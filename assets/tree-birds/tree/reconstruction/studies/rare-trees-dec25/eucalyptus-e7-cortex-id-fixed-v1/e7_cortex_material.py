"""E7 native bark materials; pure source construction only, never executed
by the worker. Clock old rind is independent from underlying new cortex.
Actual original phase RG texture bytes and all temporal driver sources
remain exact. The geometry underlay texture comes from 48 physical sheets.
"""
import math,numpy as np
from e7_cortex_source import E7_PALETTE,DRY_OUTER,DRY_INNER,DRY_EDGE
from e6_material import material,driver,ramp,helpers,UV
TAU=math.tau
OLD_IMAGES=('E6 actual phase one · irregular feathered exposure','E6 actual phase two · powdery margin and oxidation')
UNDER='E7 physical free-lip cortex mask'
MATS=['E7 deglupta living patch cortex','E7 deglupta dry exterior exfoliating sheet','E7 deglupta fibrous inside lifted sheet','E7 deglupta thin oxidized torn rim','E7 humid organic loam and leaf duff']
# Blender ID SDNA char name[66] = two type prefix + <=63 UTF8 bytes + NUL.
assert all(0<len(n.encode('utf-8'))<=63 for n in (*OLD_IMAGES,UNDER,*MATS))

def texture(t,img,uv,interpolation,label):
    n=t.nodes.new('ShaderNodeTexImage');n.image=img;n.interpolation=interpolation;n.extension='REPEAT';n.label=label;t.links.new(uv,n.inputs['Vector']);n0=t.nodes.new('ShaderNodeSeparateColor');n0.mode='RGB';t.links.new(n.outputs['Color'],n0.inputs[0]);return n0.outputs[:3]
def phase_value(t,R,G,day,mn):
    # Clock decoding at actual texel center: NEVER interpolate circular phase
    # vectors across unrelated local exposures. Never add texture noise to
    # cyclic age; weather is independent after the actual phase evaluation.
    phi=mn('DIVIDE',mn('ARCTAN2',mn('SUBTRACT',mn('MULTIPLY',G,2.),1.),mn('SUBTRACT',mn('MULTIPLY',R,2.),1.)),TAU)
    return mn('FRACT',mn('ADD',phi,day))
def mottles(t,v,mn,sc,no):
    # Metric actual rest coordinate fields: one shallow elongated texture,
    # medium torn dry sheet grain, minute sparse horizontal lenticel marks.
    fiber=no(sc(v,(3.6,3.6,.43)),13.7,3.2,.66,'Longitudinal fine cortex grain in real meters')
    mottle=no(sc(v,(1.4,1.4,.92)),11.3,4.,.68,'Irregular broad weathered cortical tissue')
    weather=no(sc(v,(1.2,1.2,.74)),4.3,3.,.61,'Asynchronous diffuse surface powder and oxidation')
    ragged=no(sc(v,(2.3,2.3,1.3)),29.,3.,.66,'Small irregular ragged cortex fibers and edge variation')
    micro=no(sc(v,(1.5,1.5,4.2)),80.,2.4,.65,'Fine actual millimetric cortical pores and tiny linear marks')
    V=t.nodes.new('ShaderNodeTexVoronoi');V.feature='F1';V.label='Sparse shallow elongated lenticel marks';V.inputs['Scale'].default_value=76.;t.links.new(sc(v,(.86,.86,3.3)),V.inputs['Vector'])
    pores=mn('MAXIMUM',0.,mn('SUBTRACT',1.,mn('DIVIDE',V.outputs['Distance'],.19)))
    return fiber,mottle,weather,ragged,micro,pores

def bump_chain(t,p,h0,h1,coarse=.0046,detail=.00125):
    b=t.nodes.new('ShaderNodeBump');b.label='Real shallow cortex surface undulation, not a fissured hard bark';b.inputs['Distance'].default_value=coarse;b.inputs['Strength'].default_value=.76;t.links.new(h0,b.inputs['Height'])
    n=t.nodes.new('ShaderNodeBump');n.label='Thin fibrous paper edge and subtle lenticel relief';n.inputs['Distance'].default_value=detail;n.inputs['Strength'].default_value=.74;t.links.new(h1,n.inputs['Height']);t.links.new(b.outputs['Normal'],n.inputs['Normal']);t.links.new(n.outputs['Normal'],p.inputs['Normal'])

def install_mask(bpy,X):
    assert X.shape==(3072,768,4)and X.dtype==np.uint8 and bpy.data.images.get(UNDER)is None
    im=bpy.data.images.new(UNDER,width=768,height=3072,alpha=True,float_buffer=False);assert im.name==UNDER;im.colorspace_settings.name='Non-Color';im.pixels.foreach_set((X.astype('f4')/255.).ravel());im.pack();assert im.packed_file;return im

def living(bpy,images,mask,clock):
    assert tuple(im.name for im in images)==OLD_IMAGES and mask.name==UNDER
    m,t,p=material(bpy,MATS[0],(.105,.153,.064,1),.70);mn,sc,no,mix,smooth,attr=helpers(t);v=attr('bark_rest_position',True);h=attr('E6 actual rest height above local soil');u=t.nodes.new('ShaderNodeUVMap');u.uv_map=UV;uv=u.outputs['UV']
    fiber,mo,powder,ragged,micro,pores=mottles(t,v,mn,sc,no)
    day=t.nodes.new('ShaderNodeValue');day.label='Exact original local day not biological age';driver(day.outputs[0],clock,'Day','d/365+1','d');d=day.outputs[0]
    ages=[];weights=[];colors=[]
    for i,im in enumerate(images):
        R,G,unused=texture(t,im,uv,'Closest','Original exact local exposure phase identity, texel center only')
        age=phase_value(t,R,G,d,mn);ages.append(age)
        _,_,b=texture(t,im,uv,'Linear','Actual stored torn margin/weather scalar, no circular phase filtering');weights.append(b)
        # Actual age stays monotonic within an individual exposure cycle. A
        # single bounded weather perturbation of apparent color occurs only
        # inside the cycle, never re-wraps it into a second fresh green time.
        span=mn('MINIMUM',age,mn('SUBTRACT',1.,age));inside=smooth(span,.016,.13)
        a=mn('ADD',age,mn('MULTIPLY',inside,mn('ADD',mn('MULTIPLY',mn('SUBTRACT',mo,.5),.12),mn('MULTIPLY',mn('SUBTRACT',fiber,.5),.047))))
        a=mn('MINIMUM',.999,mn('MAXIMUM',0.,a))
        colors.append(ramp(t,a,E7_PALETTE,'Actual living fresh jade, powder blue, muted violet, oxidized russet bark'))
    z=weights[0];edge=mn('MULTIPLY',mn('MULTIPLY',4.,z),mn('SUBTRACT',1.,z))
    # Soft irregular adjoining tissue edges in the *color* domain. No
    # invented phase reset and no uniform pastel mix through coherent cores.
    feather=mn('ADD',z,mn('MULTIPLY',edge,mn('ADD',mn('MULTIPLY',mn('SUBTRACT',.5,z),.49),mn('MULTIPLY',mn('SUBTRACT',ragged,.5),.085))))
    feather=mn('MAXIMUM',0.,mn('MINIMUM',1.,feather));col=mix(colors[0],colors[1],feather)
    # True newly exposed cortex beneath the independently curling old actual
    # sheet: only the free physical lip atlas (0.94% surface), only its own
    # original 299..365 stripping phase, gradual as the real curl rises.
    lip=texture(t,mask,uv,'Linear','Exact physical sheet free-edge field; no decorative global green speckles')[0]
    release=smooth(ages[0],299/365.,.99999);exposure=mn('MULTIPLY',lip,release)
    fresh=ramp(t,ragged,[(.15,(.031,.139,.025,1)),(.47,(.073,.203,.042,1)),(.82,(.130,.226,.068,1))],'New moist green cambium visible only beneath a lifting old dry shell')
    col=mix(col,fresh,mn('MULTIPLY',exposure,.86))
    actual_old_age=mn('ADD',mn('MULTIPLY',ages[0],mn('SUBTRACT',1.,feather)),mn('MULTIPLY',ages[1],feather));maturing=smooth(actual_old_age,.23,.84)
    # Color and texture are different phenomena. Old color is not glossy
    # painted blocks: age-correlated powder/oxidation mottles with visible
    # local fibers; subdued transitions, coherent jade/blue/russet islands.
    shade=mn('ADD',.57,mn('ADD',mn('MULTIPLY',fiber,.55),mn('ADD',mn('MULTIPLY',mo,.23),mn('MULTIPLY',ragged,.12))))
    col=mix(col,shade,1.,'MULTIPLY')
    ageweather=mn('MULTIPLY',maturing,mn('ADD',mn('MULTIPLY',weights[1],.31),mn('MULTIPLY',powder,.22)))
    dust=mn('MINIMUM',.43,mn('ADD',ageweather,mn('MULTIPLY',mn('MULTIPLY',edge,ragged),.14)))
    oxidation=ramp(t,powder,[(.11,(.065,.061,.051,1)),(.36,(.126,.117,.095,1)),(.63,(.201,.192,.163,1)),(.90,(.286,.265,.218,1))],'Aged bark surface powder, muted mineral and dry tissue')
    col=mix(col,oxidation,dust);col=mix(col,(.061,.038,.025,1),mn('MULTIPLY',pores,.24))
    young=t.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.061,.157,.037,1);driver(young.inputs[0],clock,'Years','min(1,max(0,(a-2)/6))','a');t.links.new(col,young.inputs[2])
    # Ground contact blends into weathered wet fibers, no hard wax-colored
    # plastic transition. Actual grade field measured from physical terrain.
    damp=mn('SUBTRACT',1.,smooth(mn('ADD',h,mn('MULTIPLY',mn('SUBTRACT',mo,.5),.065)),.006,.21))
    soil=ramp(t,powder,[(.10,(.030,.023,.015,1)),(.45,(.067,.051,.033,1)),(.82,(.113,.088,.058,1))],'Natural organic root skin staining across actual grade')
    col=mix(young.outputs[0],soil,mn('MULTIPLY',damp,.69));t.links.new(col,p.inputs['Base Color'])
    rough=mn('MINIMUM',.94,mn('ADD',.55,mn('ADD',mn('MULTIPLY',ageweather,.49),mn('ADD',mn('MULTIPLY',mo,.14),mn('MULTIPLY',damp,.10)))))
    t.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.17
    relief=mn('ADD',mn('MULTIPLY',fiber,.64),mn('ADD',mn('MULTIPLY',ragged,.28),mn('MULTIPLY',exposure,-.08)));fine=mn('ADD',mn('MULTIPLY',micro,.58),mn('ADD',mn('MULTIPLY',fiber,.35),mn('MULTIPLY',pores,-.24)))
    bump_chain(t,p,relief,fine)
    return m

def rind(bpy,clock,kind):
    assert kind in ('outer','inner','rim');name=MATS[1+('outer','inner','rim').index(kind)];palette={'outer':DRY_OUTER,'inner':DRY_INNER,'rim':DRY_EDGE}[kind]
    m,t,p=material(bpy,name,(.15,.10,.065,1),.81);mn,sc,no,mix,smooth,attr=helpers(t);v=attr('bark_rest_position',True);ph=attr('peel_phase');lip=attr('peel_lip');fiber,mo,powder,ragged,micro,pores=mottles(t,v,mn,sc,no)
    d=t.nodes.new('ShaderNodeValue');d.label='Exact old physical strip local day';driver(d.outputs[0],clock,'Day','d/365','d')
    age=mn('FRACT',mn('ADD',ph,d.outputs[0]));decay=smooth(age,299/365.,1.)
    # One physical clock interpretation. The outer shed skin is already dead
    # cortex and its age does NOT wrap again with material noise or hue.
    # All stops are oxidized red/brown/silver, no fresh green whatsoever.
    field=mn('MINIMUM',1.,mn('MAXIMUM',0.,mn('ADD',mn('MULTIPLY',powder,.47),mn('ADD',mn('MULTIPLY',fiber,.28),mn('ADD',mn('MULTIPLY',mo,.18),mn('MULTIPLY',decay,.14))))))
    base=ramp(t,field,palette,'Noncyclic old oxidized cork or pale fibrous inner lamina')
    shade=mn('ADD',.59,mn('ADD',mn('MULTIPLY',fiber,.48),mn('ADD',mn('MULTIPLY',ragged,.18),mn('MULTIPLY',micro,.10))))
    col=mix(base,shade,1.,'MULTIPLY')
    if kind=='outer':
        dry=ramp(t,mo,[(.12,(.069,.046,.029,1)),(.46,(.151,.113,.078,1)),(.87,(.264,.204,.143,1))],'Ragged oxidized dry outer skin')
        col=mix(col,dry,mn('MULTIPLY',mn('ADD',.19,mn('MULTIPLY',lip,.39)),ragged))
    elif kind=='inner':
        dry=ramp(t,fiber,[(.10,(.122,.089,.047,1)),(.52,(.226,.182,.120,1)),(.87,(.313,.265,.185,1))],'Pale true inner paperlike bark fibers')
        col=mix(col,dry,.32)
    else:
        col=mix(col,(.076,.054,.036,1),mn('MULTIPLY',ragged,.31))
    t.links.new(col,p.inputs['Base Color']);t.links.new(mn('MINIMUM',.96,mn('ADD',.68,mn('ADD',mn('MULTIPLY',lip,.13),mn('MULTIPLY',mo,.12)))),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.15
    coarse=mn('ADD',mn('MULTIPLY',fiber,.62),mn('MULTIPLY',ragged,.38));fine=mn('ADD',mn('MULTIPLY',micro,.53),mn('MULTIPLY',fiber,.47));bump_chain(t,p,coarse,fine,coarse=.0018,detail=.00065)
    return m

def loam(bpy):
    m,t,p=material(bpy,MATS[4],(.070,.051,.033,1),.93);mn,sc,no,mix,smooth,attr=helpers(t);g=t.nodes.new('ShaderNodeNewGeometry');v=g.outputs['Position']
    a=no(v,3.1,4.,.67,'Natural uneven moist leaf-mould pockets');b=no(v,18.,4.,.72,'Small mixed woody and mineral soil crumbs');c=no(v,71.,3.6,.73,'Millimetric compact leaf duff texture');d=no(v,175.,2.5,.63,'Fine granular forest soil')
    ground=ramp(t,a,[(.10,(.022,.015,.009,1)),(.34,(.044,.030,.017,1)),(.56,(.078,.055,.031,1)),(.78,(.123,.094,.053,1)),(.90,(.075,.079,.044,1))],'Humid irregular leaf mould, loam and restrained moss')
    crumbs=ramp(t,b,[(.10,(.023,.013,.007,1)),(.44,(.061,.042,.026,1)),(.71,(.113,.084,.052,1)),(.90,(.176,.137,.091,1))],'Actual metre-space irregular bark crumbs and soil grains')
    fine=ramp(t,c,[(.12,(.029,.019,.011,1)),(.48,(.062,.044,.026,1)),(.87,(.138,.109,.074,1))],'Fine decomposed curled bark and leaf mold');col=mix(mix(ground,crumbs,.39),fine,.21);t.links.new(col,p.inputs['Base Color']);p.inputs['Specular IOR Level'].default_value=.10
    coarse=mn('ADD',mn('MULTIPLY',b,.55),mn('MULTIPLY',c,.45));micro=mn('ADD',mn('MULTIPLY',c,.64),mn('MULTIPLY',d,.36));bump_chain(t,p,coarse,micro,coarse=.0095,detail=.0021);return m
