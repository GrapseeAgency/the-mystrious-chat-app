"""Continue the same two earliest true lateral forks from the signed Blender tree."""
import json,hashlib,sys
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from seats import fixed_origin,NS
from wood import narrow
from endcaps import round_end
BASE='5bdba8fc3197092f59273e8e269d6e1e3b09ff46facdb823aab3d30f5dd2828a'
MAIN='101f39206eb3b88ce8e9bd0fa931359660501904'
BLOB='f5fce2d91335240d73bd7e1cc0c836984183eb73'
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];T=D.scenes['Maple | One continuous life']
def add(scene,label):
    c=D.collections.new(NS+label);scene.collection.children.link(c);return c
def main():
    out=Path(sys.argv[-1]).resolve()
    joined=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
    assert joined==BASE and not out.exists()
    assert len(D.scenes)==3 and (O.frame_end,S.frame_end,T.frame_end)==(168,3120,3287)
    assert [(a.frame_final_start,a.frame_final_end)for a in sorted(T.sequence_editor.sequences,key=lambda q:q.frame_start)]==[(1,168),(168,3288)]
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    early=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
    W=bpy.context.window;W.scene=O;W.view_layer=O.view_layers['Above the soil']
    origin=add(O,'The first two fork shoulders')
    inherited=add(S,'The same two native shoulders in the established tree')
    axis={q['asset']:q for q in early['axes']}
    data=[]
    for prefix,ring,full in (('a6e2bf1',9,104),('2a5dfea',8,128)):
        name=next(n for n in axis if n.startswith('Wood '+prefix))
        C=D.objects[name];P=D.objects['Wood '+C['source_parent_id']]
        a=axis[C.name];b=axis[P.name]
        k=D.objects[a['origin']];n=D.objects[b['origin']]
        leaves=[D.objects[x['name']]for x in early['leaf_instances']if x['shaft']==name]
        print('SAME FORK ANATOMICAL SEAT',prefix,ring,a['emerges'],full,len(leaves),flush=True)
        c=fixed_origin(k,n,ring,a['emerges'],full,leaves)
        d=narrow(origin,n,k,ring,a['emerges'])
        e=narrow(inherited,P,C,ring)
        data.append(dict(id=prefix,origin=c,origin_shoulder=d,established=e))
    terminal=[]
    for prefix,fade,end in (('7928c74',96,102),('69992a4',106,113),('21eb964',117,123),('2e31c1c',145,158)):
        a=next(axis[n] for n in axis if n.startswith('Wood '+prefix))
        terminal.append(round_end(origin,D.objects[a['origin']],a['emerges'],fade,end))
    # Preserve the below-soil explanatory layer and both original camera tracks.
    R=O.view_layers['Explanatory section'].layer_collection
    next(k for k in R.children if k.collection==origin).exclude=True
    O['same_fork_parent_sha256']=S['same_fork_parent_sha256']=BASE
    T['same_fork_parent_sha256']=BASE
    note=dict(parent_sha256=BASE,parent_commit=MAIN,parent_blob=BLOB,
          original_cameras=[O.camera.name,S.camera.name],timeline=dict(scene=T.name,frames=T.frame_end,original_boundaries=[1,168,3288]),
          forks=data,terminal=terminal)
    D.texts.new(NS+'Native ledger').from_string(json.dumps(note,ensure_ascii=False,separators=(',',':')))
    D.texts.new(NS+'Start here').from_string('''The same early Japanese maple: two original side shoots now extend from their own fixed parent stations rather than appearing a few millimetres beyond a growing shoot. Their original leaves follow that same motion. The next four exposed leader sections carry small rounded active ends until their own following growth takes over. At the handoff the correction is already zero.
The small adjacent bark shoulders sample both actual shafts, and stay native to those two wood junctions as the established tree matures. When tissue grows over a buried twig, it does not generate a new branch. Original clocks, cameras, files and live 3,287-frame reading are preserved.
The youngest branches are illustrative authored development; this is still a Blender scene rather than a biological simulation or live app.
''')
    for p in ('same_fork.py','seats.py','wood.py','endcaps.py','first_green_utils.py','growth.py'):
        D.texts.new(NS+p).from_string((H/p).read_text())
    S.frame_set(1);O.frame_set(1);W.scene=S
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print('SAME FORK SAVED',out.stat().st_size,flush=True)
main()
