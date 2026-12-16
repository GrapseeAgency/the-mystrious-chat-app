"""One small attached-leaf response to the original local native wood deformation."""
from pathlib import Path
import hashlib,json,sys,math
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import D,bpy,new,attach,op,ramp,attr,vec,group
from cage_reference import make as make_still_reference
BASE='0b0d4a671f470c65149dfd1172641d6b433e51b54442402f19a4d2156297aaf1'
PARENT='3674feef1450254997316415746df4938d2f2c2f'
NS='Maple | Wind at the Fork · '
REF='fork_rest_immediately_before_native_wind'
QUIET='fork_same_branch_with_only_the_old_wind_held'
DELTA='fork_difference_from_the_same_still_branch'
def save_ref():
    g,a,b=group(NS+'Read the wood before it bends',[('Original foliage sockets','Geometry')],[('Same sockets and wind reference','Geometry')],-434,433)
    g.is_modifier=True
    q=new(g,'GeometryNodeInputPosition','The actual pre-wind native socket',-411,954)
    v=new(g,'GeometryNodeStoreNamedAttribute','Keep each socket’s own undisturbed coordinate',-188,1520)
    v.data_type='FLOAT_VECTOR';v.domain='POINT'
    attach(g,v,'Geometry',a.outputs[0]);attach(g,v,'Name',REF);attach(g,v,'Value',q.outputs['Position']);attach(g,b,0,v.outputs['Geometry'])
    return g
def still_and_restore():
    g,a,b=group(NS+'Sample the same branch without changing its original position',[('Temporarily quiet cage','Geometry')],[('Original pre-wind sockets plus quiet reference','Geometry')],-655,585)
    g.is_modifier=True
    now=new(g,'GeometryNodeInputPosition','Position with only past authored wind removed',-643,1040)
    r=attr(g,REF,'FLOAT_VECTOR',-420,803)
    n=new(g,'GeometryNodeStoreNamedAttribute','Store the still pose for this same native seat',-403,1485)
    n.data_type='FLOAT_VECTOR';n.domain='POINT'
    attach(g,n,'Geometry',a.outputs[0]);attach(g,n,'Name',QUIET);attach(g,n,'Value',now.outputs['Position'])
    v=new(g,'GeometryNodeSetPosition','Restore the exact original input before the true cage',-114,1485)
    attach(g,v,'Geometry',n.outputs['Geometry']);attach(g,v,'Position',r)
    attach(g,b,0,v.outputs['Geometry'])
    return g
def record_bend():
    g,a,b=group(NS+'Read only the original local bend',[('Native deformed sockets','Geometry')],[('Same sockets with native bend','Geometry')],-640,500)
    g.is_modifier=True
    p=new(g,'GeometryNodeInputPosition','Actual original post-lattice position',-606,988)
    r=attr(g,QUIET,'FLOAT_VECTOR',-615,760)
    d=vec(g,'SUBTRACT',p.outputs['Position'],r,'Difference from same age without selected wind keys',-378,1010)
    n=new(g,'GeometryNodeStoreNamedAttribute','Record without altering the socket',-122,1520)
    n.data_type='FLOAT_VECTOR';n.domain='POINT'
    attach(g,n,'Geometry',a.outputs[0]);attach(g,n,'Name',DELTA);attach(g,n,'Value',d);attach(g,b,0,n.outputs['Geometry'])
    return g
def make(old,row):
    g=old.copy();g.name=NS+row['key']+' attached wind'
    old.use_fake_user=True
    target=g.nodes['Combine XYZ'].inputs[row['angle']]
    assert target.is_linked and len(target.links)==1
    orig=target.links[0].from_socket
    x,y=target.node.location.x-3270.,target.node.location.y-640.
    k=0
    def at():
        nonlocal k
        a=(x+202*(k//5),y-204*(k%5));k+=1;return a
    def m(op0,a,b,name):return op(g,op0,a,b,'FORK | '+name,*at())
    def v(op0,a,b,name):return vec(g,op0,a,b,'FORK | '+name,*at())
    def a(tag,typ):return attr(g,tag,typ,*at())
    def sm(q,l,h,a,b,n):return ramp(g,q,l,h,a,b,'FORK | '+n,*at())
    def dot(a,b,label):
        n0=new(g,'ShaderNodeVectorMath','FORK | '+label,*at());n0.operation='DOT_PRODUCT'
        attach(g,n0,0,a);attach(g,n0,1,b);return n0.outputs['Value']
    delta=a(DELTA,'FLOAT_VECTOR')
    q0=delta.node.outputs['Exists']
    w=a('rest_facing','FLOAT_VECTOR')
    ax=new(g,'ShaderNodeVectorRotate','FORK | Read that bend in this leaf’s own rest facing',*at());ax.rotation_type='EULER_XYZ'
    axis=(1.,0.,0.)if row['angle']=='Y'else(0.,0.,1.)
    attach(g,ax,'Vector',axis);attach(g,ax,'Rotation',w)
    local=dot(delta,ax.outputs['Vector'],'A local signed push rather than one global lean')
    ratio=m('DIVIDE',m('MULTIPLY',local,row['polarity'],'A soft return rather than a permanent twist'),row['bend_scale_m'],'Relative movement of this branch')
    ring=m('SQRT',m('ADD',1.,m('MULTIPLY',ratio,ratio,'Bound even a strong bend'),'Always positive'),None,'A smooth ceiling')
    q=m('MULTIPLY',m('DIVIDE',ratio,ring,'No abrupt clamp'),row['outer_limit_rad'],'Small flex at the original pivot')
    frame=g.nodes['Synthetic day'].outputs['Frame'];phase=g.nodes['Season · 0 → 180'].outputs['Value']
    first=sm(frame,5.,20.,0.,1.,'Keep the exact earliest handoff')
    spring=sm(phase,8.,28.,0.,1.,'Rise during the original leaf opening')
    autumn=sm(phase,81.,101.,1.,0.,'Gone before the original autumn')
    last=sm(frame,2748.,2772.,1.,0.,'The old branch cage later becomes stationary')
    gate=m('MULTIPLY',q0,m('MULTIPLY',first,m('MULTIPLY',m('MULTIPLY',spring,autumn,'Living foliage only'),last,'No linger after the old cage stops'),'Same native calendar'),'The reference must genuinely exist')
    effect=m('MULTIPLY',gate,q,'Only a seated-leaf response')
    result=m('ADD',orig,effect,'Keep the original individual flutter')
    sw=new(g,'GeometryNodeSwitch','FORK | Exact original when this window is off',*at());sw.input_type='FLOAT'
    attach(g,sw,'Switch',m('GREATER_THAN',gate,0.,'Exact bypass'));attach(g,sw,'False',orig);attach(g,sw,'True',result)
    g.links.new(sw.outputs[0],target)
    g['fork_wind_original_group']=old.name;g['fork_wind_angle']=row['angle']
    g['fork_wind_delta_node']=delta.node.name;g['fork_wind_gate_node']=gate.node.name;g['fork_wind_effect_node']=effect.node.name;g['fork_wind_projection_node']=local.node.name
    return g
def hash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    plan,out,note=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists() and hash(Path(D.filepath))==BASE
    p=json.loads(plan.read_text());assert p['parent_sha256']==BASE
    S=D.scenes['Maple | Between the Lobes']
    cages={r['lattice_target']for r in p['roles']};assert len(cages)==1
    source=D.objects[next(iter(cages))]
    under=D.collections.new(NS+'Non-rendering reference cage');S.collection.children.link(under)
    quieter,reference=make_still_reference(source,under)
    cap=save_ref();restore=still_and_restore();post=record_bend();actors=[]
    for row in p['roles']:
        o=D.objects[row['actor']];assert o.name in S.objects
        w=o.modifiers[row['lattice_modifier']]
        assert w.type=='LATTICE' and w.object.name==row['lattice_target']
        active=o.modifiers[row['leaf_modifier']]
        assert active.type=='NODES' and active.node_group.name==row['original_leaf_group']
        actor_index=o.modifiers.find(w.name);i0=o.modifiers.find(active.name);assert actor_index<i0
        old=[t.name for t in o.modifiers]
        a0=o.modifiers.new(NS+'Capture without moving a socket','NODES');a0.node_group=cap
        o.modifiers.move(o.modifiers.find(a0.name),actor_index)
        m0=o.modifiers.new(NS+'Temporary comparison with original growth but no wind','LATTICE');m0.object=quieter;m0.strength=w.strength
        m0.vertex_group=w.vertex_group;m0.invert_vertex_group=w.invert_vertex_group
        o.modifiers.move(o.modifiers.find(m0.name),o.modifiers.find(w.name))
        a2=o.modifiers.new(NS+'Record quiet reference and restore original input','NODES');a2.node_group=restore
        o.modifiers.move(o.modifiers.find(a2.name),o.modifiers.find(w.name))
        a1=o.modifiers.new(NS+'Read only the existing lattice bend','NODES');a1.node_group=post
        o.modifiers.move(o.modifiers.find(a1.name),o.modifiers.find(w.name)+1)
        assert [t.name for t in o.modifiers if t.name not in (a0.name,m0.name,a2.name,a1.name)]==old
        g=make(active.node_group,row);active.node_group=g
        actors.append(dict(**row,capture_modifier=a0.name,reference_modifier=m0.name,restore_modifier=a2.name,read_modifier=a1.name,new_graph=g.name,full_original_modifier_order=old))
    assert len(actors) in (2,3)
    S['fork_wind_parent_sha256']=BASE
    r=dict(parent_sha256=BASE,main_parent=PARENT,actors=actors,author_plan=p,reference_cage=reference,scope='Compare the original native cage with a diagnostic copy in which only selected inherited wind shape channels are absent. Restore exact input coordinates before the original lattice and add restrained signed angular response to the original leaf-facing field only. No original vertices or wind rigs replaced. The original seasonal, axis, flight and calendar paths remain.',window='Native leaf-bearing phase only and exact bypass from day 101; unchanged dawn/handoff up to F5. Fade out F2748–2772 before the earlier wind animation stops varying; later inherited canopy positions stay exact.')
    D.texts.new(NS+'Native attachment ledger').from_string(json.dumps(r,indent=2,ensure_ascii=False))
    D.texts.new(NS+'Start here').from_string('''This is the original Japanese maple with the same living branches, leaf seats and annual cycle. A leaf at a moving branch now gives a little in the direction that branch is actually moving. The old slower and faster wind layers remain. The changes are tiny, tied to the native bend and absent before the first life handoff and throughout the old fall and winter. This is an authored study, not airflow mechanics or device playback.''')
    D.texts.new(NS+'wind_at_fork.py').from_string((H/'wind_at_fork.py').read_text())
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    note.write_text(json.dumps(r,indent=2,ensure_ascii=False))
    print('FORK WIND SAVED',out.stat().st_size,len(actors),flush=True)
