"""Independent root-coordinated read-only stock for fresh E5 replay native.
Never saves or renders. Static mode literal key/image/material source readback;
date mode actual selected dependency graph + terrain rays and local curl.
Native candidate (not historical master recovery, not optical acceptance).
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_rebuild_from_exact_replay_source_v42 import load,points,H,sha,saved

def smooth(q):q=min(1.,max(0.,float(q)));return q*q*(3.-2.*q)
def image_bytes(p):
    a=np.empty(len(p.pixels),dtype='f4');p.pixels.foreach_get(a);return np.rint(np.clip(a,0.,1.)*255.).astype('u1').tobytes()
def keys(o):return o.data.shape_keys.key_blocks
def mat_sig(m):
    assert m.use_nodes
    return sorted(((n.bl_idname,n.label,getattr(getattr(n,'image',None),'name',None),getattr(n,'interpolation',None))for n in m.node_tree.nodes),key=repr)
def assert_wheels(K,o):
    a=o.data.shape_keys.animation_data;assert a and all(f.driver.is_simple_expression and f.driver.is_valid for f in a.drivers)
    for x in K[1:]:
        f=[q for q in a.drivers if q.data_path==x.path_from_id('value')];assert len(f)==1
        assert len(f[0].driver.variables)==1 and f[0].driver.variables[0].targets[0].id.name.startswith('Clock · plant age apart from local weather')
    return len(a.drivers)
def static(bpy,S,D,q,blobs,u):
    B=q['blueprint'];r4,late,rolls=blobs;trunk=D.objects['Wood continuous bole · shared annual rings'];K=keys(trunk);assert len(K)==5 and all(K[i].relative_key==K[i-1]for i in (2,3,4));assert [points(k)for k in K]==[saved(B['thin']),saved(B['full']),saved(B['root_full']),r4,late];assert_wheels(K,trunk)
    assert len(trunk.data.polygons)==len(B['faces'])and all(tuple(f.vertices)==tuple(a)for f,a in zip(trunk.data.polygons,B['faces']));assert len(trunk.modifiers)==26
    from bark_field_e5 import ATLAS_NAME,ATLAS_2
    old=[(ATLAS_NAME,u.cache/'phase-primary.raw'),(ATLAS_2,u.cache/'phase-neighbor.raw'),('Replayed actual phase-boundary mineral fibre and rind weather',u.fields/'cortex-field.raw')];im=[]
    for name,p in old:
        x=D.images[name];assert x.packed_file and x.colorspace_settings.name=='Non-Color' and tuple(x.size)==(768,3072);actual=image_bytes(x);assert H(actual)==sha(p);im.append(dict(name=name,sha256=H(actual)))
    assert len(trunk.data.materials)==1 and trunk.data.materials[0].name=='Replayed physical rainbow cortex age strata' and 'Replayed source actual local grade height'in trunk.data.attributes
    M=trunk.data.materials[0];sig=mat_sig(M);assert sum(n[2]==ATLAS_NAME and n[3]=='Closest'for n in sig)==1 and sum(n[2]==ATLAS_2 and n[3]=='Closest'for n in sig)==1 and sum(n[2]=='Replayed actual phase-boundary mineral fibre and rind weather'and n[3]=='Linear'for n in sig)==1
    row=[];sz=902*12
    for i,r in enumerate(B['ribbons']):
        o=D.objects[f'Actual loose bark ribbon E {i:03d}'];K=keys(o);assert len(K)==5 and K[2].relative_key==K[1]and K[3].relative_key==K[2] and K[4].relative_key==K[3]
        raw=rolls[i*sz:(i+1)*sz];offset=np.frombuffer((u.clearance/'paired-host-normal-correction.f32').read_bytes(),'<f4').reshape(48,451,3)[i]
        target=(np.frombuffer(raw,'<f4').reshape(902,3).astype('f8')+np.concatenate((offset,offset),axis=0).astype('f8')).astype('<f4').tobytes()
        assert [points(x)for x in K]==[saved(r['thin']),saved(r['full']),saved(r['curl']),raw,target];assert_wheels(K,o)
        assert len(o.data.polygons)==len(r['faces'])and all(tuple(f.vertices)==tuple(v)for f,v in zip(o.data.polygons,r['faces']));assert [p.name for p in o.data.materials]==['Replayed dry old outer physical paper rind','Replayed pale fibrous real paper underside','Replayed oxidized thin torn edge'];assert all(v.material_index==(int(j%2==0)if j<800 else 2)for j,v in enumerate(o.data.polygons));assert abs(o['strip_clock_offset']-r['phase']*365.)<1e-8;row.append(dict(index=i,new_exact_curl_sha256=H(points(K[-2])),actual_paired_clearance_target_sha256=H(points(K[-1]))))
    assert S['source_rebuild_native_candidate_only'] and not S['historical_E9_native_recovered'] and not bpy.utils.blend_paths(absolute=False,packed=False)
    return dict(scope='Actual independent fresh E5 reconstruction native static source stock; no historical E9 binary or artistic claim.',actual_literal_five_bole_key_rows_sha256=[H(points(k))for k in keys(trunk)],actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact=row,actual_exact_original_and_new_source_image_rows=im,actual_wood_source_topology_and_26_hooks_exact=True,actual_source_live_cortex_graph_sha256=H(json.dumps(sig,sort_keys=True).encode()))
def date(bpy,S,D,q,blobs,frame):
    from mathutils import Vector,Matrix
    B=q['blueprint'];from architecture import build
    P=build('eucalyptus');S.frame_set(frame);C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));age=float(C['Years']);day=float(C['Day']);g=min(1.,max(0.,age/27.5));g=g*(.6+.4*g);rg=smooth((age-.8)/3.6);late=smooth((age-1.65)/1.15);ad=smooth((age-12)/5.5);r4,target,rolls=blobs
    K0=np.asarray(B['thin'],'f8');K1=np.asarray(B['full'],'f8');K2=np.asarray(B['root_full'],'f8');K3=np.frombuffer(r4,'<f4').reshape(-1,3).astype('f8');K4=np.frombuffer(target,'<f4').reshape(-1,3).astype('f8');expected=K0+(K1-K0)*g+(K2-K1)*g*rg+(K3-K2)*g*rg*late+(K4-K3)*g*ad
    trunk=D.objects['Wood continuous bole · shared annual rings'];K=keys(trunk)
    assert max(abs(K[i].value-v)for i,v in enumerate([1.,g,g*rg,g*rg*late,g*ad])if i)<2e-6
    dg=bpy.context.evaluated_depsgraph_get();rig={int(o['native_axis_id']):o for o in D.objects if 'native_axis_id'in o};A={i:np.array(rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i))),dtype='f8')for i in P.main};owners=np.asarray(B['owner'],dtype=np.int32);pred=np.empty_like(expected)
    for i in P.main:
        ix=owners==i;m=A[i];pred[ix]=expected[ix]@m[:3,:3].T+m[:3,3]
    e=trunk.evaluated_get(dg);m=e.to_mesh()
    try:
        val=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',val);val=val.reshape(-1,3);assert val.shape==pred.shape and np.isfinite(val).all();err=float(np.max(np.linalg.norm(val-pred,axis=1)));assert err<.0005
        ground=D.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);root_tip=[]
        for i in B['root_outer_ring']:
            p=val[i];hit,h,normal,idx=ground.ray_cast(Vector((p[0],p[1],5.)),Vector((0,0,-1)),distance=12.);assert hit;root_tip.append(float(p[2]-h.z))
        assert age<=.8 or max(root_tip)<.006
    finally:e.to_mesh_clear()
    roll=[]
    for i,r in enumerate(B['ribbons']):
        o=D.objects[f'Actual loose bark ribbon E {i:03d}'];K=keys(o);d=day+r['phase']*365.;d-=365.*(d>=365.);alpha=min(1.,max(0.,(d-299.)/66.));assert abs(K[2].value-alpha)<2e-6 and abs(K[3].value-alpha)<2e-6 and abs(K[4].value-g)<2e-6;roll.append(dict(sheet=i,actual_old_new_curl_progress=alpha))
    return dict(scope='Actual native dependency graph from exact new replay-derived source date, no art or animation acceptance.',actual_frame=frame,original_native_age_years=age,original_native_local_day=day,actual_all_22913_evaluated_bole_vertices_max_error_m=err,actual_64_outer_root_tip_max_above_terrain_m=max(root_tip),actual_original_and_new_curl_driver_rows=roll)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('master',type=Path);ap.add_argument('master_sha');ap.add_argument('cache',type=Path);ap.add_argument('chart',type=Path);ap.add_argument('late',type=Path);ap.add_argument('peel',type=Path);ap.add_argument('fields',type=Path);ap.add_argument('clearance',type=Path);ap.add_argument('mode',choices=('static','date'));ap.add_argument('receipt',type=Path);ap.add_argument('--frame',type=int);ap.add_argument('--permit',required=True);u=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);assert u.permit=='ROOT_COORDINATED_FRESH_REPLAY_INDEPENDENT_STOCK_ONLY'and not u.receipt.exists() and sha(u.master)==u.master_sha
    import bpy
    assert bpy.data.filepath==str(u.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    base=Path(__file__).resolve().parent.parent/'rainbow-eucalyptus/revision-e5/Source';sys.path.insert(0,str(base));q,blobs,receipt=load(u.cache,u.chart,u.late,u.peel);S=bpy.context.scene;D=bpy.data
    clear=json.loads((u.clearance/'source-proof.json').read_bytes());cr=(u.clearance/'paired-host-normal-correction.f32').read_bytes();assert clear['actual_candidate_ready'] and clear['actual_new_violation_count']==0 and H(cr)==clear['actual_paired_correction_sha256'] and len(cr)==48*451*12
    assert clear['actual_late_source_receipt_sha256']==receipt['adult_bole_sha256'] and clear['actual_roll_source_receipt_sha256']==receipt['paper_roll_sha256'];receipt['mature_paired_sheet_clearance_gate_sha256']=sha(u.clearance/'source-proof.json')
    if u.mode=='static':p=static(bpy,S,D,q,blobs,u)
    else:assert u.frame is not None;p=date(bpy,S,D,q,blobs,u.frame)
    p.update(actual_native_master_sha256=u.master_sha,actual_source_inputs=receipt);u.receipt.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');assert sha(u.master)==u.master_sha;print(json.dumps({k:v for k,v in p.items()if k not in ('actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact','actual_original_and_new_curl_driver_rows')},sort_keys=True),flush=True)
if __name__=='__main__':main()
