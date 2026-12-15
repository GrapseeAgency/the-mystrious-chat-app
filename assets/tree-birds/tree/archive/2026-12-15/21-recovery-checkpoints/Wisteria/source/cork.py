"""Tiny raised pores fixed to the vine's own pith coordinates.
Use each cross-section's age clock, not a universal colour change."""
def cork(material,fine):
    n=material.node_tree.nodes;wire=material.node_tree.links.new
    P=n['Principled BSDF']
    times=next(a for a in n if a.label=='Set wood').outputs[0]
    station=next(a for a in n if a.label=='Kioku • pith coordinates').outputs['Vector']
    field=P.inputs['Base Color'].links[0].from_socket
    normal=P.inputs['Normal'].links[0].from_socket
    base=P.location.x;level=P.location.y
    def node(kind,x,y,tag):
        o=n.new(kind);o.label='Grain · '+tag;o.location=(base+x,level+y)
        return o
    def op(kind,x,y,a,b,tag):
        m=node('ShaderNodeMath',x,y,tag);m.operation=kind
        for k,x in enumerate((a,b)):
            if hasattr(x,'node'):wire(x,m.inputs[k])
            else:m.inputs[k].default_value=x
        return m.outputs[0]
    # Station is (radius × cosθ, radius × sinθ, arc length) in bind space.
    # A slice across lenticular 3-D cells leaves a scattering of pale points,
    # with occasional larger oblong marks and a fine darker lip.
    place=node('ShaderNodeVectorMath',5,-386,'Follow the length of each cane')
    place.operation='MULTIPLY'
    wire(station,place.inputs[0]);place.inputs[1].default_value=(1.,1.,1.56)
    dia=node('ShaderNodeTexVoronoi',257,-375,'Cork flecks')
    dia.voronoi_dimensions='3D';dia.feature='F1';dia.distance='EUCLIDEAN'
    wire(place.outputs[0],dia.inputs[0]);dia.inputs['Scale'].default_value=208.5 if fine else 76.5
    dia.inputs['Randomness'].default_value=1.
    age=op('MULTIPLY',281,530,times,.59,'Hardening')
    raised=op('ADD',549,531,age,.35,'Visible on the surface')
    spot=node('ShaderNodeValToRGB',547,-168,'A warm centre and a lip')
    ramp=spot.color_ramp
    colors=[(.0,(.356,.236,.126,1.)),(.058,(.467,.331,.215,1.)),(.087,(.223,.114,.049,1.)),(.108,(.041,.019,.01,1.)),(.145,(.14,.094,.045,1.))]
    ramp.elements.remove(ramp.elements[1])
    for i,(u,color) in enumerate(colors):
        e=ramp.elements.new(u) if i else ramp.elements[0];e.position=u;e.color=color
    wire(dia.outputs['Distance'],spot.inputs[0])
    rim=node('ShaderNodeMapRange',537,-539,'Uneven boundary')
    rim.interpolation_type='SMOOTHSTEP';rim.clamp=True
    for port,v in [('From Min',.094),('From Max',.142),('To Min',1.),('To Max',0.)]:rim.inputs[port].default_value=v
    wire(dia.outputs['Distance'],rim.inputs[0])
    mask=op('MULTIPLY',880,279,raised,rim.outputs[0],'Weathered scatter')
    strength=op('MULTIPLY',1097,279,mask,.73 if fine else .60,'Flecks subside into the tint')
    tender=op('SUBTRACT',270,842,1.,times,'Green tissue')
    sheen=op('MULTIPLY',554,835,tender,.197 if fine else .136,'Soft on tender shoots')
    tone=node('ShaderNodeMixRGB',855,835,'The first green skin')
    tone.inputs[2].default_value=(.124,.167,.039,1.)
    wire(sheen,tone.inputs[0]);wire(field,tone.inputs[1])
    mix=node('ShaderNodeMixRGB',1349,665,'Keep the original grain')
    wire(strength,mix.inputs[0]);wire(tone.outputs[0],mix.inputs[1]);wire(spot.outputs[0],mix.inputs[2])
    ridge=node('ShaderNodeBump',1349,-429,'Minute uplift')
    ridge.inputs['Strength'].default_value=.356;ridge.inputs['Distance'].default_value=.000066 if fine else .000146
    wire(mask,ridge.inputs['Height']);wire(normal,ridge.inputs['Normal'])
    P.location.x+=1669;n['Material Output'].location.x+=1719
    wire(ridge.outputs[0],P.inputs['Normal']);wire(mix.outputs[0],P.inputs['Base Color'])
    wire(sheen,P.inputs['Sheen Weight']);P.inputs['Sheen Roughness'].default_value=.67
    P.inputs['Sheen Tint'].default_value=(.756,.672,.399,1.)
