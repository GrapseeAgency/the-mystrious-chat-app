"""Material author function for provisional Jacaranda cuspidifolia. Distinct
from smooth Persian Silk: irregular thin gray-brown scales and shallow
fissures on mature bark, less rough pale young bark; twig lenticels small
and inconspicuous. No native execution, render or physical approval here.
Species references: UFMT Campus Bosques, Nova Lima municipal species
inventory, NYBG world flora herbarium species monograph.
"""
ATTR='Jacaranda cortex material rest coordinate'
MAT='Jacaranda cortical skin | uneven thin gray-brown scales'
def build_material(bpy):
    D=bpy.data;assert MAT not in D.materials
    m=D.materials.new(MAT);m.use_nodes=True;m.diffuse_color=(.18,.154,.125,1.)
    t=m.node_tree;N=t.nodes;L=t.links;p=N.get('Principled BSDF');p.inputs['Roughness'].default_value=.74
    def node(kind,name):
        o=N.new(kind);o.label=name;o.name=name;return o
    def mul(a,b,label):
        o=node('ShaderNodeMath',label);o.operation='MULTIPLY';L.new(a,o.inputs[0])
        if isinstance(b,(int,float)):o.inputs[1].default_value=b
        else:L.new(b,o.inputs[1])
        return o.outputs[0]
    def ramp(s,left,right,lo,hi,label):
        o=node('ShaderNodeValToRGB',label);o.color_ramp.interpolation='EASE';a,b=o.color_ramp.elements;a.position=left;a.color=lo;b.position=right;b.color=hi;L.new(s,o.inputs[0]);return o.outputs['Color']
    def mix(f,a,b,label):
        o=node('ShaderNodeMixRGB',label);o.blend_type='MIX';L.new(f,o.inputs[0])
        for x,s in ((a,o.inputs[1]),(b,o.inputs[2])):
            if isinstance(x,tuple):s.default_value=x
            else:L.new(x,s)
        return o.outputs[0]
    def noise(v,scale,detail,label):
        n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.59;L.new(v,n.inputs['Vector']);return n
    a=node('ShaderNodeAttribute','Persistent seam-free woody material coordinate');a.attribute_name=ATTR;a.attribute_type='GEOMETRY';v=a.outputs['Vector']
    info=node('ShaderNodeObjectInfo','Actual cortical age key color channel');sep=node('ShaderNodeSeparateColor','Actual physical age');sep.mode='RGB';L.new(info.outputs['Color'],sep.inputs['Color']);age=sep.outputs['Red']
    broad=noise(v,8.5,3.2,'Broad weathered organic gray mottles').outputs['Fac']
    mature=ramp(broad,.14,.87,(.080,.073,.067,1),(.285,.247,.208,1),'Weathered gray-brown mature substrate')
    young=ramp(broad,.16,.85,(.095,.113,.071,1),(.243,.205,.151,1),'Pale smooth young bark')
    base=mix(age,young,mature,'Continuous physical cortical maturation')
    warp=noise(v,17.,2.5,'Irregular scale field domain warp')
    amp=node('ShaderNodeVectorMath','Small irregular material-domain distortion');amp.operation='SCALE';amp.inputs['Scale'].default_value=.018;L.new(warp.outputs['Color'],amp.inputs[0])
    add=node('ShaderNodeVectorMath','Uneven non-periodic plate coordinates');add.operation='ADD';L.new(v,add.inputs[0]);L.new(amp.outputs['Vector'],add.inputs[1])
    anis=node('ShaderNodeVectorMath','Uneven slightly longitudinal thin plates');anis.operation='MULTIPLY';anis.inputs[1].default_value=(1.,1.,.54);L.new(add.outputs['Vector'],anis.inputs[0])
    vor=node('ShaderNodeTexVoronoi','Irregular thin plate borders');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=27.;vor.inputs['Randomness'].default_value=1.;L.new(anis.outputs['Vector'],vor.inputs['Vector'])
    edges=ramp(vor.outputs['Distance'],.018,.105,(1.,1.,1.,1),(0.,0.,0.,1),'Fine rather than deep plate fissures')
    patch=noise(v,13.,2.,'Uneven plate emergence on old bark').outputs['Fac'];density=ramp(patch,.20,.58,(0.,0.,0.,1),(1.,1.,1.,1),'Patchy mature cortical plates')
    cracks=mul(mul(edges,density,'Irregular mature-only fissure field'),age,'Actual age-driven scale fissures')
    col=mix(mul(cracks,.48,'Natural shallow shaded fissure'),base,(.050,.044,.036,1),'Subtle dark plate edge on gray cortex')
    grain=noise(v,175.,2.,'Small cortical surface grain').outputs['Fac'];base=mix(mul(grain,.13,'Faint muted granularity'),col,(.185,.163,.145,1),'Weathered fine scale surface')
    L.new(base,p.inputs['Base Color'])
    b=node('ShaderNodeBump','Natural scale skin grain');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.00025;L.new(grain,b.inputs['Height'])
    c=node('ShaderNodeBump','Shallow irregular mature plate fissures');c.invert=True;c.inputs['Strength'].default_value=.51;c.inputs['Distance'].default_value=.0018;L.new(cracks,c.inputs['Height']);L.new(b.outputs['Normal'],c.inputs['Normal']);L.new(c.outputs['Normal'],p.inputs['Normal'])
    return m
