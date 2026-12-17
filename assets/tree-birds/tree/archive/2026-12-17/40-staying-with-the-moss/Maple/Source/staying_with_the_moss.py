"""Press and wear the existing autumn leaves down in place, rather than through the soil."""
from pathlib import Path
import bpy,sys,json,hashlib
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import D, new, attach, op, combo
BASE='7614a7b6cac96930cc5ae8da4d8cfc0585414b7bbdb150678ec4d920a7ee4524'
MAIN='8bbffe302c7ed3e1d7f0f7081fcaff34c57da3ef'
NS='Maple | Staying with the Moss · '
OLD='Windrows | memory of the last leaf'
CURVE= (.60,.82,1.48)
DEEP=.0048
KEYS=['The previous leaf is still here']
def h(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def lit(g0):
    g=g0.copy();g.name=NS+'Same autumn, weathered in place'
    g0.use_fake_user=True
    inst=g.nodes['A leaf remains after the tree moves on'];m=g.nodes['Height above the moss']
    before=g.nodes['Bank takes the paper'].outputs['Result'];assert m.inputs[1].links[0].from_socket==before
    orig=inst.inputs['Scale'].links[0].from_socket;assert orig.node.name=='chord_m'
    lowest=abs(before.node.inputs['To Min'].default_value); assert .118<lowest<.12
    x,y=before.node.location.x+280,before.node.location.y-255
    def q(op0,a,b,txt,xy):return op(g,op0,a,b,NS+txt,x+xy[0],y+xy[1])
    descent=q('MULTIPLY',before,DEEP/lowest,'Compressed only a few millimetres',(214,389))
    attach(g,m,1,descent)
    oldProgress=q('MULTIPLY',before,-1./lowest,'The same original weathering progress',(0,166))
    a=new(g,'ShaderNodeClamp',NS+'Only the original late weathering window',x+205,y+146)
    attach(g,a,'Value',oldProgress);attach(g,a,'Min',0.);attach(g,a,'Max',1.);age=a.outputs['Result']
    remaining=q('SUBTRACT',1.,age,'The remaining thin blade footprint',(418,155))
    costs=[q('MULTIPLY',q('POWER',remaining,k,('Toothed sides wear','Tips fray back','The old blade presses flatter')[j],(602,145-180*j)),orig,
             ('Same width basis','Same length basis','Same thickness basis')[j],(802,152-180*j))for j,k in enumerate(CURVE)]
    worn=combo(g,costs,NS+'Residual footprint, not a free drop',x+1011,y+40)
    b=q('GREATER_THAN',age,0.,'Exact bypass until that leaf has weathered',(408,-102))
    s=new(g,'GeometryNodeSwitch',NS+'Fresh touchdown is exactly the inherited leaf',x+1183,y+111);s.input_type='VECTOR'
    for k,a in [('Switch',b),('False',orig),('True',worn)]:attach(g,s,k,a)
    attach(g,inst,'Scale',s.outputs[0])
    assert inst.inputs['Selection'].links[0].from_node.name=='Resting on the leaves'
    g['original_ground_group']=g0.name;g['local_scaling_rates']=CURVE
    g['maximum_original_weathering_displacement_m']=lowest
    g['maximum_new_weathering_displacement_m']=DEEP
    g['diagnostic_selected_node']=inst.name
    g['diagnostic_decay_node']=age.node.name
    g['private_source_graph_replaced']=False
    return g
def edit():
    p=Path(D.filepath);assert h(p)==BASE
    S=D.scenes['Maple | Between the Lobes']; G=D.node_groups[OLD]
    native=lit(G);seen={}; rows=[]
    for o in S.objects:
        if o.type!='MESH':continue
        for m in o.modifiers:
            if m.type!='NODES' or not m.node_group:continue
            old=m.node_group
            hooks=[n.name for n in old.nodes if n.type=='GROUP'and n.node_tree==G]
            if not hooks:continue
            assert hooks==KEYS
            key=old.name
            if key not in seen:
                b=old.copy();b.name=NS+str(len(seen)+1).zfill(2)+' · existing leaf event stack'
                old.use_fake_user=True
                b.nodes[hooks[0]].node_tree=native;seen[key]=b
            m.node_group=seen[key]
            rows.append(dict(actor=o.name,modifier=m.name,stored_outer=key,active_outer=seen[key].name,call=hooks[0],stations=len(o.data.vertices)))
    assert len(rows)==12 and len(seen)==5
    led=dict(parent_commit=MAIN,parent_sha256=BASE,actors=rows,edited_only='The existing ground-state leaf branch. Same lifetime, contact, XY slide, bounce, rest angle, landing depth, original wing seeds, leaves in the air and crown; old ground group also kept.',
      old_group=G.name,active_group=native.name,weathering_displacement_m=DEEP,axes_multipliers_from_same_original_weathering=CURVE)
    D.texts.new(NS+'Edit ledger').from_string(json.dumps(led,indent=2,ensure_ascii=False))
    D.texts.new(NS+'Start here').from_string('''The living Japanese maple, leaf timing and its little flights are unchanged. Work starts after the landing, only as old leaves naturally fold into the ground bed. The original hollow sinking area has been replaced with a nearly fixed footprint centre: each existing leaf wears slowly from its edges and presses into the moss a few millimetres, instead of sliding down through it. The prior leaf groups and all original joints remain available. Thin area loss is an authored decay impression, not material or collision physics.''')
    D.texts.new(NS+'staying_with_the_moss.py').from_string((H/'staying_with_the_moss.py').read_text())
    return led
def main(o,r):
    assert not o.exists(); L=edit()
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    bpy.ops.wm.save_as_mainfile(filepath=str(o.resolve()),compress=True)
    r.write_text(json.dumps(L,indent=2,ensure_ascii=False))
    print('MOSS NATIVE SAVE',o.stat().st_size,flush=True)
if __name__=='__main__': main(*map(Path,sys.argv[sys.argv.index('--')+1:]))
