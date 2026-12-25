"""V11 metric juvenile/mature Acer cortex, organic soil and true grass lamina.
Uses exact existing native frame growth clock, fixed rest-chart attributes,
actual grade and new physical grass tips. No native launch or source save.
"""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'japanese-maple-structural-v10'))
from maple_v10_material import base,mathnode,ramp,mix,attribute,scaled,noise,smooth,attr_data,attach_fields
CHART='Maple V11 living metric axial and circular chart'
TIPS='Maple V11 rooted grass lamina tip fraction'
def vecmath(t,op,a,b):
    q=t.nodes.new('ShaderNodeVectorMath');q.operation=op;t.links.new(a,q.inputs[0])
    if op=='SCALE':
        if isinstance(b,(float,int)):q.inputs['Scale'].default_value=b
        else:t.links.new(b,q.inputs['Scale'])
    elif isinstance(b,tuple):q.inputs[1].default_value=b
    else:t.links.new(b,q.inputs[1])
    return q.outputs['Vector']
def bark():
    m,t,b=base('Acer palmatum V11 · living shallow longitudinal cortex')
    chart=attribute(t,CHART,True);above=attribute(t,'Maple V9 rest height above actual grade');birth=attribute(t,'Maple V9 original birth');radius=attribute(t,'Maple V9 adult local radius')
    age=t.nodes.new('ShaderNodeValue');age.label='Unchanged original native growth frame';d=age.outputs[0].driver_add('default_value').driver;d.type='SCRIPTED';d.expression='min(1,max(0,(frame-1)/347))'
    local=mathnode(t,'SUBTRACT',age.outputs[0],birth);old=smooth(t,local,.045,.34);thick=smooth(t,radius,.0025,.032);mature=mathnode(t,'MULTIPLY',old,thick)
    # Real branch-local circumferential metric coordinates and physical
    # axial arclength bend along the actual wood; no world-vertical fence
    # stripes or texture swimming with a changing animated camera.
    warped=t.nodes.new('ShaderNodeTexNoise');warped.noise_dimensions='3D';warped.inputs['Scale'].default_value=18.;warped.inputs['Detail'].default_value=2.8;warped.inputs['Roughness'].default_value=.68;t.links.new(scaled(t,chart,(1.3,1.3,.57)),warped.inputs['Vector'])
    shift=vecmath(t,'SCALE',vecmath(t,'SUBTRACT',warped.outputs['Color'],(.5,.5,.5)),.011)
    coord=vecmath(t,'ADD',chart,shift);longcoord=scaled(t,coord,(4.2,4.2,.32))
    streak=noise(t,longcoord,16.5,2.6,.65);cloud=noise(t,scaled(t,chart,(1.2,1.2,.72)),11.,3.,.67);grain=noise(t,scaled(t,chart,(1.75,1.75,.41)),105.,2.1,.61)
    ridge=t.nodes.new('ShaderNodeTexVoronoi');ridge.voronoi_dimensions='3D';ridge.feature='DISTANCE_TO_EDGE';ridge.inputs['Scale'].default_value=17.;t.links.new(scaled(t,coord,(3.9,3.9,.29)),ridge.inputs['Vector'])
    raised=smooth(t,ridge.outputs['Distance'],.015,.115)
    lent=t.nodes.new('ShaderNodeTexVoronoi');lent.voronoi_dimensions='3D';lent.feature='F1';lent.inputs['Scale'].default_value=123.;t.links.new(scaled(t,chart,(1.5,1.5,.65)),lent.inputs['Vector'])
    spots=mathnode(t,'SUBTRACT',1.,smooth(t,lent.outputs['Distance'],.045,.14))
    young=ramp(t,cloud,[(.07,(.039,.054,.020)),(.38,(.094,.115,.047)),(.68,(.161,.093,.052)),(.92,(.224,.133,.075))])
    gray=ramp(t,cloud,[(.12,(.023,.021,.017)),(.32,(.057,.050,.040)),(.55,(.127,.113,.092)),(.72,(.210,.186,.153)),(.94,(.263,.239,.202))])
    elongated=ramp(t,streak,[(.12,(.029,.023,.018)),(.34,(.055,.044,.034)),(.58,(.142,.123,.101)),(.78,(.203,.182,.148)),(.93,(.263,.238,.19))])
    muted=mix(t,.60,gray,elongated)
    # Thin darker broken edges in smooth Acer mature cortex, not oak-scale
    # deep cracks. Larger nonperiodic grain remains visible at native raster.
    seam=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',1.,raised),.68)
    muted=mix(t,seam,muted,(.035,.028,.021))
    mott=ramp(t,grain,[(.14,(.040,.036,.028)),(.44,(.099,.087,.067)),(.74,(.166,.147,.117)),(.90,(.226,.206,.172))])
    muted=mix(t,.25,muted,mott);main=mix(t,mature,young,muted)
    main=mix(t,mathnode(t,'MULTIPLY',spots,.48),main,(.035,.023,.014))
    weather=noise(t,scaled(t,coord,(1.4,1.4,.5)),34.,2.5,.68)
    contact=mathnode(t,'SUBTRACT',1.,smooth(t,mathnode(t,'ADD',above,mathnode(t,'MULTIPLY',weather,.027)),.003,.125))
    main=mix(t,mathnode(t,'MULTIPLY',contact,.72),main,(.036,.026,.016))
    moss=mathnode(t,'MULTIPLY',contact,smooth(t,cloud,.55,.86));main=mix(t,mathnode(t,'MULTIPLY',moss,.44),main,(.043,.058,.025))
    t.links.new(main,b.inputs['Base Color']);t.links.new(mathnode(t,'MINIMUM',.91,mathnode(t,'ADD',.56,mathnode(t,'ADD',mathnode(t,'MULTIPLY',mature,.23),mathnode(t,'MULTIPLY',weather,.1)))),b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.24
    relief=mathnode(t,'ADD',mathnode(t,'MULTIPLY',raised,.46),mathnode(t,'ADD',mathnode(t,'MULTIPLY',streak,.37),mathnode(t,'ADD',mathnode(t,'MULTIPLY',grain,.25),mathnode(t,'MULTIPLY',spots,-.10))))
    bump=t.nodes.new('ShaderNodeBump');bump.label='Shallow metric juvenile/mature longitudinal cork relief only';bump.inputs['Strength'].default_value=.73
    t.links.new(mathnode(t,'ADD',.00006,mathnode(t,'MULTIPLY',mature,.0019)),bump.inputs['Distance']);t.links.new(relief,bump.inputs['Height']);t.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    m.diffuse_color=(.117,.101,.084,1.);return m
def loam():
    m,t,b=base('Acer palmatum V11 · irregular organic root loam')
    tc=t.nodes.new('ShaderNodeTexCoord');p=tc.outputs['Object'];macro=noise(t,p,3.1,3.7,.72);patch=noise(t,scaled(t,p,(1.15,1.15,.65)),12.8,3.,.7);crumb=noise(t,p,61.,3.,.69);fine=noise(t,p,190.,2.5,.66)
    earth=ramp(t,macro,[(.10,(.008,.006,.004)),(.27,(.021,.014,.009)),(.48,(.049,.031,.017)),(.68,(.105,.071,.04)),(.90,(.145,.103,.061))])
    organic=ramp(t,patch,[(.08,(.014,.01,.007)),(.29,(.034,.023,.013)),(.56,(.071,.05,.029)),(.82,(.164,.128,.082))]);main=mix(t,.53,earth,organic)
    flecks=ramp(t,crumb,[(.12,(.018,.012,.007)),(.42,(.051,.035,.02)),(.72,(.111,.084,.054)),(.90,(.186,.152,.103))]);main=mix(t,.37,main,flecks)
    radial=t.nodes.new('ShaderNodeVectorMath');radial.operation='LENGTH';t.links.new(scaled(t,p,(1.,1.,0.)),radial.inputs[0])
    distance=mathnode(t,'SUBTRACT',1.,smooth(t,radial.outputs['Value'],.24,.67));damp=mathnode(t,'MULTIPLY',distance,smooth(t,macro,.23,.75))
    main=mix(t,mathnode(t,'MULTIPLY',damp,.68),main,(.026,.019,.011));green=mathnode(t,'MULTIPLY',damp,smooth(t,patch,.65,.92));main=mix(t,mathnode(t,'MULTIPLY',green,.37),main,(.034,.047,.018))
    t.links.new(main,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.97;b.inputs['Specular IOR Level'].default_value=.11
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.68;bump.inputs['Distance'].default_value=.008
    t.links.new(mathnode(t,'ADD',mathnode(t,'MULTIPLY',crumb,.78),mathnode(t,'MULTIPLY',fine,.22)),bump.inputs['Height']);t.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    m.diffuse_color=(.05,.035,.019,1.);return m
def grass_materials():
    out=[]
    for name,c,tip in [('deep living green',(.035,.064,.019),(.09,.13,.041)),('olive living blade',(.061,.102,.034),(.145,.157,.061)),('scattered weathered tip',(.063,.081,.024),(.205,.184,.079))]:
        m,t,b=base('Acer palmatum V11 · '+name);f=attribute(t,TIPS);tc=t.nodes.new('ShaderNodeTexCoord');v=noise(t,tc.outputs['Object'],48.,2.,.65)
        tone=ramp(t,v,[(.10,tuple(x*.62 for x in c)),(.5,c),(.90,tuple(x*1.22 for x in c))]);col=mix(t,smooth(t,f,.48,.98),tone,tip)
        t.links.new(col,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.86;b.inputs['Specular IOR Level'].default_value=.20;m.diffuse_color=(*c,1.);out.append(m)
    return out
def attach_chart(mesh,chart):
    assert chart.shape==(len(mesh.vertices),3);attr_data(mesh,CHART,'FLOAT_VECTOR',chart)
def attach_tips(mesh,field):
    assert field.shape==(len(mesh.vertices),);attr_data(mesh,TIPS,'FLOAT',field)
