"""Independent V44 source native stock, inherits full V42+V43 literal
keys/clock/dependency-graph predicates and adds variable-lived true V44
secondary older sheet literal keys, Hook owners and actual visible pose."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
from verify_fresh_replayed_native_source_v43 import load,points,H,sha,saved,smooth,new_static,new_date
from verify_fresh_replayed_native_source_v49_core import static,date
def secondary_static(bpy,D,rows):
    result=[]
    for i,row in enumerate(rows):
        o=D.objects[f'V44 actual secondary older dry peel flake {i:03d}'];K=o.data.shape_keys.key_blocks;assert len(K)==3 and K[2].relative_key==K[1] and K[1].relative_key==K[0] and [points(x)for x in K]==[saved(row[x])for x in ('thin','full','curl')]
        assert len(o.data.vertices)==414 and all(f.driver.is_simple_expression and f.driver.is_valid for f in o.data.shape_keys.animation_data.drivers)
        assert len(o.data.polygons)==len(row['faces']) and all(tuple(f.vertices)==tuple(v)for f,v in zip(o.data.polygons,row['faces'])) and all(v.material_index==(int(j%2==0)if j<352 else 2)for j,v in enumerate(o.data.polygons))
        for name,ex,d in [('peel_phase',[row['phase']]*414,1),('peel_lip',row['lip'],1),('bark_rest_position',row['full'],3),('V44 paper start local day',[row['actual_mature_paper_start_local_day']]*414,1),('V44 paper end local day',[row['actual_mature_paper_end_local_day']]*414,1)]:
            a=o.data.attributes[name];v=np.empty(len(a.data)*d,'f4');a.data.foreach_get('vector'if d==3 else'value',v);assert np.array_equal(v,np.asarray(ex,'f4').reshape(-1))
        own=np.full(len(o.data.vertices),-1,dtype=np.int32)
        for md in o.modifiers:
            assert md.type=='HOOK' and md.falloff_type=='NONE';vgroup=o.vertex_groups[md.vertex_group]
            for v in o.data.vertices:
                if any(g.group==vgroup.index and g.weight>.999 for g in v.groups):assert own[v.index]<0;own[v.index]=int(md.object['native_axis_id'])
        assert np.array_equal(own,np.asarray(row['owner']))
        result.append(dict(name=o.name,actual_secondary_exact_three_shape_keys_sha256=[H(points(x))for x in K],actual_original_hook_owners_exact=True,actual_original_source_age_clock_exact=True))
    return result
def secondary_date(bpy,S,D,rows,frame):
    from mathutils import Matrix,Vector
    from architecture import build
    P=build('eucalyptus');C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));age=float(C['Years']);day=float(C['Day']);g=min(1.,max(0.,age/27.5));g*=.6+.4*g;dg=bpy.context.evaluated_depsgraph_get();rig={int(o['native_axis_id']):o for o in D.objects if 'native_axis_id'in o}
    M={i:np.array(rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i))),dtype='f8')for i in P.main};count=0;err=[];result=[]
    for i,r in enumerate(rows):
        o=D.objects[f'V44 actual secondary older dry peel flake {i:03d}'];K=o.data.shape_keys.key_blocks;d=day+r['phase']*365.;d-=365.*(d>=365.);start=r['actual_mature_paper_start_local_day'];end=r['actual_mature_paper_end_local_day'];curl=g*smooth((d-start)/(end-start-13.));hidden=age<22 or d<start or d>=end
        assert abs(K[1].value-g)<2e-6 and abs(K[2].value-curl)<2e-6 and bool(o.hide_render)==hidden and bool(o.hide_viewport)==hidden
        result.append(dict(i=i,actual_native_hidden=hidden,actual_local_surface_age_phase_day=d,actual_native_curl=float(K[2].value),actual_source_start_day=start,actual_source_end_day=end))
        if hidden:continue
        count+=1;t=np.array(r['thin']);f=np.array(r['full']);c=np.array(r['curl']);ex=t+(f-t)*g+(c-f)*curl;own=np.asarray(r['owner']);target=np.empty_like(ex)
        for j in np.unique(own):
            k=own==j;m=M[int(j)];target[k]=ex[k]@m[:3,:3].T+m[:3,3]
        e=o.evaluated_get(dg);me=e.to_mesh()
        try:
            v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);assert len(v)==target.size;d0=float(np.max(np.linalg.norm(v.reshape(-1,3)-target,axis=1)));assert d0<.0005;err.append(d0)
        finally:e.to_mesh_clear()
    return dict(actual_secondary_native_visible_count=count,actual_secondary_native_evaluated_error_m=max(err,default=0.),actual_secondary_native_source_clock_rows=result)
def primary_static(bpy,D,rows):
    result=[]
    for i,row in enumerate(rows):
        o=D.objects[f'V45 actual broad primary old cortex lamina {i:03d}'];K=o.data.shape_keys.key_blocks;assert len(K)==3 and K[2].relative_key==K[1] and K[1].relative_key==K[0] and [points(x)for x in K]==[saved(row[x])for x in ('thin','full','curl')]
        assert len(o.data.vertices)==414 and all(f.driver.is_simple_expression and f.driver.is_valid for f in o.data.shape_keys.animation_data.drivers)
        assert [m.name for m in o.data.materials]==['V45 primary exposed older rind','V45 primary pale fibrous underside','V45 primary oxidized torn lip']
        assert all(f.driver.is_simple_expression and f.driver.is_valid for f in o.animation_data.drivers) and len(o.animation_data.drivers)==2
        assert len(o.data.polygons)==len(row['faces']) and all(tuple(f.vertices)==tuple(v)for f,v in zip(o.data.polygons,row['faces'])) and all(v.material_index==(int(j%2==0)if j<352 else 2)for j,v in enumerate(o.data.polygons))
        for name,ex,d in [('peel_phase',[row['phase']]*414,1),('peel_lip',row['lip'],1),('bark_rest_position',row['full'],3),('V45 paper start local day',[row['actual_mature_paper_start_local_day']]*414,1),('V45 paper end local day',[row['actual_mature_paper_end_local_day']]*414,1)]:
            a=o.data.attributes[name];v=np.empty(len(a.data)*d,'f4');a.data.foreach_get('vector'if d==3 else'value',v);assert np.array_equal(v,np.asarray(ex,'f4').reshape(-1))
        own=np.full(len(o.data.vertices),-1,dtype=np.int32)
        for md in o.modifiers:
            assert md.type=='HOOK' and md.falloff_type=='NONE';vgroup=o.vertex_groups[md.vertex_group]
            for v in o.data.vertices:
                if any(g.group==vgroup.index and g.weight>.999 for g in v.groups):assert own[v.index]<0;own[v.index]=int(md.object['native_axis_id'])
        assert np.array_equal(own,np.asarray(row['owner']))
        result.append(dict(name=o.name,actual_broad_primary_exact_three_shape_keys_sha256=[H(points(x))for x in K],actual_original_hook_owners_exact=True,actual_original_source_age_clock_exact=True))
    return result
def primary_date(bpy,S,D,rows,frame):
    from mathutils import Matrix,Vector
    from architecture import build
    P=build('eucalyptus');C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));age=float(C['Years']);day=float(C['Day']);g=min(1.,max(0.,age/27.5));g*=.6+.4*g;dg=bpy.context.evaluated_depsgraph_get();rig={int(o['native_axis_id']):o for o in D.objects if 'native_axis_id'in o}
    M={i:np.array(rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i))),dtype='f8')for i in P.main};count=0;err=[];result=[]
    for i,r in enumerate(rows):
        o=D.objects[f'V45 actual broad primary old cortex lamina {i:03d}'];K=o.data.shape_keys.key_blocks;d=day+r['phase']*365.;d-=365.*(d>=365.);start=r['actual_mature_paper_start_local_day'];end=r['actual_mature_paper_end_local_day'];curl=g*smooth((d-start)/(end-start-13.));hidden=age<22 or d<start or d>=end
        assert abs(K[1].value-g)<2e-6 and abs(K[2].value-curl)<2e-6 and bool(o.hide_render)==hidden and bool(o.hide_viewport)==hidden
        result.append(dict(i=i,actual_native_hidden=hidden,actual_local_surface_age_phase_day=d,actual_native_curl=float(K[2].value),actual_source_start_day=start,actual_source_end_day=end))
        if hidden:continue
        count+=1;t=np.array(r['thin']);f=np.array(r['full']);c=np.array(r['curl']);ex=t+(f-t)*g+(c-f)*curl;own=np.asarray(r['owner']);target=np.empty_like(ex)
        for j in np.unique(own):
            k=own==j;m=M[int(j)];target[k]=ex[k]@m[:3,:3].T+m[:3,3]
        e=o.evaluated_get(dg);me=e.to_mesh()
        try:
            v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);assert len(v)==target.size;d0=float(np.max(np.linalg.norm(v.reshape(-1,3)-target,axis=1)));assert d0<.0005;err.append(d0)
        finally:e.to_mesh_clear()
    return dict(actual_broad_primary_native_visible_count=count,actual_broad_primary_native_evaluated_error_m=max(err,default=0.),actual_broad_primary_native_source_clock_rows=result)

def main():
    a=argparse.ArgumentParser();a.add_argument('master',type=Path);a.add_argument('master_sha');a.add_argument('cache',type=Path);a.add_argument('chart',type=Path);a.add_argument('late',type=Path);a.add_argument('peel',type=Path);a.add_argument('fields',type=Path);a.add_argument('clearance',type=Path);a.add_argument('cohorts',type=Path);a.add_argument('secondary',type=Path);a.add_argument('broad',type=Path);a.add_argument('rootflank',type=Path);a.add_argument('relief',type=Path);a.add_argument('separation',type=Path);a.add_argument('materialproof',type=Path);a.add_argument('mode',choices=('static','date'));a.add_argument('receipt',type=Path);a.add_argument('--frame',type=int);a.add_argument('--permit',required=True);u=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert u.permit=='ROOT_COORDINATED_FRESH_REPLAY_INDEPENDENT_STOCK_ONLY' and not u.receipt.exists() and sha(u.master)==u.master_sha
    import bpy
    assert bpy.data.filepath==str(u.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'));q,blobs,receipt=load(u.cache,u.chart,u.late,u.peel);S=bpy.context.scene;D=bpy.data
    clear=json.loads((u.clearance/'source-proof.json').read_bytes());cr=(u.clearance/'paired-host-normal-correction.f32').read_bytes();assert clear['actual_candidate_ready'] and clear['actual_new_violation_count']==0 and H(cr)==clear['actual_paired_correction_sha256'] and len(cr)==48*451*12
    assert clear['actual_late_source_receipt_sha256']==receipt['adult_bole_sha256'] and clear['actual_roll_source_receipt_sha256']==receipt['paper_roll_sha256'];receipt['mature_paired_sheet_clearance_gate_sha256']=sha(u.clearance/'source-proof.json')
    c=json.loads((u.cohorts/'source-proof.json').read_bytes());b=(u.cohorts/'new-accepted-peel-source.json').read_bytes();assert c['actual_candidate_ready'] and c['actual_accepted_sheet_count']==14 and H(b)==c['actual_new_source_cache_sha256'];rows=json.loads(b)
    c2=json.loads((u.secondary/'source-proof.json').read_bytes());b2=(u.secondary/'new-accepted-secondary-flake-source.json').read_bytes();assert c2['actual_candidate_ready'] and c2['actual_accepted_sheet_count']>=20 and H(b2)==c2['actual_accepted_geometry_sha256'];rows2=json.loads(b2)
    c3=json.loads((u.broad/'source-proof.json').read_bytes());b3=(u.broad/'new-accepted-broad-primary-lamina-source.json').read_bytes();assert c3['actual_candidate_ready'] and c3['actual_accepted_sheet_count']>=12 and H(b3)==c3['actual_accepted_geometry_sha256'];rows3=json.loads(b3)
    c4=json.loads((u.rootflank/'source-proof.json').read_bytes());root=(u.rootflank/'new-root-tube-crest-target.f32').read_bytes();assert c4['actual_candidate_ready'] and H(root)==c4['actual_source_new_root_target_sha256'] and H(blobs[1])==c4['actual_prior_adult_source_sha256']
    c5=json.loads((u.relief/'source-proof.json').read_bytes());relief=(u.relief/'new-cortex-day-relief-poses.f32').read_bytes();c6=json.loads((u.separation/'source-proof.json').read_bytes());m0=(u.materialproof/'source-proof.json').read_bytes();material=json.loads(m0);assert H(relief)==c5['actual_source_day_relief_sha256']==c6['actual_source_relief_sha256']=='3c3698277120ea2181ff2dcd128c0b8a68e468399da0df96915674805045ab45' and c5['actual_candidate_ready'] and c6['actual_candidate_ready'] and c6['actual_total_aabb_overlap_pairs']==0 and H(m0)=='d7f477f6fbac817570faa848a6fe82008cf4cc532b6b9a3470a60d200ffaad4c' and material['actual_candidate_ready']
    from native_author_euc_v5011_actual_material_patch import snapshot
    prior=json.loads(D.texts['V5011 exact native geometry and prior V49 material lineage'].as_string());assert prior['actual_before_after_literal_native_geometry_exact'] and prior['actual_previous_native_sha256']=='0dcd3bdffc4d2b668578ec734cc10570a22601dc69b70c9efaa56d6c8765b7db' and prior['actual_v50_independent_source_proof_sha256']==H(m0) and snapshot(D,S)==prior['actual_native_geometry_signature']
    if u.mode=='static':
        p=static(bpy,S,D,q,blobs,u,root,relief,material);p['actual_additional_source_native_rows']=new_static(bpy,D,rows);p['actual_secondary_native_source_rows']=secondary_static(bpy,D,rows2);p['actual_broad_primary_native_source_rows']=primary_static(bpy,D,rows3)
    else:
        assert u.frame is not None;p=date(bpy,S,D,q,blobs,u.frame,root,relief);p.update(new_date(bpy,S,D,rows,u.frame));p.update(secondary_date(bpy,S,D,rows2,u.frame));p.update(primary_date(bpy,S,D,rows3,u.frame))
    if u.mode=='static':p['actual_v50_palette_source_ramps_exact']=p.pop('actual_v48_palette_source_ramps_exact')
    p.update(actual_v5011_old_native_geometry_snapshot_exact=True,actual_native_master_sha256=u.master_sha,actual_source_inputs=receipt,actual_new_source_receipt_sha256=sha(u.cohorts/'source-proof.json'),actual_secondary_source_receipt_sha256=sha(u.secondary/'source-proof.json'),actual_broad_primary_source_receipt_sha256=sha(u.broad/'source-proof.json'),actual_root_flank_source_receipt_sha256=sha(u.rootflank/'source-proof.json'),actual_geometric_cortex_source_receipt_sha256=sha(u.relief/'source-proof.json'),actual_geometric_cortex_separation_sha256=sha(u.separation/'source-proof.json'),actual_cohort_material_source_receipt_sha256=H(m0));u.receipt.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');assert sha(u.master)==u.master_sha;print(json.dumps({k:v for k,v in p.items()if k not in ('actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact','actual_original_and_new_curl_driver_rows','actual_additional_source_native_rows','actual_new_source_clock_and_shape_rows','actual_secondary_native_source_rows','actual_secondary_native_source_clock_rows')},sort_keys=True),flush=True)
if __name__=='__main__':main()
