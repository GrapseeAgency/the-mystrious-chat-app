"""A different autumn transit on the existing Yoshino; no new leaves or ground."""
import bpy,sys,hashlib,json,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes,schema
D=bpy.data;S=bpy.context.scene
z=sys.argv.index('--')
out,receipt=map(lambda p:Path(p).resolve(),sys.argv[z+1:z+3])
variant=sys.argv[z+3] if len(sys.argv)>z+3 else 'C'
assert variant in ('A','B','C')
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=Path(D.filepath).resolve()
base=H(P)
assert base in ('09d9b3987b21b5d041c2e9f47d94e0c1a135db4f080beb0303d74d94c415c2fc',
                '963fb4964c8c2278341f266c9cac484e2933ce6e3c3547d7a33811eaa7a9ef73')
assert S['revision']=='Opening Canopy' and S['opening_canopy_templates']==22
banks=['04 • Leaf fans','Fan | alternate blades']
stem_graph='Yoshino • 04 • Leaf fans'
old=D.node_groups[stem_graph]
attachments=[]
for k in banks:
    o=D.objects[k]
    m=next(m for m in o.modifiers if m.type=='NODES' and m.node_group==old)
    assert o.data.attributes.get('autumn_socket') and o.data.attributes.get('salt')
    attachments.append((o,m))
G=old.copy()
G.name='Quiet Fall | earlier landing on the original Yoshino paths'
N=Nodes(G)
V=N.nodes
def source(socket):
    assert len(socket.links)<=1
    return socket.links[0].from_socket if socket.is_linked else socket.default_value
def sw(c,a,b,label,x,y):
    n=N.add('GeometryNodeSwitch',label,x,y);n.input_type='FLOAT'
    for k,v in [('Switch',c),('False',a),('True',b)]:N.feed(v,n.inputs[k])
    return n.outputs[0]
range_node=V['Map Range.004']
assert range_node.label=='Variable flight • leaves'
assert V['Math.046'].operation=='MULTIPLY'
flight=range_node.outputs['Result']
limit=range_node.inputs['From Max'];first=source(range_node.inputs['From Min']);prior=source(limit)
assert isinstance(prior,bpy.types.NodeSocket) and prior.node.name=='Math.057'
xs=min(n.location.x for n in V);ys=min(n.location.y for n in V)-350
t=V['Scene Time'].outputs['Frame']
gate=N.math('GREATER_THAN',t,1480.,'Only this established crown’s autumn',xs,ys)
root_h=N.attr('autumn_socket','Original captured point at each leaf seat',xs,ys-160,typ='FLOAT_VECTOR')
split=N.add('ShaderNodeSeparateXYZ','Higher leaves still have longer to travel',xs+210,ys-160);N.feed(root_h,split.inputs[0])
h=N.map(split.outputs['Z'],0.,7.55,0.,1.,'Motion scale based on leaf-seat height',xs+410,ys-160,curve='LINEAR')
h=N.math('SQRT',h,0.,'Height-dependent fraction of transit',xs+600,ys-160)
salt=V['Named Attribute.003'].outputs['Attribute']
assert V['Named Attribute.003'].inputs['Name'].default_value=='salt'
lo,by_height,variation,gravity={'A':(.46,.19,.12,1.12),'B':(.53,.18,.09,1.09),'C':(.39,.20,.12,1.15)}[variant]
hh=N.math('MULTIPLY',h,by_height,'Upper crown gets a gentler glide',xs+800,ys-160)
ss=N.math('MULTIPLY',salt,variation,'Keep the original variation between leaves',xs+800,ys-330)
ratio=N.math('ADD',N.math('ADD',hh,ss,'A different descent for each leaf',xs+1010,ys-160),lo,
             'Transit fraction, never a new season clock',xs+1210,ys-160)
old_span=N.math('SUBTRACT',prior,first,'Original onset and destination',xs+800,ys-515)
span=N.math('MULTIPLY',old_span,ratio,'Reduce hovering, not the number of leaves',xs+1430,ys-255)
finish=N.math('ADD',first,span,'Reach the same previously authored ground point earlier',xs+1640,ys-255)
end=sw(gate,prior,finish,'Original early seasons remain untouched',xs+1860,ys-215)
N.feed(end,limit)
# Do not alter horizontal drift, orientation, landing release or the high-detail
# Renewal petiole field. Only ease the vertical onset from the retained socket.
raw=N.math('POWER',flight,gravity,'Fall gently out of the attached pose, then descend',xs+1430,ys-525)
interior=N.math('MULTIPLY',N.math('GREATER_THAN',flight,1e-6,'Still attached is zero',xs+1210,ys-735),
    N.math('LESS_THAN',flight,.999999,'On the ground is one',xs+1210,ys-925),'No departure or endpoint offsets',xs+1450,ys-740)
switch=N.math('MULTIPLY',gate,interior,'Autumn descent only',xs+1690,ys-660)
settling=sw(switch,flight,raw,'Keep the exact attached and settled endpoints',xs+1850,ys-520)
sockets=[i for i in V['Math.046'].inputs if any(l.from_socket==flight for l in i.links)]
assert len(sockets)==1,N.group.name
N.feed(settling,sockets[0])
# Only leaves that already reached the floor carry a local weathering age.
# The field stays on the instance domain after instancing. The existing leaf
# shader reads it as an optional per-instance value, leaving the living blade
# and all other instancers on their original material response.
painted=[]
if variant=='C':
    since=N.math('SUBTRACT',V['Math.015'].outputs[0],end,'Time since this individual leaf settled',xs+2050,ys-215)
    aged=N.map(since,.008,.092,0.,1.,'Fresh falls remain gold; older litter tones down',xs+2270,ys-215)
    rest=N.math('GREATER_THAN',flight,.999999,'Litter only, never newly detaching or in the air',xs+2040,ys-430)
    gain=N.math('ADD',.55,N.math('MULTIPLY',salt,.36,'Keep variation in the fallen leaves',xs+2025,ys-725),
                'Shade variation per settled leaf',xs+2250,ys-720)
    weather=N.math('MULTIPLY',N.math('MULTIPLY',aged,rest,'An old leaf must already be on the ground',xs+2510,ys-365),
                  N.math('MULTIPLY',gate,gain,'Only the established autumn',xs+2490,ys-685),
                  'Weathering age on the original leaf instance',xs+2750,ys-440)
    instance=V['Instance on Points']
    prior_points=source(instance.inputs['Points'])
    native=N.store(prior_points,'quiet_fall_litter',weather,'Weathering only on the existing fallen blades',xs+2990,ys-130)
    N.feed(native,instance.inputs['Points'])
    blades=D.collections['D | Serrate blades with petiole']
    per_blade=[{a for a in leaf.data.materials if a and a.name.startswith('Yoshino | leaf flush ')}for leaf in blades.objects]
    assert len(per_blade)==22 and all(len(m)==1 for m in per_blade)
    used=set().union(*per_blade)
    for material in sorted(used,key=lambda a:a.name):
        t0=material.node_tree
        X=Nodes(t0)
        bs=[(n,'Base Color' if n.type=='BSDF_PRINCIPLED' else 'Color')for n in t0.nodes if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')]
        assert len(bs)==2,(material.name,[(n.name,n.type)for n,s in bs])
        src=bs[0][0]
        x,y=src.location
        f=X.add('ShaderNodeAttribute','Local age of a leaf after settling',x-570,y-650)
        f.attribute_type='INSTANCER';f.attribute_name='quiet_fall_litter'
        f=X.math('MULTIPLY',f.outputs['Fac'],.83,'Original veins and colour still show through',x-350,y-650)
        for j,(nd,socket) in enumerate(bs):
            i=nd.inputs[socket]
            r=X.add('ShaderNodeMixRGB','Dry ochre in the grass, not a change to the canopy',x-110,y-625-j*190)
            r.blend_type='MULTIPLY'
            a=source(i)
            X.feed(a if isinstance(a,bpy.types.NodeSocket) else tuple(a),r.inputs[1])
            r.inputs[2].default_value=(.36,.43,.54,1.)
            X.feed(f,r.inputs[0]);X.feed(r.outputs['Color'],i)
        painted.append(material.name)
    assert len(painted)==10,len(painted)
# Explicitly store the original native group, action, and each source mesh.
old.use_fake_user=True
for o,m in attachments:m.node_group=G
assert D.objects['Renewal | petioles and blades'].modifiers[-1].node_group!=G
S['quiet_fall_source_sha256']=base
S['quiet_fall_affected_banks']=json.dumps(banks,ensure_ascii=False)
S['quiet_fall_scope']='Shorter age-gated fall on the two established blade banks. Same individual release order and ground endpoints. Original detailed Renewal release remains intact. Variant C tones older settled leaves without replacing them.'
S['revision']='The Quiet Fall'
bpy.context.preferences.filepaths.save_version=0
out.parent.mkdir(parents=True,exist_ok=True)
assert out!=P and not D.libraries
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
receipt.write_text(json.dumps(dict(parent='Opening Canopy, exact sealed cloud archive',source=P.name,source_sha256=base,
    output=out.name,raw_sha256=H(out),banks=banks,variant=variant,leaf_age_gate_start=1480,
    duration_fraction_parameters=[lo,by_height,variation],vertical_easing_exponent=gravity,aged_litter_skin_materials=painted,
    prior_graph=old.name,transport_graph=G.name,old_clock=old.animation_data.action.name if old.animation_data and old.animation_data.action else None,
    new_clock=G.animation_data.action.name if G.animation_data and G.animation_data.action else None),indent=2,ensure_ascii=False))
print('SAVED',out.name,out.stat().st_size,variant,flush=True)
