"""Let the same young / sheltered leaves feel the same breeze while they are attached."""
from pathlib import Path
import bpy,sys,json,hashlib,math,numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from first_green_utils import D,new,attach,op,ramp,attr,vec,stamp
BASE='81a62227d461f258da8fa24b2ef9b841c7944e4bc23a4ba8f18cee4d5fb362dd'
PARENT='38c066b04b01bfd49e6fee9009138f3b169c609e'
KEPT='Maple | A Quieter Fall · Retimed leaf flight 01'
OLD='Maple | A Quieter Fall · Retimed leaf flight 02'
NS='Maple | Breath in the Crown · '
REST='breath_original_seat'
FAN='breath_sheltered_fan'
ACT=('Acer | young leaf pairs · original node stations','Acer | sheltered lateral fans')
def role(g,planned):
    source=next(q for q in g.nodes[planned['source']['node']].outputs if q.identifier==planned['source']['id'] and q.enabled)
    dst=g.nodes[planned['orientation_signal']['node']]
    target=next(q for q in dst.inputs if q.identifier==planned['orientation_signal']['id'])
    assert target.is_linked and len(target.links)==1 and target.links[0].from_socket==source
    assert source.node.bl_idname=='GeometryNodeInputNamedAttribute' and source.node.inputs['Name'].default_value=='sway'
    return source,target
def configure(spec):
    original=D.node_groups[OLD]
    clone=original.copy();clone.name=NS+'A shared wind through the younger leaves'
    original.use_fake_user=True
    source,target=role(clone,spec)
    x,y=target.node.location.x-2700.,target.node.location.y-456.
    nodes=0
    def at():
        nonlocal nodes
        q=(x+196*(nodes//5),y-207*(nodes%5));nodes+=1;return q
    def m(opr,a,b,label):return op(clone,opr,a,b,'BREATH | '+label,*at())
    def smooth(a,lo,hi,start,end,label):return ramp(clone,a,lo,hi,start,end,'BREATH | '+label,*at())
    def dot(a,b,label):
        node=new(clone,'ShaderNodeVectorMath','BREATH | '+label,*at()); node.operation='DOT_PRODUCT'
        attach(clone,node,0,a);attach(clone,node,1,b);return node.outputs['Value']
    def a(key,typ):return attr(clone,key,typ,*at())
    frame=clone.nodes['Synthetic day'].outputs['Frame']
    q=clone.nodes['Season · 0 → 180'].outputs['Value']
    first=smooth(frame,5.,23.,0.,1.,'Nothing on the exact handoff frame')
    open0=smooth(q,8.,28.,0.,1.,'Ease in after opening')
    close0=smooth(q,81.,101.,1.,0.,'Quiet before autumn release')
    gate=m('MULTIPLY',first,m('MULTIPLY',open0,close0,'Between opening and autumn'),'Only the living spring and summer')
    p=a(REST,'FLOAT_VECTOR')
    sep=new(clone,'ShaderNodeSeparateXYZ','BREATH | Use the exact native socket height',*at());attach(clone,sep,0,p)
    blend=smooth(sep.outputs['Z'],.44,3.30,.61,.49,'Let the upper bough keep a little more individual flutter')
    amp=m('MULTIPLY',gate,blend,'A shared component without marching in sync')
    lin=dot(p,(4.18,-3.11,1.73),'Gradual lag from one branch to the next')
    k=dot(p,(1.22,.74,-.57),'A little asymmetry through space')
    wiggle=m('MULTIPLY',m('SINE',k,None,'Not a uniform propagation plane'),.26,'A small bend in the passing wind')
    field=m('ADD',m('ADD',lin,.65,'Old breeze reference'),wiggle,'One soft gust moving across the original young wood')
    delta=m('SUBTRACT',field,source,'Only compare to the old local phase')
    folded=m('SUBTRACT',m('FLOORED_MODULO',m('ADD',delta,math.pi,'A bound turn'),math.tau,'Nearest angular branch'),math.pi,'Shortest signed angle')
    phase=m('ADD',source,m('MULTIPLY',amp,folded,'The original individual flutter is still there'),'Near leaves now breathe together')
    check=m('GREATER_THAN',gate,0.,'Bypass exactly outside the safe window')
    switch=new(clone,'GeometryNodeSwitch','BREATH | Native autumn, winter and first frame untouched',*at());switch.input_type='FLOAT'
    attach(clone,switch,'Switch',check);attach(clone,switch,'False',source);attach(clone,switch,'True',phase)
    # Keep the former phase sum and all its air/drift consumers. The
    # adjusted phase feeds only the two established attached flutter paths.
    prior=spec['old_phase_sum'];new_clock=spec['seed_time']
    old=next(q for q in clone.nodes[prior['node']].outputs if q.identifier==prior['id'])
    clock=next(q for q in clone.nodes[new_clock['node']].outputs if q.identifier==new_clock['id'])
    qb=m('ADD',clock,switch.outputs[0],'The same original local flutter clock')
    sheltered=m('GREATER_THAN',a(FAN,'FLOAT'),.5,'Only one angle per phase of this tree')
    for ref in spec['orientation_consumers']:
        dst=next(i for i in clone.nodes[ref['node']].inputs if i.identifier==ref['id'])
        assert dst.is_linked and dst.links[0].from_socket==old
        selector=new(clone,'GeometryNodeSwitch','BREATH | Keep the other leaf angle ('+ref['node']+')',*at())
        selector.input_type='FLOAT'
        attach(clone,selector,'Switch',sheltered)
        late=ref['node']=='Math.006'
        attach(clone,selector,'False',old if late else qb)
        attach(clone,selector,'True',qb if late else old)
        clone.links.new(selector.outputs[0],dst)
    assert target.links[0].from_socket==source
    clone['breath_original_group']=OLD;clone['breath_rotation_only_input']=', '.join(k['node'] for k in spec['orientation_consumers'])
    clone['breath_gate_node']=gate.node.name;clone['breath_phase_node']=switch.name
    return clone
def read(x):return hashlib.sha256(x.read_bytes()).hexdigest()
if __name__=='__main__':
    plan,out,note=map(Path,sys.argv[sys.argv.index('--')+1:])
    assert read(Path(D.filepath))==BASE and not out.exists()
    spec=json.loads(plan.read_text())
    assert tuple(spec['actors'])==ACT and spec['parent_sha256']==BASE
    G=configure(spec)
    S=D.scenes['Maple | Between the Lobes']
    actors=[]
    for k in ACT:
        o=D.objects[k];src=o.data
        assert o in tuple(S.objects)
        assert src.attributes.get(REST) is None and src.attributes.get(FAN) is None
        coords=np.empty(len(src.vertices)*3,'f');src.vertices.foreach_get('co',coords)
        stamp(o,REST,coords.reshape(-1,3))
        stamp(o,FAN,np.full(len(src.vertices),float(k==ACT[1]),'f'))
        m0=[m for m in o.modifiers if m.type=='NODES'and m.node_group and m.node_group.name==OLD]
        assert len(m0)==1
        m,=m0;m.node_group=G
        actors.append(dict(actor=o.name,mesh=src.name,active_angle='torsion' if k==ACT[0] else 'pitch',source_rest_sites=len(src.vertices),rest_sha256=hashlib.sha256(coords.tobytes()).hexdigest()))
    assert D.node_groups[KEPT]
    notes=dict(parent_sha256=BASE,main_parent=PARENT,actors=actors,prior_graph=OLD,current_graph=G.name,untouched_mature_graph=KEPT,
       target_plan=spec,frame_gate=dict(fade_in=[5,23],year_offset=51,year_length=180,open=[8,28],preautumn_close=[81,101]),
       scope='One inherited leaf-orientation channel per bank: original young torsion and sheltered adult pitch, preserving geometry and original leaf pivots. A coordinate attribute repeats the parent native socket coordinates; a second attribute marks which angle this bank can use. Origin, wood, seeds, buds, blossom, dry leaves and the existing autumn/landing logic are unchanged.')
    S['breath_parent_sha256']=BASE
    D.texts.new(NS+'Authoring ledger').from_string(json.dumps(notes,indent=2,ensure_ascii=False))
    D.texts.new(NS+'Start here').from_string('''Nearby leaves on the original young branches feel more of the same slowly travelling wind, while each retains its own movement. Only existing young twist and sheltered adult pitch change during active spring and summer; important existing young pitch and sheltered torsion remain exact. Both exact age-camera tracks, the former autumn leaves and winter remain where they were. The early origin is still on its own original strip. This is an artist's wind study, not measured flow or physics.''')
    D.texts.new(NS+'breath.py').from_string((HERE/'breath.py').read_text())
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    note.write_text(json.dumps(notes,indent=2,ensure_ascii=False))
    print('BREATH SAVED',out.stat().st_size,len(actors),G.name,flush=True)
