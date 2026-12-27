"""Independent V43 source stock. Original V42 stock predicates unchanged;
also verify new real peel source geometry, Hook owner IDs, and native actual
selected-date evaluated source vertex matrices. No save/render."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
from verify_fresh_replayed_native_source_v42 import load,static,date,points,H,sha,saved,smooth
def new_static(bpy,D,rows):
    new=[]
    for i,row in enumerate(rows):
        name=f'V43 additional actual mature longitudinal dry peel {i:03d}';o=D.objects[name];K=o.data.shape_keys.key_blocks
        assert len(K)==3 and K[2].relative_key==K[1] and K[1].relative_key==K[0] and [points(x)for x in K]==[saved(row[x])for x in ('thin','full','curl')]
        assert all(f.driver.is_simple_expression for f in o.data.shape_keys.animation_data.drivers)
        assert len(o.data.polygons)==len(row['faces']) and all(tuple(f.vertices)==tuple(v)for f,v in zip(o.data.polygons,row['faces'])) and all(v.material_index==(int(j%2==0)if j<800 else 2)for j,v in enumerate(o.data.polygons))
        for k,expected,dim in [('peel_phase',[row['phase']]*len(row['thin']),1),('peel_lip',row['lip'],1),('bark_rest_position',row['full'],3)]:
            a=o.data.attributes[k];v=np.empty(len(a.data)*dim,'f4');a.data.foreach_get('vector'if dim==3 else'value',v);assert np.array_equal(v,np.asarray(expected,'f4').reshape(-1))
        own=np.asarray(row['owner']);actual=np.full(len(own),-1,dtype=np.int32)
        for md in o.modifiers:
            assert md.type=='HOOK';i0=int(md.object['native_axis_id']);vg=o.vertex_groups[md.vertex_group];assert md.falloff_type=='NONE'
            for v in o.data.vertices:
                if any(g.group==vg.index and g.weight>.999 for g in v.groups):assert actual[v.index]<0;actual[v.index]=i0
        assert np.array_equal(actual,own);assert abs(o['actual_source_phase_offset_days']-row['phase']*365.)<1e-9
        new.append(dict(name=name,actual_new_source_key_sha256=[H(points(k))for k in K],actual_actual_owner_rows_exact=True))
    assert len([o for o in D.objects if o.name.startswith('V43 additional actual mature longitudinal dry peel ')])==len(rows)
    return new
def new_date(bpy,S,D,rows,frame):
    from mathutils import Matrix,Vector
    from architecture import build
    P=build('eucalyptus');C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));age=float(C['Years']);day=float(C['Day']);g=min(1.,max(0.,age/27.5));g=g*(.60+.40*g);dg=bpy.context.evaluated_depsgraph_get()
    owner={int(o['native_axis_id']):o for o in D.objects if 'native_axis_id'in o};A={i:np.array(owner[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i))),dtype='f8')for i in P.main}
    visible=0;errs=[];rowrec=[]
    for i,r in enumerate(rows):
        o=D.objects[f'V43 additional actual mature longitudinal dry peel {i:03d}'];K=o.data.shape_keys.key_blocks;d=day+r['phase']*365;d-=365.*(d>=365.);curl=g*smooth((d-272)/76);hidden=age<22 or d<271 or d>=364.99
        assert abs(K[1].value-g)<2e-6 and abs(K[2].value-curl)<2e-6 and bool(o.hide_render)==hidden and bool(o.hide_viewport)==hidden
        rowrec.append(dict(i=i,actual_clock_phase_day=d,actual_native_hidden=hidden,actual_native_curl_progress=float(K[2].value)))
        if hidden:continue
        visible+=1;T=np.asarray(r['thin'],'f8');F=np.asarray(r['full'],'f8');R=np.asarray(r['curl'],'f8');expected=T+(F-T)*g+(R-F)*curl;own=np.asarray(r['owner']);pred=np.empty_like(expected)
        for j in np.unique(own):
            ix=own==j;m=A[int(j)];pred[ix]=expected[ix]@m[:3,:3].T+m[:3,3]
        e=o.evaluated_get(dg);me=e.to_mesh()
        try:
            q=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',q);q=q.reshape(-1,3);assert q.shape==pred.shape;err=float(np.max(np.linalg.norm(q-pred,axis=1)));assert err<.0005;errs.append(err)
        finally:e.to_mesh_clear()
    return dict(actual_date_visible_additional_weathered_sheet_count=visible,actual_visible_evaluated_new_sheet_max_error_m=max(errs,default=0.),actual_new_source_clock_and_shape_rows=rowrec)
def main():
    a=argparse.ArgumentParser();a.add_argument('master',type=Path);a.add_argument('master_sha');a.add_argument('cache',type=Path);a.add_argument('chart',type=Path);a.add_argument('late',type=Path);a.add_argument('peel',type=Path);a.add_argument('fields',type=Path);a.add_argument('clearance',type=Path);a.add_argument('cohorts',type=Path);a.add_argument('mode',choices=('static','date'));a.add_argument('receipt',type=Path);a.add_argument('--frame',type=int);a.add_argument('--permit',required=True);u=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert u.permit=='ROOT_COORDINATED_FRESH_REPLAY_INDEPENDENT_STOCK_ONLY' and not u.receipt.exists() and sha(u.master)==u.master_sha
    import bpy
    assert bpy.data.filepath==str(u.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'));q,blobs,receipt=load(u.cache,u.chart,u.late,u.peel);S=bpy.context.scene;D=bpy.data
    clear=json.loads((u.clearance/'source-proof.json').read_bytes());cr=(u.clearance/'paired-host-normal-correction.f32').read_bytes();assert clear['actual_candidate_ready'] and clear['actual_new_violation_count']==0 and H(cr)==clear['actual_paired_correction_sha256'] and len(cr)==48*451*12
    assert clear['actual_late_source_receipt_sha256']==receipt['adult_bole_sha256'] and clear['actual_roll_source_receipt_sha256']==receipt['paper_roll_sha256'];receipt['mature_paired_sheet_clearance_gate_sha256']=sha(u.clearance/'source-proof.json')
    c=json.loads((u.cohorts/'source-proof.json').read_bytes());b=(u.cohorts/'new-accepted-peel-source.json').read_bytes();assert c['actual_candidate_ready'] and c['actual_accepted_sheet_count']>=12 and H(b)==c['actual_new_source_cache_sha256'];rows=json.loads(b);assert len(rows)==c['actual_accepted_sheet_count']
    if u.mode=='static':p=static(bpy,S,D,q,blobs,u);p['actual_additional_source_native_rows']=new_static(bpy,D,rows)
    else:assert u.frame is not None;p=date(bpy,S,D,q,blobs,u.frame);p.update(new_date(bpy,S,D,rows,u.frame))
    p.update(actual_native_master_sha256=u.master_sha,actual_source_inputs=receipt,actual_new_source_receipt_sha256=sha(u.cohorts/'source-proof.json'));u.receipt.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');assert sha(u.master)==u.master_sha;print(json.dumps({k:v for k,v in p.items()if k not in ('actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact','actual_original_and_new_curl_driver_rows','actual_additional_source_native_rows','actual_new_source_clock_and_shape_rows')},sort_keys=True),flush=True)
if __name__=='__main__':main()
