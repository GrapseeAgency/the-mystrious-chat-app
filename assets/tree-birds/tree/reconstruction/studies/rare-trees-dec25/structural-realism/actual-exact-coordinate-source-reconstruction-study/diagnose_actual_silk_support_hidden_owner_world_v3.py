"""Actual no-save root-only diagnostic of exact supported stock matrix failure.
At each original stock date read existing native visibility, direct matrix,
view-layer updated matrix, then evaluate same actual object with temporary
viewport-only unhide while preserving every action and render gate. Restore
visibility after probe. Exact same 20um matrix predicate, no master edits.
"""
from pathlib import Path
import hashlib,sys,json
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from author_reconstructed_supported_emergence_v1 import lookup,boolean_curves,preserve_local
from reconstruct_archived_owner_curves_from_exact_ring_archive_v1 import PINS
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(P,SHA,RECEIPT,out):
    assert Path(bpy.data.filepath).resolve()==P and sha(P)==SHA
    R=P.parent/'actual-distinct-supported-emergence-author-receipt.json';assert sha(R)==RECEIPT
    r=json.loads(R.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes())
    assert r['master_sha256']==a['sha256']==SHA and r['actual_historical_all_4607_native_organ_gate_fingerprints_and_replacements_exact']
    hist=a['stable_axis_history'];org=r['organ_rows'];D=bpy.data;S=bpy.context.scene
    ids=sorted(set([0,1,6,7,8,19,42,len(hist)-1]));oi=sorted(set([0,len(org)//4,len(org)//2,3*len(org)//4,len(org)-1]))
    rows=[];fails=[]
    objects=[D.objects[hist[i]['native_object']]for i in ids]
    organs=[D.objects[org[j]['actor']]for j in oi]
    allactors={x.name:x for x in objects+organs+[o.parent for o in organs]}
    for f in (1,115,231,PINS['silk']['mature'],738,840):
        S.frame_set(f)
        gates={n:bool(o.hide_viewport)for n,o in allactors.items()}
        render={n:bool(o.hide_render)for n,o in allactors.items()}
        actions={n:preserve_local(o)for n,o in allactors.items()};vis={n:boolean_curves(o).copy()for n,o in allactors.items()}
        targets={}
        for i,o in zip(ids,objects):
            target=np.eye(4)
            if i>=7:
                g=float(lookup(o,'scale',0).evaluate(f));target[:3,:3]*=g
                target[:3,3]=[lookup(o,'location',j).evaluate(f)for j in range(3)]
            targets[o.name]=target
        def errors(evaluated=False):
            dg=bpy.context.evaluated_depsgraph_get()if evaluated else None
            def ob(o):return o.evaluated_get(dg)if evaluated else o
            r={}
            for o in objects:r[o.name]=float(np.max(np.abs(np.asarray(ob(o).matrix_world,dtype='f8')-targets[o.name])))
            for o in organs:
                t=ob(o);p=ob(o.parent);target=np.asarray(p.matrix_world,dtype='f8')@np.asarray(t.matrix_basis,dtype='f8')
                r[o.name]=float(np.max(np.abs(np.asarray(t.matrix_world,dtype='f8')-target)))
            return r
        before=errors();bpy.context.view_layer.update();post=errors()
        for n,o in allactors.items():
            if gates[n]:o.hide_viewport=False
        bpy.context.view_layer.update();forced=errors(True)
        for n,o in allactors.items():o.hide_viewport=gates[n]
        bpy.context.view_layer.update()
        assert all(o.hide_viewport==gates[n] and o.hide_render==render[n] and preserve_local(o)==actions[n] and np.array_equal(boolean_curves(o),vis[n])for n,o in allactors.items())
        for i,o in zip(ids,objects):
            n=o.name;row=dict(kind='wood',frame=f,axis=i,actor=n,actual_saved_hide_viewport=gates[n],actual_saved_hide_render=render[n],actual_direct_error_m=before[n],actual_view_layer_update_error_m=post[n],actual_forced_same_actor_evaluated_error_m=forced[n],actual_original_curve_identity_exact=True)
            if forced[n]>=2e-5 or (not gates[n] and post[n]>=2e-5):fails.append(row)
            rows.append(row)
        for o in organs:
            n=o.name;gn=[gates[o.parent.name],gates[n]];rn=[render[o.parent.name],render[n]]
            row=dict(kind='organ',frame=f,actor=n,actual_saved_hide_viewport=gn,actual_saved_hide_render=rn,actual_direct_error_m=before[n],actual_view_layer_update_error_m=post[n],actual_forced_same_actor_evaluated_error_m=forced[n],actual_original_curve_identity_exact=True)
            if forced[n]>=2e-5 or (not any(gn) and post[n]>=2e-5):fails.append(row)
            rows.append(row)
    assert sha(P)==SHA and not out.exists()
    report=dict(scope='Actual native support stock hidden-owner matrix evaluation diagnostic no save/render. Compare exact original same actor 20um matrix criterion under its true visibility and temporary viewport-only unhide, restored action and gate identity.',species='silk',actual_master_sha256=SHA,actual_author_receipt_sha256=RECEIPT,actual_rows=len(rows),actual_direct_failures=[x for x in rows if x['actual_direct_error_m']>=2e-5],actual_after_update_failures=[x for x in rows if x['actual_view_layer_update_error_m']>=2e-5],actual_forced_or_visible_failures=fails,actual_same_20um_predicate_pass_after_explicit_evaluation=not fails,rows=rows)
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}),flush=True)
    if fails:raise SystemExit(3)
if __name__=='__main__':
    p,s,r,o,permit=sys.argv[sys.argv.index('--')+1:];assert permit=='ROOT_COORDINATED_SILK_HIDDEN_OWNER_MATRIX_BATCH_DIAGNOSTIC_V3_ONLY';main(Path(p).resolve(),s,r,Path(o).resolve())
