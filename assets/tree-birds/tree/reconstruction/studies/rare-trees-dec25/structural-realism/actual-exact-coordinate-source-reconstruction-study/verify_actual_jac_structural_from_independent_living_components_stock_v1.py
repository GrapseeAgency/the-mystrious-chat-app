"""Independent reconstructed V3/V4 native source stock, no original file claim.
Every corrected numerical KeyBlock from exact archived reconstruction, every
native source organ seat and phase count, correct actual soil pressure shape
and source camera action signature, same earlier donor geometry. No save or
render; actual mature realism corrections and supported owner stage pending.
"""
from pathlib import Path
import json,sys,hashlib,ast
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from verify_reauthored_v1_native_editable_stock_v1 import coords,action
from reauthor_structural_cambium_from_verified_rebuilt_living_crown_v1 import HIST
def compare_identity(old,new):
    names=('species','seed','full_profile_camera','native_macro_optics','summary','stable_axis_history','real_leaf_traits','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','physical_pose_frames')
    matches={n:old[n]==new[n]for n in names};assert all(matches.values());return matches
from verify_actual_reconstructed_living_fruit_binding_v1 import verify_fruit

GROUNDPINS={"jac":"b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352","silk":"20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa"}
def cameras(S):
    rows=[]
    for o in sorted((x for x in S.objects if x.type=='CAMERA'),key=lambda o:o.name):
        vals=[]
        for d in (o,o.data):
            ac=d.animation_data.action if d.animation_data else None
            if ac:
                for fc in sorted(ac.fcurves,key=lambda fc:(fc.data_path,fc.array_index)):
                    vals.append((fc.data_path,fc.array_index,coords(fc.keyframe_points,'co',2).tobytes().hex(),tuple(k.interpolation for k in fc.keyframe_points)))
        rows.append((o.name,o.data.name,tuple(vals)))
    return hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()

def main(root,sp,P,SHA,PROV,out):
    assert Path(bpy.data.filepath).resolve()==P and source.sha(P)==SHA
    r=P.parent/'actual-distinct-structural-native-reconstruction-receipt.json';assert source.sha(r)==PROV
    R=json.loads(r.read_bytes());A=json.loads(P.with_suffix('.author.json').read_bytes())
    assert R['species']==sp and R['actual_new_structural_native_master_sha256']==SHA==A['sha256'] and source.sha(P.with_suffix('.author.json'))==R['actual_new_structural_native_author_sha256']
    assert sp=='jac' and R['original_native_binary_recovered'] is False and R['actual_distinct_human_status_retained'] and R['provenance']['actual_independent_living_component_stock']['actual_all_four_living_components_independently_stocked']
    assert all(R['historical_actual_structural_metrics_matches'].values())
    old=json.loads(source.bound(root,HIST[sp][1:]).read_bytes());assert compare_identity(old,A)==R['historical_original_author_witness_matches']
    P0=Path(__file__).resolve().parent/'actual-jac-living-terrain-stage-native-v1/Cerrado-Jacaranda-Living-Terrain-Stage-v1.author.json'
    a0=json.loads(P0.read_bytes());assert source.sha(P0)==R['provenance']['verified_reconstructed_prior_native_author_sha256'] and A['status'].startswith(a0['status']) and A['status'].endswith('V3 Provisional rooted cambial crown and gradual dry tropical phenology')
    src=source.PINS[sp];PRE=source.bound(root,src['receipt']);pre=json.loads(PRE.read_bytes())
    archive=PRE.parent/pre['array_archive_filename'];assert source.sha(archive)==pre['array_archive_sha256']==src['expected_ring_archive']
    K={};p=source.bound(root,("structural-realism/persian-jacaranda-reviewed-v4-v3/living_structural_axes.py","3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4"));exec(compile(p.read_bytes(),str(p),'exec'),K)
    B=bpy.data;S=bpy.context.scene
    assert not B.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
    assert S.camera.name==A['full_profile_camera'];CAM=cameras(S)
    assert CAM==old['structural_living_junction_revision']['camera_native_action_sha256']==A['structural_living_junction_revision']['camera_native_action_sha256']
    F=np.asarray(A['physical_pose_frames'],dtype='f4')
    rows=[];center={};count=0
    with np.load(archive,allow_pickle=False)as arr:
        for i,w in enumerate(A['stable_axis_history']):
            o=B.objects[w['native_object']];assert o.type=='MESH'and o.data.shape_keys and not o.data.shape_keys.use_relative and not o.modifiers
            assert int(o['Parent axis ID'])==(w['parent'] if w['parent']is not None else -1) and abs(float(o['Fixed parent material station'])-w['parent_station'])<2.e-7
            assert int(o['First emergence native frame'])==w['born']
            assert np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-np.eye(4)))<1.e-6
            b=o.data.shape_keys.key_blocks;dates=arr[f'axis_{i:04d}_dates'];v=arr[f'axis_{i:04d}_rings']
            assert len(b)==len(dates) and source.hd(v)==pre['axes'][i]['corrected_coordinate_bytes_sha256']
            k=[]
            for j,(f,x)in enumerate(zip(dates,b)):
                assert x.name==('Persistent topology • seed frame'if j==0 else f'Native continuity | {f:03d}') and (j==0 or x.interpolation=='KEY_LINEAR')
                k.append(coords(x.data,'co',3).reshape(v.shape[1:]));count+=1
            x=np.asarray(k,dtype='<f4');assert np.array_equal(x,v),i
            assert np.array_equal(coords(o.data.vertices,'co',3).reshape(v.shape[1:]),v[0])
            fc=o.data.shape_keys.animation_data.action.fcurves.find('eval_time')
            cc=coords(fc.keyframe_points,'co',2);assert np.array_equal(cc[:,0],dates) and all(t.interpolation=='LINEAR'for t in fc.keyframe_points)
            assert np.max(np.abs(cc[:,1]-np.asarray([q.frame for q in b])))<1.e-4
            center[i]=np.asarray([K['centers'](K['sample']((dates,v),int(f)))for f in F],dtype='f8')
            rows.append(dict(axis=i,native_actor=o.name,actual_native_key_count=len(dates),actual_corrected_key_float32_sha256=source.hd(x)))
    assert count==src['total_keys'] and len(rows)==src['total_axes']
    orgcounts={};phases={};nloc=0;maxgap=0.
    for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
        n=0
        for w in A[key]:
            o=B.objects[w['name']]
            assert o.parent is None and not o.modifiers and not o.constraints and o.type=='MESH'
            cc=center[w['axis']];t=K['clamp'](float(w['station']))*(cc.shape[1]-1);j=min(cc.shape[1]-2,int(t))
            expected=cc[:,j,:]*(1-(t-j))+cc[:,j+1,:]*(t-j)
            actual=np.column_stack([action(o,'location',k,F)for k in range(3)])
            assert np.array_equal(actual,expected.astype('f4')),o.name
            residual=float(np.max(np.linalg.norm(actual.astype('f8')-expected,axis=1)));maxgap=max(residual,maxgap);nloc+=len(F)
            assert all(np.isfinite(action(o,'scale',k,F)).all()for k in range(3))
            hs=[]
            for p in ('hide_render','hide_viewport'):
                h=o.animation_data.action.fcurves.find(p,index=0);assert h and all(x.interpolation=='CONSTANT'for x in h.keyframe_points)
                hs.append(coords(h.keyframe_points,'co',2))
            assert np.array_equal(*hs);n+=len(hs[0])
        orgcounts[kind]=len(A[key]);phases[kind]=n
    assert maxgap==old['structural_living_junction_revision']['authored_node_seat_max_key_residual_m']
    assert phases==old['structural_living_junction_revision']['native_zero_size_visibility_hinge_counts']
    # Exact original archived actual soil basis and relative pressure payload.
    gp=root/'structural-realism/actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1'/f'{sp}.json'
    assert source.sha(gp)==GROUNDPINS[sp];G=json.loads(gp.read_bytes())
    m=B.meshes[G['actual_source_original_ground_mesh']];k=m.shape_keys.key_blocks
    assert len(k)==2
    b0=coords(k[0].data,'co',3);b1=coords(k[1].data,'co',3)
    assert source.hd(b0)==G['actual_original_ground_vertex_sha256']
    assert source.hd(b1)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']
    assert np.array_equal(b0,np.asarray(G['actual_original_ground_shape_basis_xyz'],'f4')) and np.array_equal(b1,np.asarray(G['actual_original_ground_relative_pressure_xyz'],'f4'))
    loops=np.asarray([i for p in m.polygons for i in p.vertices],dtype='<i4');offs=np.r_[np.int32(0),np.cumsum([len(p.vertices)for p in m.polygons],dtype='<i4')].astype('<i4')
    assert source.hd(loops)==G['actual_original_ground_corner_vertices_sha256'] and source.hd(offs)==G['actual_original_ground_face_offsets_sha256']
    f=m.shape_keys.animation_data.action.fcurves.find('key_blocks["Gradual soil relief beside expanding true roots"].value')
    assert f and len(f.keyframe_points)==5
    control=np.asarray([[x.handle_left[:],x.co[:],x.handle_right[:]]for x in f.keyframe_points],dtype='f4')
    old_controls=np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f4')[:,:,:2]
    assert np.array_equal(control,old_controls)
    fruit_binding=verify_fruit(root,sp,A)
    res=dict(scope='Actual independently reopened distinct reconstructed structural V3/V4 master: all exact corrected historical native KeyBlock values, actor seats/phase counts, exact real ground pressure and native camera action. Earlier mature art remained unacceptable; deeper root, branch, season and optics still held.',species=sp,
       actual_reconstructed_master_sha256=SHA,actual_reconstructed_stock_provenance_sha256=PROV,exact_archived_corrected_key_archive_sha256=source.sha(archive),
       actual_native_wood_axis_count=len(rows),actual_native_wood_key_count=count,actual_all_native_corrected_coordinate_keys_exact=True,actual_native_camera_action_sha256=CAM,actual_native_verified_fruit_binding=fruit_binding,actual_native_organ_counts=orgcounts,actual_native_organ_key_count=nloc,actual_native_max_organ_location_residual_m=maxgap,actual_native_phase_hinge_counts=phases,
       actual_root_near_ground_basis_sha256=source.hd(b0),actual_root_near_ground_pressure_shape_sha256=source.hd(b1),all_exact_original_ground_native_pressure_controls=True,actual_complete_structural_native_stock_pass=True,original_historical_native_binary_recovered=False)
    (out/'actual-rebuilt-structural-native-stock-receipt.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(res,ensure_ascii=False),flush=True)
if __name__=='__main__':
    sp,p,sha,prov,o=sys.argv[sys.argv.index('--')+1:]
    main(Path(__file__).resolve().parents[2],sp,Path(p).resolve(),sha,prov,Path(o).resolve())
