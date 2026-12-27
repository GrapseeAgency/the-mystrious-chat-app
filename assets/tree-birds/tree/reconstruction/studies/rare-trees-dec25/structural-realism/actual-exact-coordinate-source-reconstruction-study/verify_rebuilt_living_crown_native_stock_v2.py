"""Independent actual editable reconstructed V2 Jac/V3.1 Silk native stock.
Original source-coordinate raw archive must be exact per-axis; check all
real native reopened absolute shape keys against exact published original
per-axis byte receipts, all native owner/source location action dates, true
donor source geometry and widened/folded physical leaf donors. No save.
"""
from pathlib import Path
import sys,json,ast,math,random
from math import sin,cos,pi,sqrt,atan2,exp
import numpy as np
import bpy
from mathutils import Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
import verify_reauthored_v1_author_metadata_source_v1 as metadata
from verify_reauthored_v1_native_editable_stock_v1 import coords,action,check_mesh
from reauthor_living_crown_from_verified_reconstructed_v1_v1 import compare_creator_witness
from verify_actual_reconstructed_living_fruit_binding_v1 import verify_fruit

def main(root,sp,P,master_sha,prov_sha,raw,raw_sha,out):
    assert source.sha(P)==master_sha and source.sha(raw)==raw_sha and Path(bpy.data.filepath).resolve()==P
    rp=P.parent/'living-crown-reconstruction-source-receipt.json'
    assert source.sha(rp)==prov_sha;R=json.loads(rp.read_bytes())
    A=json.loads(P.with_suffix('.author.json').read_bytes())
    assert R['species']==sp and R['actual_new_living_crown_master_sha256']==master_sha==A['sha256'] and R['actual_new_living_crown_author_sha256']==source.sha(P.with_suffix('.author.json'))
    assert R['provenance']['exact_original_prior_raw_coordinate_archive_sha256']==raw_sha and R['original_historical_native_scene_byte_identity_not_claimed']
    q=source.PINS[sp];old_author=json.loads(source.bound(root,q['author']).read_bytes())
    assert compare_creator_witness(old_author,A)==R['all_actual_historical_author_witnesses_match']
    expected=json.loads(source.bound(root,q['receipt']).read_bytes())['axes']
    B=bpy.data;S=bpy.context.scene
    assert not B.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
    assert S.camera.name==A['full_profile_camera'] and len([x for x in S.objects if x.type=='CAMERA'])==6
    F=np.asarray(A['physical_pose_frames'],dtype='f4')
    actors=A['stable_axis_history'];L,E=source.source_modules(root,sp)
    assert len(actors)==q['total_axes']==len(L.axes)
    count=0;wood=[]
    with np.load(raw,allow_pickle=False)as arch:
        assert len(arch.files)==2*len(actors)
        for i,w in enumerate(actors):
            assert i==w['id']==expected[i]['axis']
            o=B.objects[w['native_object']]
            assert int(o['Parent axis ID'])==(w['parent'] if w['parent'] is not None else -1)
            assert abs(float(o['Fixed parent material station'])-float(w['parent_station']))<2.e-7
            assert int(o['First emergence native frame'])==w['born'] and not o.modifiers
            key=o.data.shape_keys;assert key is not None and not key.use_relative
            date=arch[f'axis_{i:04d}_dates'];v=arch[f'axis_{i:04d}_rings']
            assert source.hd(v)==expected[i]['exact_old_coordinate_bytes_sha256']
            assert source.hd(date)==expected[i]['date_bytes_sha256']
            assert len(key.key_blocks)==len(date)
            rows=[]
            for f,k in zip(date,key.key_blocks):
                assert k.name==('Persistent topology • seed frame' if f==1 else f"Native continuity | {f:03d}") and k.interpolation=='KEY_LINEAR'
                x=coords(k.data,'co',3).reshape(v.shape[1:])
                rows.append(x);count+=1
            actual=np.asarray(rows,dtype='<f4')
            assert np.array_equal(actual,v),(i,'source native actual prior raw coordinates mismatch')
            assert np.array_equal(coords(o.data.vertices,'co',3).reshape(v.shape[1:]),v[0])
            wood.append(dict(axis=i,native_actor=o.name,actual_key_count=len(date),actual_old_native_raw_coordinate_sha256=source.hd(actual)))
    assert count==q['total_keys']
    S0=root/source.BASE_AUTHOR[0];T=ast.parse(S0.read_bytes())
    specimen=json.loads((root/metadata.PINS[sp][2]).read_bytes())
    E.update(Q=specimen,H=specimen['habit'],Quaternion=Quaternion,sqrt=sqrt,atan2=atan2,random=random,sin=sin,cos=cos,pi=pi)
    source.compile_nodes(S0,[source.select_def(T,ast.FunctionDef,n)for n in ('leaf_shape','spindle','albizia','trumpet','jacaranda','fruit_shape')],E)
    donors=[]
    for k in range(7):
        g,trait=E['leaf_shape'](k,k<2)
        actual=B.meshes[f"Native twice-divided compound leaf • {k:02d}"]
        v=np.asarray(g.p,dtype='<f4');length=float(v[:,1].max())
        sy=min(1.16,(.49 if sp=='jac' else .50)/max(.001,length))if k>=2 else min(1.10,(.26 if sp=='jac' else .27)/max(.001,length))
        sx=(1.17 if sp=='jac' else 1.23)if k>=2 else 1.10
        v[:,0]*=sx;v[:,1]*=sy
        assert np.array_equal(coords(actual.vertices,'co',3),v)
        assert [tuple(x.vertices)for x in actual.polygons]==g.f and [x.material_index for x in actual.polygons]==g.m
        d=dict(mesh=actual.name,coordinate_sha256=source.hd(v),vertices=len(v),faces=len(g.f))
        if sp=='silk':
            keys=actual.shape_keys;assert keys and len(keys.key_blocks)==2
            assert np.array_equal(coords(keys.key_blocks[0].data,'co',3),v)
            fg,_=E['leaf_shape'](k,k<2,.82)
            fgv=np.asarray(fg.p,dtype='<f4');fgv[:,0]*=sx;fgv[:,1]*=sy
            f2=coords(keys.key_blocks[1].data,'co',3)
            assert np.array_equal(f2,fgv)
            d['actual_native_folded_source_sha256']=source.hd(f2)
        else:assert actual.shape_keys is None
        donors.append(d)
    for k in range(6):
        g=E['albizia' if sp=='silk' else 'jacaranda'](k)
        donors.append(check_mesh(g,B.meshes[f'Actual flowering anatomy variant {k}']))
    # All source native actors' hinge location actions are exact generated
    # source ownership; actual old/new member names already author-verified.
    nloc=0;maxerr=0.;orgcounts={}
    for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
        for row in A[key]:
            o=B.objects[row['name']];ar=L.axes[row['axis']]
            assert o.type=='MESH'
            assert int(o['Hinged on actual axis'] if kind=='leaf' else o['Bearing axis'])==row['axis']
            loc=np.column_stack([action(o,'location',k,F)for k in range(3)])
            target=np.asarray([tuple(ar.point(row['station'],L.age(int(f)),int(f)))for f in F],dtype='<f4')
            error=float(np.max(np.linalg.norm(loc.astype('f8')-target.astype('f8'),axis=1)))
            assert np.array_equal(loc,target),(kind,o.name,error)
            maxerr=max(maxerr,error);nloc+=len(F)
            for path in ('rotation_euler','scale'):assert all(np.isfinite(action(o,path,i,F)).all() for i in range(3))
        orgcounts[kind]=len(A[key])
    fruit_binding=verify_fruit(root,sp,A)
    result=dict(scope="Distinct actual independent rebuilt V2/V3.1 native stock. Every old raw coordinate key exact published archive hash, every native source-organ owner location at all 55 authored dates, physical original leaf/pinna-fold and flowering source donor coordinates. No original historical binary identity or real final art claimed.",species=sp,actual_rebuilt_master_sha256=master_sha,actual_rebuilt_author_sha256=source.sha(P.with_suffix('.author.json')),actual_rebuilt_provenance_sha256=prov_sha,exact_original_prior_raw_coordinate_archive_sha256=raw_sha,actual_native_wood_axes=len(wood),actual_native_shape_keys=count,all_actual_native_prior_original_coordinate_keys_exact=True,
        actual_native_source_wood_key_rows=wood,actual_native_source_donors=donors,actual_native_verified_fruit_binding=fruit_binding,actual_native_organ_owner_counts=orgcounts,actual_native_organ_location_source_keys=nloc,actual_native_source_max_owner_location_error_m=maxerr,actual_complete_rebuilt_living_crown_stock_pass=True,actual_original_historical_native_binary_recovery_not_claimed=True)
    (out/'actual-rebuilt-living-crown-native-stock-receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='actual_native_source_wood_key_rows'},ensure_ascii=False),flush=True)
if __name__=="__main__":
    sp,p,sha,prov,raw,rsha,out=sys.argv[sys.argv.index('--')+1:]
    root=Path(__file__).resolve().parents[2]
    main(root,sp,Path(p).resolve(),sha,prov,Path(raw).resolve(),rsha,Path(out).resolve())
