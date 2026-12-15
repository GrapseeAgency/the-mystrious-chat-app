"""Reopen the additively continued maple and measure its actual early continuity."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from drift import positions,hashv
from sockets import rawkeys
S=bpy.context.scene;O=next(s for s in D.scenes if s.get('origin_parent_sha256'))
W=bpy.context.window;r=Path(sys.argv[-1]);m=Path(D.filepath)
ledger=json.loads(D.texts['The Living Tip | Native ledger'].as_string())
original=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
S0=D.objects[ledger['growing_seats']['main']];C=D.objects[ledger['plumule']['apex']]
timeline=D.scenes[ledger['reading']['scene']]
report=dict(master_sha256=hashlib.sha256(m.read_bytes()).hexdigest(),parent_sha256=ledger['parent_sha256'],sources={},
            live_seats={},tip={},fall=[],handoff={},reading={})
assert S['living_tip_parent_sha256']==O['living_tip_parent_sha256']==ledger['parent_sha256']
assert len(D.scenes)==3 and S.frame_end==3120 and O.frame_end==168 and timeline.frame_end==3287
assert O.camera.name==ledger['original_cameras'][0] and S.camera.name==ledger['original_cameras'][1]
for n in ('living_tip.py','sockets.py','apex.py','drift.py','scars.py','reading.py','growth.py','first_green_utils.py'):
    v=D.texts['The Living Tip | '+n].as_string().rstrip()
    assert v==(H/n).read_text().rstrip(),n
    report['sources'][n]=hashlib.sha256(v.encode()).hexdigest()
assert not bpy.utils.blend_paths(absolute=False,packed=False),bpy.utils.blend_paths(absolute=False,packed=False)
Q=timeline.sequence_editor.sequences
assert len(Q)==2
for q,v in zip(sorted(Q,key=lambda q:q.frame_final_start),ledger['reading']['strip']):
    assert q.scene.name==v['source'] and q.scene_input=='CAMERA' and q.scene_camera.name==v['camera']
    assert q.frame_final_start==v['start'] and q.frame_final_end==v['end_exclusive']
    assert not q.mute and q.channel==1
report['reading']=dict(ledger['reading'],strict_native_strips=True,source_dates_unchanged=True)
# The exact editable is open; unneeded base data are only removed in this
# temporary reviewer, not from the saved continuation.
D.batch_remove(ids=[x for n in ('Permanent leaf scars','Editable leaf organs')for x in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
W.scene=O;W.view_layer=O.view_layers['Above the soil']
def pose(s,t):
    s.frame_set(t);return bpy.context.evaluated_depsgraph_get()
def vis(o,t):
    q=o.animation_data.action.fcurves.find('hide_render')if o.animation_data and o.animation_data.action else None
    return q.evaluate(t)<.5 if q else not o.hide_render
def F(x):return 1000.*float(x)
track=[dict(e,ring=2,seat=e['name'],proof_from=e['birth'],n=9)for e in original['cotyledons']]
track+=[dict(e,ring=5,seat=e['stalk'],proof_from=e['first'],n=6)for e in original['triangular_first_leaves']]
prev=[]
for t in (47,56,66,78,82,91,102,121,132,137,145,150,153,158,164,168):
    g=pose(O,t);a=positions(S0,g).reshape(-1,16,3)
    mid=a.mean(1);rows=[]
    for e in track:
        if not e['proof_from']<=t<=e['last']:continue
        o=D.objects[e['seat']]
        assert vis(o,t),o.name
        p=positions(o,g)[:e['n']].mean(0)
        gap=F(np.linalg.norm(p-mid[e['ring']]))
        assert gap<.45,(t,o.name,gap)
        rows.append(dict(actor=e['name'],ring=e['ring'],miss_mm=gap,seat_z_mm=F(p[2]),cortex_z_mm=F(mid[e['ring'],2])))
    report['live_seats'][t]=rows
    if 29<=t<=89:
        p=positions(C,g).reshape(-1,12,3).mean(1);gap=F(np.linalg.norm(p[0]-mid[-1]));length=F(np.linalg.norm(p[-1]-p[0]))
        assert .08<gap<.55 and 1.3<length<12.,(t,gap,length)
        report['tip'][t]=dict(root_offset_mm=gap,live_cap_length_mm=length)
    print('TIP SEATS',t,len(rows),round(F(mid[2,2]),4),round(F(mid[5,2]),4),flush=True)
seed=lambda t:float(np.mean([x['seat_z_mm']for x in report['live_seats'][t]if x['ring']==2]))
assert seed(82)>seed(66)>seed(56),(seed(56),seed(66),seed(82))
report['sampled_monotone_seed_seat_mm']={str(t):seed(t)for t in (56,66,82)}
for e in ledger['leaf_release']:
    f=e['release'];land=e['land'];items=e['inherited_parts']
    g=pose(O,f)
    pivot=np.asarray(D.objects[e['hinge']].evaluated_get(g).matrix_world)
    residual=[]
    for x in items:
        old=D.objects[x['source']];n=D.objects[x['part']]
        assert vis(old,f) and not vis(n,f) and not vis(old,f+1) and vis(n,f+1)
        p=positions(old,g)
        assert len(p)==x['vertices']
        raw=np.array([v.co[:]for v in n.data.vertices],dtype=float)
        detached=raw@pivot[:3,:3].T+pivot[:3,3]
        miss=F(np.linalg.norm(p-detached,axis=1).max());assert miss<.003,(f,old.name,miss)
        residual.append(dict(original=old.name,actor=n.name,vertices=len(p),release_match_mm=miss))
    g=pose(O,land)
    ymin=float(min(positions(D.objects[x['part']],g)[:,2].min()for x in items))
    assert .37<F(ymin-e['soil_world_z'])<.47,(f,ymin,e['soil_world_z'])
    report['fall'].append(dict(start=e['visible_start'],land=land,parts=residual,soil_contact_mm=F(ymin-e['soil_world_z']),actor=e['parent_organ']))
    print('TIP RELEASE VERIFIED',f,land,round(max(a['release_match_mm']for a in residual),7),round(F(ymin-e['soil_world_z']),6),flush=True)
g=pose(O,168)
A={e['part']:positions(D.objects[e['part']],g)for q in ledger['leaf_release']for e in q['inherited_parts']}
origin_wood={e['asset']:positions(D.objects[e['origin']],g)for e in original['axes']}
origin_camera=O.camera.evaluated_get(g);camera0=np.asarray(origin_camera.matrix_world);lens=origin_camera.data.lens
assert not vis(C,168)
W.scene=S;S.frame_set(1);g=bpy.context.evaluated_depsgraph_get()
diff=[]
for q in ledger['leaf_release']:
    for e in q['inherited_parts']:
        o=D.objects[e['carry']];assert vis(o,1)and not vis(o,80)
        mx=F(np.linalg.norm(positions(o,g)-A[e['part']],axis=1).max());assert mx<.003
        diff.append(dict(actor=o.name,max_absolute_vertex_error_mm=mx))
base=[]
for n,orig in origin_wood.items():
    q=positions(D.objects[n],g)
    err=F(np.linalg.norm(q-orig,axis=1).max());assert err<.00025,(n,err);base.append(err)
c=S.camera.evaluated_get(g);shift=float(np.abs(np.asarray(c.matrix_world)-camera0).max())
assert c.data.lens==lens and shift<.000001
report['handoff']=dict(original_wood_sections=len(base),max_original_wood_gap_mm=max(base),camera_matrix_max_delta=shift,lens_mm=lens,
                       transferred_litter_parts=diff,wild_seedling_time_not_claimed=True)
(r/'native-continuity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('TIP HANDOFF',report['handoff'],'READING END',report['reading']['frames'],flush=True)
