"""Japanese Maple V10 material refinement tied to exact living source geometry and real grade.
No native invocation or source save in this module. No image textures/assets."""
import bpy
import numpy as np
def color(c):return (*c,1.)
def mathnode(tree,op,a,b=None):
    n=tree.nodes.new('ShaderNodeMath');n.operation=op
    for i,x in enumerate((a,b)):
        if x is None:continue
        if isinstance(x,(int,float)):n.inputs[i].default_value=x
        else:tree.links.new(x,n.inputs[i])
    return n.outputs[0]
def ramp(t,x,stops):
    n=t.nodes.new('ShaderNodeValToRGB');r=n.color_ramp
    r.elements[0].position=stops[0][0];r.elements[0].color=color(stops[0][1]);r.elements[1].position=stops[-1][0];r.elements[1].color=color(stops[-1][1])
    for f,c in stops[1:-1]:r.elements.new(f).color=color(c)
    r.interpolation='EASE';t.links.new(x,n.inputs['Fac']);return n.outputs['Color']
def mix(t,f,a,b):
    n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MIX'
    for i,q in enumerate((f,a,b)):
        if isinstance(q,(float,int)):n.inputs[i].default_value=q
        elif isinstance(q,tuple):n.inputs[i].default_value=color(q)
        else:t.links.new(q,n.inputs[i])
    return n.outputs[0]
def attribute(t,name,vector=False):
    n=t.nodes.new('ShaderNodeAttribute');n.attribute_name=name;return n.outputs['Vector' if vector else 'Fac']
def scaled(t,p,factors):
    n=t.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';t.links.new(p,n.inputs[0]);n.inputs[1].default_value=factors;return n.outputs['Vector']
def noise(t,p,sz,detail,rough=.57):
    n=t.nodes.new('ShaderNodeTexNoise');n.noise_dimensions='3D';n.inputs['Scale'].default_value=sz;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;t.links.new(p,n.inputs['Vector']);return n.outputs['Fac']
def base(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfPrincipled');t.links.new(b.outputs['BSDF'],out.inputs['Surface']);return m,t,b
def smooth(t,x,a,b):
    n=t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';n.clamp=True;t.links.new(x,n.inputs['Value']);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=0.;n.inputs['To Max'].default_value=1.;return n.outputs[0]
def attr_data(mesh,name,kind,values):
    a=mesh.attributes.new(name,kind,'POINT')
    a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',np.asarray(values,dtype='f4').reshape(-1))
def attach_fields(mesh,plan,L,A,oldadult,newadult,skin,oldposes,key_names,grade):
    assert oldadult.shape==(51512,3)and newadult.shape==(plan['vertex_count'],3)
    B=np.zeros(51512);R=np.zeros(51512)
    for i,(off,n,s)in enumerate(L):
        # Appended fan wood remains thin and young. Radius remains true actual
        # original wood; use original branch ancestry where available.
        if i<len(A):onset=A[i]['birth']
        else:
            adult_chord=skin.chord(skin.centers(L,oldadult,i));onset=1.
            for name,q in zip(key_names,oldposes):
                f=1 if name=='Basis'else int(name.split()[-1])
                if skin.chord(skin.centers(L,q,i))>max(1e-6,adult_chord*.008):onset=skin.clamp((f-1)/347.);break
        for j in range(n):
            a=off+j*s;B[a:a+s]=onset;R[a:a+s]=skin.rad(skin.ring(L,oldadult,i,j))
    ext=lambda z:np.asarray([sum(z[i]*w for i,w in ww)for ww in plan['weights']],dtype='f4')
    attr_data(mesh,'Maple V9 rest position','FLOAT_VECTOR',newadult);attr_data(mesh,'Maple V9 original birth','FLOAT',ext(B));attr_data(mesh,'Maple V9 adult local radius','FLOAT',ext(R))
    attr_data(mesh,'Maple V9 rest height above actual grade','FLOAT',[float(z)-grade(float(x),float(y))for x,y,z in newadult])
def bark():
    m,t,b=base('Acer palmatum V10 · living fine ridged gray-brown bark')
    pos=attribute(t,'Maple V9 rest position',True);birth=attribute(t,'Maple V9 original birth');radius=attribute(t,'Maple V9 adult local radius');above=attribute(t,'Maple V9 rest height above actual grade')
    age=t.nodes.new('ShaderNodeValue');age.label='Existing native growth clock; mature hold';fc=age.outputs[0].driver_add('default_value');d=fc.driver;d.type='SCRIPTED';d.expression='min(1,max(0,(frame-1)/347))'
    old=smooth(t,mathnode(t,'SUBTRACT',age.outputs[0],birth),.045,.34);thick=smooth(t,radius,.0025,.032);matured=mathnode(t,'MULTIPLY',old,thick)
    # Metric aged surface, not an oak-like deep fissure. Older Acer has
    # gray-brown shallow vertical lines, juvenile tissue green-red, tiny
    # lenticels and local irregular weathering at centimeter/millimeter scales.
    cloud=noise(t,pos,7.8,4.,.69)
    streak=noise(t,scaled(t,pos,(4.2,4.2,.37)),19.,4.,.66)
    mottle=noise(t,scaled(t,pos,(1.1,1.1,.74)),48.,3.,.67)
    fine=noise(t,scaled(t,pos,(1.7,1.7,.46)),175.,2.,.63)
    vm=t.nodes.new('ShaderNodeTexVoronoi');vm.feature='F1';vm.inputs['Scale'].default_value=127.;t.links.new(scaled(t,pos,(1.3,1.3,.58)),vm.inputs['Vector'])
    lent=mathnode(t,'SUBTRACT',1.,smooth(t,vm.outputs['Distance'],.065,.17))
    young=ramp(t,cloud,[(.12,(.046,.052,.021)),(.46,(.101,.118,.056)),(.77,(.176,.082,.050)),(.92,(.206,.117,.071))])
    oldb=ramp(t,cloud,[(.10,(.026,.021,.017)),(.30,(.052,.043,.035)),(.52,(.103,.087,.069)),(.70,(.175,.151,.123)),(.91,(.239,.221,.184))])
    main=mix(t,matured,young,oldb)
    stripe=ramp(t,streak,[(.12,(.034,.025,.018)),(.36,(.075,.053,.038)),(.60,(.141,.115,.089)),(.88,(.236,.203,.162))])
    main=mix(t,mathnode(t,'MULTIPLY',matured,.56),main,stripe)
    mott=ramp(t,mottle,[(.17,(.055,.046,.034)),(.50,(.106,.090,.067)),(.81,(.197,.185,.143))])
    main=mix(t,mathnode(t,'MULTIPLY',matured,.42),main,mott)
    # Irregular centimetric longitudinal corrugations are an old Acer bark
    # cue, subtle and mottled rather than periodic stripes or deep oak plates.
    shouldergrain=noise(t,scaled(t,pos,(2.85,2.85,.22)),11.7,4.,.71)
    weather=ramp(t,shouldergrain,[(.14,(.038,.031,.023)),(.43,(.079,.062,.045)),(.66,(.145,.121,.092)),(.86,(.205,.181,.150))])
    main=mix(t,mathnode(t,'MULTIPLY',matured,.31),main,weather)
    main=mix(t,mathnode(t,'MULTIPLY',lent,.42),main,(.025,.017,.012))
    # Irregular ground staining uses actual grade witness, not periodic
    # annual disks or a fixed world-z color strip.
    damp=mathnode(t,'SUBTRACT',1.,smooth(t,mathnode(t,'ADD',above,mathnode(t,'MULTIPLY',mottle,.035)),.005,.12))
    moss=mathnode(t,'MULTIPLY',damp,smooth(t,cloud,.52,.85))
    basecol=mix(t,mathnode(t,'MULTIPLY',damp,.58),main,(.043,.031,.021))
    basecol=mix(t,mathnode(t,'MULTIPLY',moss,.45),basecol,(.043,.065,.029))
    t.links.new(basecol,b.inputs['Base Color'])
    rough=mathnode(t,'MINIMUM',.90,mathnode(t,'ADD',.63,mathnode(t,'ADD',mathnode(t,'MULTIPLY',matured,.16),mathnode(t,'MULTIPLY',mottle,.11))))
    t.links.new(rough,b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.23
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.70
    t.links.new(mathnode(t,'ADD',.000085,mathnode(t,'MULTIPLY',matured,.00220)),bump.inputs['Distance'])
    relief=mathnode(t,'ADD',mathnode(t,'MULTIPLY',streak,.53),mathnode(t,'ADD',mathnode(t,'MULTIPLY',shouldergrain,.23),mathnode(t,'ADD',mathnode(t,'MULTIPLY',fine,.26),mathnode(t,'MULTIPLY',lent,-.14))))
    t.links.new(relief,bump.inputs['Height']);t.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    m.diffuse_color=(.13,.105,.081,1.);return m
def loam():
    m,t,b=base('Acer palmatum V10 · shaded organic crumbs and leaf mould')
    tc=t.nodes.new('ShaderNodeTexCoord');p=tc.outputs['Object']
    macro=noise(t,p,3.9,4.,.71);grain=noise(t,p,58.,4.,.68);crumb=noise(t,p,198.,3.,.69)
    soil=ramp(t,macro,[(.12,(.010,.007,.004)),(.33,(.025,.018,.011)),(.57,(.052,.035,.022)),(.77,(.101,.072,.043)),(.94,(.054,.073,.033))])
    fine=ramp(t,grain,[(.16,(.023,.017,.011)),(.36,(.048,.034,.022)),(.57,(.091,.066,.044)),(.84,(.147,.119,.077))])
    crumbcol=ramp(t,crumb,[(.15,(.031,.021,.014)),(.55,(.063,.045,.028)),(.84,(.112,.084,.051))])
    organic=mix(t,.52,soil,fine);organic=mix(t,.29,organic,crumbcol)
    t.links.new(organic,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.96;b.inputs['Specular IOR Level'].default_value=.12
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.58;bump.inputs['Distance'].default_value=.008
    t.links.new(mathnode(t,'ADD',mathnode(t,'MULTIPLY',grain,.58),mathnode(t,'MULTIPLY',crumb,.42)),bump.inputs['Height']);t.links.new(bump.outputs['Normal'],b.inputs['Normal']);m.diffuse_color=(.055,.038,.024,1.);return m
def grass_materials():
    out=[]
    for name,c in [('deep shaded blade',(.034,.066,.019)),('olive blade',(.063,.112,.030)),('dry young tip',(.115,.124,.049))]:
        m,t,b=base('Acer palmatum V10 · '+name);tc=t.nodes.new('ShaderNodeTexCoord');v=noise(t,tc.outputs['Object'],75.,2.,.62)
        p=ramp(t,v,[(.1,tuple(x*.68 for x in c)),(.55,c),(.9,tuple(x*1.3 for x in c))]);t.links.new(p,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.81;b.inputs['Specular IOR Level'].default_value=.25
        m.diffuse_color=(*c,1.);out.append(m)
    return out
