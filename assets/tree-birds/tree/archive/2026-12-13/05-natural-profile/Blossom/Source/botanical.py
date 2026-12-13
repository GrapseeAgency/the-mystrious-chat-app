"""Optional macro preset, Blender 4.3.2. Run *on the Under the Eaves master*, not the prior project.
No save by default; passing a new .blend file path creates a separate editable macro copy.
This does not move or substitute the organs. The render tessellation and material details are more
expensive than those used at phone scale and should be reserved for a near camera."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector as V
D=bpy.data
assert bpy.context.scene['new_axes']==966
assert not bpy.context.scene.get('macro_preset')
flower=D.collections['C | Pedicel and flower templates']
leaf=D.collections['D | Serrate blades with petiole']
def axes(o):
    return o.data.attributes.new('Blade and petal chart','FLOAT_VECTOR','POINT')
for ob in flower.objects:
    chart=axes(ob)
    faces=[a for a in ob.data.polygons if a.material_index in {2,3}]
    for poly in faces[::16]:
        start=poly.vertices[0]
        for slot in range(25):
            row,col=divmod(slot,5)
            chart.data[start+slot].vector=(col*.25,row*.25,0.)
    # A continuous root-to-margin gradient, not blocky material boundaries.
    for p in faces:p.material_index=2
    m=ob.modifiers.new('Macro • petal edges','SUBSURF')
    m.levels=1;m.render_levels=2;m.boundary_smooth='ALL'
for ob in leaf.objects:
    chart=axes(ob)
    for i in range(55):chart.data[i].vector=((i%5)*.25,(i//5+1)/12,0)
    chart.data[55].vector=(.5,0,0);chart.data[56].vector=(.5,1,0)
    # Rim teeth use the nearest measured surface station; avoid seams across newly triangulated tips.
    vv=ob.data.vertices
    for i in {x for p in ob.data.polygons if p.material_index==0 for x in p.vertices if x>=57}:
        v=vv[i].co;d,j,t=min((((v-vv[k].co.lerp(vv[k+5].co,x/16)).length,k,x/16)
            for k in range(50)if k%5 in (0,4)for x in range(17)))
        chart.data[i].vector=((j%5)*.25,(j//5+1+t)/12,0.)
def draw(ma,petal):
    ns=ma.node_tree.nodes;wire=ma.node_tree.links.new
    x0=-2350;y0=1300
    def n(t,x,y,title=''):
        obj=ns.new(t);obj.location=(x0+185*x,y0+220*y)
        if title:obj.label=title
        return obj
    def put(val,sock):
        if hasattr(val,'node'):wire(val,sock)
        else:sock.default_value=val
    def mt(fn,a,b,x,y,title=''):
        m=n('ShaderNodeMath',x,y,title);m.operation=fn
        put(a,m.inputs[0]);put(b,m.inputs[1])
        return m.outputs[0]
    A=n('ShaderNodeAttribute',0,0,'Natural surface coordinates');A.attribute_name='Blade and petal chart'
    uv=n('ShaderNodeSeparateXYZ',1,0);wire(A.outputs[1],uv.inputs[0]);u,v=uv.outputs[:2]
    # Small material relief from two different spatial frequencies.
    tex=n('ShaderNodeTexNoise',2,-2,'Cuticle grain');tex.inputs['Scale'].default_value=23 if petal else 54;tex.inputs['Detail'].default_value=3.3
    wire(A.outputs[1],tex.inputs['Vector'])
    broad=n('ShaderNodeTexNoise',3,-4,'Washes of colour');broad.inputs['Scale'].default_value=3.25;broad.inputs['Detail'].default_value=2.1;wire(A.outputs[1],broad.inputs['Vector'])
    mid=mt('SUBTRACT',u,.5,2,1)
    if not petal:
        a=mt('ABSOLUTE',mid,0,3,1)
        d=mt('MULTIPLY',a,.305,4,1)
        b=mt('SUBTRACT',v,d,5,1)
        w=mt('MULTIPLY',b,48,6,1)
    else:
        taper=mt('MULTIPLY_ADD',v,.52,3,1);taper.node.inputs[2].default_value=.48
        w=mt('MULTIPLY',mt('MULTIPLY',mid,taper,4,1),62,6,1)
    var=mt('MULTIPLY',broad.outputs[0],3.5 if petal else 1.15,5,-1)
    wave=mt('SINE',mt('ADD',w,var,7,1),0,8,1)
    veins=mt('POWER',mt('MAXIMUM',wave,0.,9,1),7 if petal else 18,10,1,'Petal grain' if petal else 'Lateral veins')
    tinted=mt('MULTIPLY',veins,.118 if petal else .265,11,1)
    for pr in [s for s in ns if s.type in {'BSDF_PRINCIPLED','BSDF_TRANSLUCENT'}]:
        if petal:
            r=n('ShaderNodeValToRGB',7,3 if pr.type=='BSDF_PRINCIPLED'else -5,'Blush throat to ivory')
            r.color_ramp.interpolation='EASE';a,b=r.color_ramp.elements
            a.position=.078;a.color=(.73,.114,.19,1);b.position=.43;b.color=ma.diffuse_color
            wire(v,r.inputs[0]);base=r.outputs[0]
        else:
            # Follow the existing seasonal colour keys by copying their socket into a named RGB control.
            c=n('ShaderNodeRGB',7,3 if pr.type=='BSDF_PRINCIPLED'else -5,'Season keys');c.outputs[0].default_value=pr.inputs[0].default_value
            tree=ma.node_tree;action=tree.animation_data.action
            path=pr.inputs[0].path_from_id('default_value')
            for fc in list(action.fcurves):
                if fc.data_path==path:fc.data_path=c.outputs[0].path_from_id('default_value')
            base=c.outputs[0]
        tint=n('ShaderNodeMixRGB',12,1 if pr.type=='BSDF_PRINCIPLED'else -4,'Fine veins')
        tint.inputs[2].default_value=(.885,.4,.519,1)if petal else (.26,.325,.074,1)
        wire(tinted,tint.inputs[0]);wire(base,tint.inputs[1])
        surface=n('ShaderNodeMixRGB',13,1 if pr.type=='BSDF_PRINCIPLED'else -4,'Mottling');surface.blend_type='MULTIPLY'
        surface.inputs[0].default_value=.123 if petal else .26;wire(broad.outputs[0],surface.inputs[2]);wire(tint.outputs[0],surface.inputs[1]);wire(surface.outputs[0],pr.inputs[0])
    grain=mt('MULTIPLY',tex.outputs[0],.41,8,-2)
    height=mt('ADD',tinted,grain,10,-2);bump=n('ShaderNodeBump',12,-2,'Fine relief')
    bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.00025 if petal else .00063
    wire(height,bump.inputs['Height']);wire(bump.outputs[0],ns['Principled BSDF'].inputs['Normal'])
    for p in ns:
        if p.type in {'BSDF_PRINCIPLED','BSDF_TRANSLUCENT','MIX_SHADER','OUTPUT_MATERIAL'}:p.location.x+=610
for i in range(4):draw(D.materials['Five petals | ivory %d'%i],True)
for i in range(10):draw(D.materials['Yoshino | leaf flush %02d'%i],False)
S=bpy.context.scene;S['macro_preset']='Botanical / optional close-up only';S.frame_set(440)
if '--' in sys.argv and sys.argv[-1].lower().endswith('.blend'):
    new=Path(sys.argv[-1]).resolve()
    assert not new.exists() and new!=Path(bpy.data.filepath).resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(new),compress=True)
