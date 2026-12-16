"""A separate cloud continuation of the exact sealed Maple | Through the Grain."""
import sys,hashlib,json,math
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from crown_shoots import NS,wood,catalogue,leaves
BASE='f44568fb2855278917e7b83a1bf79c59809f4753d3ed1fd46e3597f6555b0fb4'
BLOB='f990aa2fb417f16268a99215a86c0cf3a501799e'
BASE_ZIP='1ed758ace6ccf1309eb70371efa37d0b8e55bf69e6edb5291cb478d448c2c2d4'
def arrive(p):return json.loads(p.read_text())
def main():
    a,b,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    out=out.resolve();assert not out.exists()
    path=Path(D.filepath);assert hashlib.sha256(path.read_bytes()).hexdigest()==BASE
    x,y=arrive(a),arrive(b)
    assert x['wood_births']==y['wood_births'] and x['leaf_owner_index']==y['leaf_owner_index']
    table={k['id']:k for k in x['wood_births']}
    nodes={o['source_organ_id']:o for o in D.collections['Source woody axes'].objects}
    pick={}
    for ix,cat in enumerate((x,y)):
        cand=[]
        for z in cat['inspected']:
            t=z['date']
            n=z['samples'][str(t+5)]['length']*1000.
            settled=z['samples'][str(t+16)]['length']*1000.
            rapid=n-z['first_native_mm']
            if n>=.79*settled and rapid>(22 if ix==0 else 31) and settled>(39 if ix==0 else 60):
                cand.append(dict(z,original_first_five_frame_elongation_mm=rapid,original_after_five_mm=n))
        assert len(cand)>=2,(ix,len(cand))
        for z in sorted(cand,key=lambda q:-(q['original_first_five_frame_elongation_mm']+6.*bool(q['leaf_ids'])))[:9]:
            duration=int(max(9,min(14,round(8.+z['original_after_five_mm']*.042))))
            # Small and variable starts on their existing wood, not a second object.
            ratio=float(max(.18,min(.40,4.2/max(1.,z['first_native_mm']))))
            pick[z['id']]=dict(diagnostic=z,days=duration,initial=ratio,cohort=ix+1)
    S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];T=D.scenes['Maple | One continuous life']
    assert len(D.scenes)==3 and (O.frame_end,S.frame_end,T.frame_end)==(168,3120,3287)
    assert [(q.frame_final_start,q.frame_final_end)for q in sorted(T.sequence_editor.sequences,key=lambda v:v.frame_start)]==[(1,168),(168,3288)]
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    dirs={}
    def parents(k):
        if k in dirs:return dirs[k]
        row=[];seen={k};p=nodes[k]['source_parent_id']
        while p:
            assert p not in seen
            seen.add(p);row.append(p);p=nodes[p]['source_parent_id']
        dirs[k]=row;return row
    allrows={}
    for k,h in table.items():
        lineage=parents(k); windows=[]
        for t in [k]+lineage:
            if t not in pick:continue
            start=table[t]['date'];end=start+pick[t]['days']
            if h['date']<end:windows.append((start,end,t))
        if windows:
            obj=nodes[k]
            raw=pick.get(k)
            allrows[k]=dict(id=k,name=obj.name,source_parent=obj['source_parent_id'],birth=h['date'],cohort=raw['cohort']if raw else None,
                          days=raw['days']if raw else 0,initial_fraction=raw['initial']if raw else 1.0,
                          begin=min(z[0]for z in windows),finish=max(z[1]for z in windows),
                          support_for=[z[2]for z in windows if z[2]!=k],original_probe=raw['diagnostic']if raw else None)
    selection=sorted(allrows.values(),key=lambda z:(len(parents(z['id'])),z['birth'],z['id']))
    assert len(selection)>=len(pick)>0 and all(z['birth']>1 and z['finish']<260 for z in selection)
    W=bpy.context.window;W.scene=S;S.frame_set(1)
    seen=set()
    for z in selection:
        p=z['source_parent']
        assert p not in allrows or p in seen
        wood(nodes[z['id']],nodes[p]if p in seen else None,z);seen.add(z['id'])
        print('CROWN ACTOR',z['id'][:7],z['birth'],z['days'],z['finish'],flush=True)
    B=next(o for o in S.objects if o.name.startswith('Acer | young leaf pairs'))
    plate=next(t for t in D.texts if t.name.startswith('First forks'))
    info=json.loads(plate.as_string())
    assert [z[1]for z in info['pairs']]==x['leaf_owner_index']
    J=catalogue(S,selection);affected=leaves(B,J,selection,info['pairs'])
    S['finding_the_crown_parent_sha256']=BASE
    rec=dict(parent='Sealed cloud Maple | Through the Grain',parent_sha256=BASE,parent_blob=BLOB,parent_archive_sha256=BASE_ZIP,
        previous_both_scene_strips_unchanged=True,frames=[168,3120,3287],support_track=J.name,owner_source=plate.name,
        seats=affected,branch_rows=selection,edited_ids=sorted(pick),cohort_count=2,maximum_frame_of_temporal_effect=max(x['finish']for x in selection),
        original_optics=[O.camera.name,S.camera.name],original_app_unchanged=True)
    D.texts.new(NS+'Native growth ledger').from_string(json.dumps(rec,ensure_ascii=False,separators=(',',':')))
    D.texts.new(NS+'Start here').from_string('''The prominent original side shoots in two early renewals no longer rush nearly all the way to full length in a few poses. They begin small on their own branch, and the existing leaf and bud point records have the exact same owner. This is a local correction in the established scene.
The seed, original first frame, full mature seasonal calendar, existing phone cameras and the original native scene strips remain. Edit the old data where it was. The short envelope then joins the original animation and ceases at the recorded date.
Parent: Maple | Through the Grain, an exact sealed cloud checkpoint. This is a separate layer, not a repository update or a new tree.
''')
    for n in ('finding_crown.py','crown_shoots.py','first_green_utils.py','seats.py'):
        D.texts.new(NS+n).from_string((H/n).read_text())
    O.frame_set(1);S.frame_set(1);W.scene=S
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print('CROWN AUTHOR SAVED',out.stat().st_size,len(pick),len(selection),affected['registered_affected'],flush=True)
main()
