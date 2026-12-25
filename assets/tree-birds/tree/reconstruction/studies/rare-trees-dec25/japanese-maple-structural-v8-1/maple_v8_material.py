"""Japanese Maple V8 materials: restrained Acer palmatum living bark, organic loam.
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
def attach_fields(mesh,plan,L,A,oldadult,newadult,skin,oldposes,key_names):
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
    attr_data(mesh,'Maple V8 rest position','FLOAT_VECTOR',newadult);attr_data(mesh,'Maple V8 original birth','FLOAT',ext(B));attr_data(mesh,'Maple V8 adult local radius','FLOAT',ext(R))
def bark():
    m,t,b=base('Acer palmatum V8 · gray cambium and living young shoots')
    pos=attribute(t,'Maple V8 rest position',True);birth=attribute(t,'Maple V8 original birth');radius=attribute(t,'Maple V8 adult local radius')
    age=t.nodes.new('ShaderNodeValue');age.label='Existing native growth clock; mature hold';fc=age.outputs[0].driver_add('default_value');d=fc.driver;d.type='SCRIPTED';d.expression='min(1,max(0,(frame-1)/347))'
    # The age gap and original adult local radius distinguish smooth
    # green/reddish young tissue from established grey-brown wood.
    old=smooth(t,mathnode(t,'SUBTRACT',age.outputs[0],birth),.045,.34)
    thick=smooth(t,radius,.0025,.032)
    matured=mathnode(t,'MULTIPLY',old,thick)
    cloud=noise(t,pos,12.,3.,.63)
    fine=noise(t,scaled(t,pos,(2.,2.,.36)),185.,2.,.56)
    grain=noise(t,scaled(t,pos,(4.4,4.4,.31)),31.,3.,.58)
    young=ramp(t,cloud,[(.18,(.065,.083,.033)),(.50,(.125,.122,.073)),(.77,(.185,.093,.064))])
    oldb=ramp(t,cloud,[(.15,(.097,.081,.062)),(.45,(.183,.172,.139)),(.73,(.267,.251,.212)),(.88,(.310,.291,.250))])
    main=mix(t,matured,young,oldb)
    graincol=ramp(t,grain,[(.18,(.078,.064,.050)),(.47,(.164,.151,.123)),(.76,(.252,.238,.194))])
    main=mix(t,mathnode(t,'MULTIPLY',matured,.16),main,graincol)
    sep=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(pos,sep.inputs[0])
    moss=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',1.,smooth(t,sep.outputs['Z'],.012,.21)),smooth(t,noise(t,pos,18.,3.),.55,.81))
    basecol=mix(t,mathnode(t,'MULTIPLY',moss,.33),main,(.080,.091,.047))
    t.links.new(basecol,b.inputs['Base Color'])
    t.links.new(mathnode(t,'ADD',.48,mathnode(t,'MULTIPLY',matured,.28)),b.inputs['Roughness'])
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27
    t.links.new(mathnode(t,'ADD',.000078,mathnode(t,'MULTIPLY',matured,.00052)),bump.inputs['Distance'])
    # Fine lenticel-like surface roughness, not deeply furrowed oak scales.
    height=mathnode(t,'ADD',mathnode(t,'MULTIPLY',fine,.43),mathnode(t,'MULTIPLY',grain,.57));t.links.new(height,bump.inputs['Height']);t.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    m.diffuse_color=(.19,.17,.14,1.);return m
def loam():
    m,t,b=base('Acer palmatum V8 · organic moist shaded loam')
    tc=t.nodes.new('ShaderNodeTexCoord');p=tc.outputs['Object'];grad=noise(t,p,3.8,4.,.66);grain=noise(t,p,87.,3.,.7);crumb=noise(t,p,244.,2.,.68)
    soil=ramp(t,grad,[(.16,(.038,.030,.019)),(.42,(.082,.064,.043)),(.65,(.132,.107,.075)),(.85,(.102,.116,.065))])
    fine=ramp(t,grain,[(.20,(.050,.038,.024)),(.50,(.094,.072,.045)),(.82,(.164,.133,.084))])
    t.links.new(mix(t,.32,soil,fine),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.89
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.47;bump.inputs['Distance'].default_value=.0035
    t.links.new(mathnode(t,'ADD',mathnode(t,'MULTIPLY',grain,.68),mathnode(t,'MULTIPLY',crumb,.32)),bump.inputs['Height']);t.links.new(bump.outputs['Normal'],b.inputs['Normal']);m.diffuse_color=(.09,.07,.045,1.);return m
