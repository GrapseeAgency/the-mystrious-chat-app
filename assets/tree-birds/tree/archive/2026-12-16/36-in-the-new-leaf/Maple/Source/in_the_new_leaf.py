"""Carry the existing living blade response into the same ten first palmate leaves.
No woody shapes, original opening transforms, set dressing or mature materials change.
"""
from pathlib import Path
import sys,hashlib,json
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import D,bpy,new,attach,op
BASE='f66626792f21f6b642e3bc6093ced20de05eac7ae7035535035dd51ff3b19dcf'
PARENT='c4765ba0a02db5a57d4b3e5d9914a4ea5f42e6fa'
NS='Maple | In the New Leaf · '
SC='Maple | Where the Wing Fell · origin'
PROP='new_leaf_native_opening_age'
PREFIX='Where the Wing Fell | True leaf '
def edit(strength):
    assert 0.<strength<=1.
    inp=Path(D.filepath); assert hashlib.sha256(inp.read_bytes()).hexdigest()==BASE
    S=D.scenes[SC]
    all_state=[(s.name,s.frame_end,s.frame_current,s.camera.name if s.camera else None)for s in D.scenes]
    orig=sorted((o for o in S.objects if o.type=='MESH' and o.name.startswith(PREFIX)),key=lambda o:o.name)
    assert len(orig)==10
    mats=set();rows=[]
    for o in orig:
        m=[m for m in o.data.materials if 'Lamina | two surfaces' in m.name]
        assert len(m)==1 and m[0].name.startswith('Where the Wing Fell | ')
        mats.add(m[0])
        A=o.animation_data.action
        assert A.users==1 and PROP not in o
        f=A.fcurves.find('hide_render')
        born=int(next(k.co.x for k in f.keyframe_points if k.co.y==0.))
        assert 76<=born<=140 and all(k.co.y in (0.,1.)for k in f.keyframe_points)
        # Existing shape unfolds over a much shorter time scale at the origin
        # than in the late annual camera. It has fully handed its exact
        # mature material back to the old canopy before the scene seam.
        end=min(157,born+28)
        points=[(1,0.),(born-1,0.),(born,120.),(end,167.),(168,167.)]
        o[PROP]=0.
        p='["'+PROP+'"]'
        for frame,v in points:
            o[PROP]=v;assert o.keyframe_insert(data_path=p,frame=frame,group=NS+'This exact leaf')
        q=A.fcurves.find(p)
        assert q
        for k in q.keyframe_points:k.interpolation='LINEAR'
        rows.append(dict(object=o.name,first_visible=born,full_original_look_by=end,shader_keys=points,material=m[0].name))
    users=set()
    for m in sorted(mats,key=lambda x:x.name):
        users.update(o.name for o in D.objects if o.type=='MESH' and any(slot.material==m for slot in o.material_slots))
        g=m.node_tree;q=g.nodes['fg_after_break'];orig_factor=g.nodes['Give the old key control back']
        assert q.attribute_type=='INSTANCER' and q.attribute_name=='fg_after_break'
        assert orig_factor.bl_idname=='ShaderNodeMath' and orig_factor.operation=='MULTIPLY'
        tap=g.nodes['The opening has its own date'];branch=tap.inputs['Fac']
        assert branch.links[0].from_node==orig_factor
        # The original shader already knows how to color young living tissue.
        # These ten early leaves are objects, not instances of a late carrier.
        q.attribute_type='OBJECT';q.attribute_name=PROP
        q.label='Exact age carried by this first palmate leaf'
        d=op(g,'MULTIPLY',orig_factor.outputs[0],strength,'ORIGIN | A restrained reply of the original tissue',orig_factor.location.x+125,orig_factor.location.y-172)
        attach(g,tap,'Fac',d)
    assert users=={o.name for o in orig},(users,{o.name for o in orig})
    assert all_state==[(s.name,s.frame_end,s.frame_current,s.camera.name if s.camera else None)for s in D.scenes]
    ledger=dict(previous_commit=PARENT,previous_sha256=BASE,edited_objects=rows,origin_materials=sorted(m.name for m in mats),strength=strength,
        scope='Re-use the existing young tissue response on ten already modeled palmate leaves, by giving the origin copy of their material the true individual leaf opening key. Do not touch the cotyledons, first triangular blades/stalks, throw or ground geometry, life cameras or the established scene.')
    T=D.texts.new(NS+'Exact native ledger');T.from_string(json.dumps(ledger,indent=2,ensure_ascii=False))
    D.texts.new(NS+'Start here').from_string('''The new palmate leaves of this one seedling grow into the pattern of color already present in the leaves on its adult branches. The same pigment fan passes from copper to central green and back to the inherited summer shade according to each blade’s real opening, not the camera. The seed leaves and the earlier triangular pair retain their own forms and colors. The old color has returned before the continuous-life strips meet. All original geometry, cameras and seasonal timing remain.''')
    D.texts.new(NS+'in_the_new_leaf.py').from_string((H/'in_the_new_leaf.py').read_text())
    S['origin_live_colour_parent_sha256']=BASE
    # Key insertion writes an RNA value immediately; refresh the original frame before save.
    cur=S.frame_current;sub=S.frame_subframe
    S.frame_set(cur,subframe=sub)
    return ledger
def main(out,report,strength):
    assert not out.exists()
    ledger=edit(strength)
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    report.write_text(json.dumps(ledger,ensure_ascii=False,indent=2))
    print('ORIGIN LEAF NATIVE',len(ledger['edited_objects']),len(ledger['origin_materials']),out.stat().st_size,flush=True)
if __name__=='__main__':
    out,note,w=sys.argv[sys.argv.index('--')+1:];main(Path(out),Path(note),float(w))
