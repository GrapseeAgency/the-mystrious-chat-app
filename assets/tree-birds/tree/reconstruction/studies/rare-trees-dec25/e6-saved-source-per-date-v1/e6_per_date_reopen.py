"""E6 exact per-date native continuation after two verified independent
baseline/static scopes and measured phase-a time hold. No native author/save.
Each separate stock run traverses the exact original chronological prefix and
measures one real date only; no partial old phase result reused.
"""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'e6-saved-source-composable-v1'))
from e6_saved_source_composable import *
OLDROOT=BASE/'rainbow-eucalyptus/native-e6-reopen-composable-v1'
ROOTDATE=BASE/'rainbow-eucalyptus/native-e6-per-date-reopen-v1'
BAS='28d833370d28f68ce0492bf5a5fd01054f848f7b5b1f3a0c700bd9a303bc964d'
STA='f79eb9c055cfef746a17f3a61eab34c40737f090a7b51e3bf763edc399ff80c6'
FAIL='f62e1a4924120bc683b80d3afce5263a6d26e33770f2625237984c4a523db2f5'
DATES=tuple(f'f{f:03d}'for f in FRAMES)+('restore',)
def prior(mode,prev):
    b=OLDROOT/'baseline/proof.json';s=OLDROOT/'static/proof.json';fail=OLDROOT/'phase-a/native.log'
    assert E.disk(b)==BAS and E.disk(s)==STA and E.disk(fail)==FAIL and not (OLDROOT/'phase-a/proof.json').exists() and not(OLDROOT/'phase-b').exists() and not(OLDROOT/'restore').exists()
    a,z=json.loads(b.read_bytes()),json.loads(s.read_bytes())
    for q,m,h in ((a,'baseline','-'),(z,'static',BAS)):
        assert q['complete']and q['mode']==m and q['native_sha256']==MASTER_SHA and q['native_bytes']==MASTER.stat().st_size and q['source_author_sha256']==AUTHOR_SHA and q['previous_receipt_sha256']==h
    before={'baseline':a,'static':z};h=STA
    for m in DATES[:DATES.index(mode)]:
        p=ROOTDATE/m/'proof.json';assert p.is_file()and not p.is_symlink()
        q=json.loads(p.read_bytes());assert q['complete'] and q['mode']==m and q['native_sha256']==MASTER_SHA and q['native_bytes']==MASTER.stat().st_size and q['source_author_sha256']==AUTHOR_SHA and q['previous_receipt_sha256']==h and q['accepted_original_baseline_sha256']==BAS and q['accepted_original_static_sha256']==STA and q['preserved_failed_multidate_log_sha256']==FAIL
        h=E.disk(p);before[m]=q
    assert h==prev
    return before
def exact_one_date(bpy,S,C,t,p,A,z,az,mode,before):
    from mathutils import Vector
    assert mode in DATES[:-1];f=int(mode[1:]);j=FRAMES.index(f)
    Q=json.loads(CACHE.read_bytes());oldproof=json.loads(OLD.read_bytes());old={q['frame']:q for q in oldproof['bark_ribbon_visibility']['native_time_observations']}
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots']
    for previous in FRAMES[:j+1]:
        S.frame_set(previous);dg=bpy.context.evaluated_depsgraph_get();print('E6 exact chronological replay',previous,flush=True)
    assert S.frame_current==f
    clock=C.evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);visible=[]
    print('E6 one independently measured actual physical and all-world date',f,flush=True)
    for i,o in enumerate(p):
        d=(day+float(o['strip_clock_offset']))%365;ev=o.evaluated_get(dg);assert bool(ev.hide_render)==bool(ev.hide_viewport)==(age<7.8 or d<299)
        if not ev.hide_render:visible.append(i)
    if f in old:assert age==old[f]['age'] and day==old[f]['day'] and len(visible)==old[f]['visible_ribbons']
    e=t.evaluated_get(dg);m=e.to_mesh();G=ground.evaluated_get(dg);a=-1.;b=-1.
    try:
        for k in Q['blueprint']['root_outer_ring']:
            pos=e.matrix_world@m.vertices[k].co;hit,z0,_,_=G.ray_cast(Vector((pos.x,pos.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;a=max(a,pos.z-z0.z)
        assert a<.006
        if age>=27.49:
            for k in sum(Q['blueprint']['root_new_loops'][:-1],[]):
                pos=e.matrix_world@m.vertices[k].co;hit,z0,_,_=G.ray_cast(Vector((pos.x,pos.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;b=max(b,pos.z-z0.z)
            assert b>.05
    finally:e.to_mesh_clear()
    print('E6 physical root/rind date accepted; independently evaluate every existing world and basis',f,flush=True)
    actual_world,_=R.evaluated(bpy,A,dg)
    q=dict(frame=f,age_years=age,local_day=day,actual_visible_peel_ids=visible,actual_root_tip_highest_above_grade_m=a,actual_mature_root_crest_m=b,exact_dormant_legacy_state=Compat.phase(bpy,dg),actual_world_transform_authority=actual_world)
    if f==43:assert q['actual_world_transform_authority']==before['baseline']['same_age_frame43_world_basis_proof']
    print('E6 exact actual single-date receipt complete',f,flush=True)
    return dict(chronological_frames_traversed=list(FRAMES[:j+1]),actual_root_peel_lifecycle_observations=[q])
if __name__=='__main__':
    import bpy
    mode,prev,out=sys.argv[sys.argv.index('--')+1:];out=Path(out);assert mode in DATES and out==ROOTDATE/mode/'proof.json'and not out.exists()
    before=prior(mode,prev);a=inputs(bpy)
    q=restore(bpy,*a,before)if mode=='restore'else exact_one_date(bpy,*a,mode,before)
    assert E.disk(MASTER)==MASTER_SHA and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q.update(complete=True,mode=mode,native_sha256=MASTER_SHA,native_bytes=MASTER.stat().st_size,source_author_sha256=AUTHOR_SHA,previous_receipt_sha256=prev,accepted_original_baseline_sha256=BAS,accepted_original_static_sha256=STA,preserved_failed_multidate_log_sha256=FAIL)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
