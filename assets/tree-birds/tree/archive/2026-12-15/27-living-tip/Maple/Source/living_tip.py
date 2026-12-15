"""Continue the signed Japanese maple, without replacing an inherited scene."""
from pathlib import Path
import json,hashlib,sys
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
import sockets,apex,drift,scars,reading
BASE='69af48233a890abb08fb89e99703cf9120cf3ca816e6e54dfcfeb7452ea8098f'
S=bpy.context.scene;O=next(s for s in D.scenes if s.get('origin_parent_sha256'))
def log(*a):print('LIVING TIP',*a,flush=True)
def col(s,name):
    c=D.collections.new('The Living Tip | '+name);s.collection.children.link(c);return c
def main():
    path=Path(D.filepath);out=Path(sys.argv[-1]).resolve()
    h=hashlib.sha256(path.read_bytes()).hexdigest();assert h==BASE and not out.exists()
    assert S.name=='Maple | Between the Lobes' and S.frame_end==3120 and O.frame_end==168 and len(D.scenes)==2
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    source=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
    axis=next(x for x in source['axes']if x['asset']=='Wood '+S['tree_root_id'])
    tip=col(O,'Living end and original leaf seats');air=col(O,'The early leaves in the air and at rest');cork=col(O,'Small closure marks')
    carry=col(S,'The same early litter at the inherited first frame')
    W=bpy.context.window;W.scene=O;W.view_layer=O.view_layers['Above the soil']
    log('from exact signed archive',h)
    joints=sockets.build(O,source,axis);log('stable anatomical seats',joints['seed_ring'],joints['true_ring'])
    head=apex.build(O,tip,axis['origin']);log('native apex joined',head['shaft_rings'])
    drops=drift.film_fall(O,S,air,carry,joints,source);assert len(drops)==4
    traces=scars.build(O,cork,drops,D.objects[axis['origin']]);assert len(traces)==4
    V=reading.build(O,S);log('continuous live reading',V['frames'])
    # Keep explanation dedicated to what is below the soil.
    R=O.view_layers['Explanatory section'].layer_collection
    for c in (tip,air,cork):next(k for k in R.children if k.collection==c).exclude=True
    packet=dict(parent_sha256=h,parent_commit='01140856ae04823997642c377ee6ce998a0a8ed8',parent_blob='21132363e553868ab2eea7082dc4fed6641fa541',
                growing_seats=joints,plumule=head,leaf_release=drops,small_marks=traces,reading=V,
                existing_scenes=[O.name,S.name],existing_lengths=[O.frame_end,S.frame_end],original_cameras=[O.camera.name,S.camera.name])
    S['living_tip_parent_sha256']=h;O['living_tip_parent_sha256']=h
    D.texts.new('The Living Tip | Native ledger').from_string(json.dumps(packet,ensure_ascii=False,separators=(',',':')))
    D.texts.new('The Living Tip | Start here').from_string("""The exact same native Maple, from the landed wing to the recurring seasons.
• Where the Wing Fell · origin (1–168): the earliest stem grows above its fixed seed-leaf pair, its live tip is rounded, the triangular pair grows from its own fixed node, and the four earlier leaf blades release separately. Open OA for the macro, or OC with the explanatory section for the below-ground root. The original origin portrait remains.
• Between the Lobes (1–3120): the original native tree and its cameras are preserved. Four new small leaves that are already at rest carry into its first frame; they gradually settle below the later grass. F, the fixed B and the dedicated PL all keep their previous roles.
• One continuous life (1–3287): two live camera-fed scene strips, not an external movie or a rebuild. The redundant origin frame 168 is replaced by its identical inherited first frame at 168 in the reading. The signed ages and seasonal keys are not shifted in either source scene.
The dates describe authored Blender development, not a diagnosis or a schedule for wild seedlings. There is no app change.
""")
    for name in ('living_tip.py','sockets.py','apex.py','drift.py','scars.py','reading.py','growth.py','first_green_utils.py'):
        D.texts.new('The Living Tip | '+name).from_string((H/name).read_text())
    O.frame_set(1);S.frame_set(1);W.scene=S
    assert bpy.context.scene==S and len(D.scenes)==3
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    log('saved',out.stat().st_size)
if __name__=='__main__':main()
