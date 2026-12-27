"""Root-only independent native reopen of newly authored original-source scene.
No saving, rendering, modifying prior files or claiming original binary recovery.
Check actual all original wood key geometry against genuine frozen source, and
radial corrected old input hashes against recovered exact prior source array.
Check every real original donor's actual native vertices/topology/material
indices, scene structure and original biological actor location key ownership.
Author metadata and input archive must be exact pinned new local source.
"""
from pathlib import Path
import ast,hashlib,json,sys,math,random
from math import sin,cos,pi,exp,sqrt,atan2
import numpy as np
import bpy
from mathutils import Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as recovery
import verify_reauthored_v1_author_metadata_source_v1 as metadata

def coords(c,field,width):
    a=np.empty(len(c)*width,dtype='f4');c.foreach_get(field,a)
    return a.reshape(len(c),width)
def arrayhash(a):return recovery.hd(a)
def check_mesh(g,m):
    a=np.asarray(g.p,dtype='<f4');b=coords(m.vertices,'co',3)
    assert np.array_equal(a,b),(m.name,'actual native donor raw positions')
    assert [tuple(x.vertices) for x in m.polygons]==g.f,(m.name,'actual native donor face topology')
    assert [x.material_index for x in m.polygons]==g.m,(m.name,'donor material indices')
    return dict(mesh=m.name,vertices=len(a),faces=len(g.f),native_raw_positions_sha256=arrayhash(b))
def action(o,path,index,F):
    assert o.animation_data and o.animation_data.action
    fc=o.animation_data.action.fcurves.find(path,index=index);assert fc is not None
    d=coords(fc.keyframe_points,'co',2)
    assert np.array_equal(d[:,0],F) and all(x.interpolation=="LINEAR" for x in fc.keyframe_points),(o.name,path,index)
    return d[:,1]

def main(root,sp,P,SHA,meta_sha,raw,raw_sha,out):
    assert Path(bpy.data.filepath).resolve()==P and recovery.sha(P)==SHA
    assert out.is_dir()and not any(out.iterdir())
    M=P.parent/'metadata-source-comparison.json';assert recovery.sha(M)==meta_sha
    result=metadata.compare(root,sp,P)
    old_m=json.loads(M.read_bytes());assert result==old_m
    A=json.loads(P.with_suffix('.author.json').read_bytes());old_n=recovery.PINS[sp]['old_count']
    # Bind the recovered exact actual old corrected source-coordinate archive.
    assert recovery.sha(raw)==raw_sha
    rr=json.loads((raw.parent/'coordinate-reconstruction-receipt.json').read_bytes())
    assert rr['mode']=='full' and rr['species']==sp and rr['full_original_input_coordinate_archive_reconstructed'] and rr['raw_reconstruction_archive_local_sha256']==raw_sha and not rr['exact_native_parent_binary_recovered']
    L,E=recovery.source_modules(root,sp)
    actual_source=Path(root/recovery.BASE_AUTHOR[0]);T=ast.parse(actual_source.read_bytes())
    q=json.loads((root/metadata.PINS[sp][2]).read_bytes())
    E.update(Q=q,H=q['habit'],Quaternion=Quaternion,sqrt=sqrt,atan2=atan2,random=random,sin=sin,cos=cos,pi=pi)
    # Exact source donor definitions, not original author body or bpy calls.
    recovery.compile_nodes(actual_source,[recovery.select_def(T,ast.FunctionDef,n)for n in ('leaf_shape','spindle','albizia','trumpet','jacaranda','fruit_shape')],E)
    D=bpy.data;S=bpy.context.scene;assert not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
    assert S.camera.name==A['full_profile_camera']
    assert len([o for o in S.objects if o.type=='CAMERA'])==6
    F=np.asarray(A['physical_pose_frames'],dtype='f4');assert len(F)==55
    old_w=A['stable_axis_history'];assert len(old_w)==old_n
    wood_rows=[];total=0
    with np.load(raw,allow_pickle=False)as ark:
        for i,w in enumerate(old_w):
            ar=L.axes[i];assert ar.n==i==w['id']
            ob=D.objects[w['native_object']]
            assert int(ob['Parent axis ID'])==(w['parent'] if w['parent'] is not None else -1)
            assert abs(float(ob['Fixed parent material station'])-float(w['parent_station']))<2.e-7
            assert int(ob['First emergence native frame'])==w['born'] and not ob.modifiers
            key=ob.data.shape_keys;assert key is not None and not key.use_relative
            n=13 if ar.depth<=2 else 9;k=11 if ar.depth<=1 else 7
            dates=ark[f'axis_{i:04d}_dates'];prior=ark[f'axis_{i:04d}_rings']
            assert len(key.key_blocks)==len(dates)
            for j,(f,x) in enumerate(zip(dates,prior)):
                kb=key.key_blocks[j]
                assert kb.name==('Persistent topology • seed frame' if j==0 else f"Native continuity | {f:03d}")
                assert kb.interpolation=='KEY_LINEAR'
                actual=coords(kb.data,'co',3).reshape(n,k,3)
                original_source=np.asarray(E['woodmesh'](ar,L.age(int(f)),int(f)).p,dtype='<f4').reshape(n,k,3)
                assert np.array_equal(actual,original_source),(i,int(f),'raw key coordinate source mismatch')
                # Compute original V2/V3.1 prior cambium correction on ACTUAL
                # reopened V1 key data. Compare exact prior author input archive.
                v=actual.astype('f8');c=v.mean(axis=1,keepdims=True);age=L.age(int(f))
                rat=np.asarray([E['radius'](ar,j/(n-1),age)/E['oldrad'](ar,j/(n-1),age)for j in range(n)]).reshape(n,1,1)
                corr=(c+(v-c)*rat).astype('f4')
                assert np.array_equal(corr,x),(i,int(f),'actual V1 native radial replay not old exact prior coordinate hash')
                total+=1
            basis=np.asarray(E['woodmesh'](ar,L.age(int(dates[0])),int(dates[0])).p,dtype='<f4')
            assert np.array_equal(coords(ob.data.vertices,'co',3),basis),(i,'native mesh basis drift')
            wood_rows.append(dict(axis=i,actor=ob.name,actual_original_native_shape_keys=len(dates),exact_native_v1_and_prior_radial_replay_all_keys_match=True))
    donors=[]
    for k in range(7):
        g,trait=E['leaf_shape'](k,k<2)
        assert trait==A['real_leaf_traits'][k]
        m=D.meshes[f'Native twice-divided compound leaf • {k:02d}']
        t=check_mesh(g,m)
        if sp=='silk':
            key=m.shape_keys;assert key and len(key.key_blocks)==2
            fg,_=E['leaf_shape'](k,k<2,.82)
            assert np.array_equal(coords(key.key_blocks[0].data,'co',3),np.asarray(g.p,dtype='<f4'))
            fold=coords(key.key_blocks[1].data,'co',3)
            assert np.array_equal(fold,np.asarray(fg.p,dtype='<f4'))
            t['native_folded_shape_sha256']=arrayhash(fold)
        else:assert m.shape_keys is None
        donors.append(t)
    for k in range(6):
        g=E['albizia' if sp=='silk' else 'jacaranda'](k)
        donors.append(check_mesh(g,D.meshes[f'Actual flowering anatomy variant {k}']))
    # The exact original source author creates four nominal recipes but
    # actually binds fruit only on axes n%8<=1; donor index n%4, so variants
    # 2/3 have no actor users. Blender discards zero-user meshes on reopen.
    # Verify *every* actual used native donor and source actor assignment;
    # distinguish source-only unused recipe geometry from native evidence.
    expected_fruit={};fruit_source_lengths={}
    for row in A['fruit_anchor_witnesses']:
        ax=row['axis'];dry=bool(row['dry'])
        assert ax%8<=1
        k=ax%4;name=f'{"Dry" if dry else "Green"} actual {"legume" if sp=="silk" else "capsule"} {k}'
        expected_fruit.setdefault(name,set()).add(row['name'])
    assert len(expected_fruit)==4 and all(s for s in expected_fruit.values())
    assert sum(len(x)for x in expected_fruit.values())==len(A['fruit_anchor_witnesses'])
    unused_recipe_rows=[]
    for k in range(4):
        g,length=E['fruit_shape'](k);fruit_source_lengths[k]=length
        for n in ('Green','Dry'):
            name=f'{n} actual {"legume" if sp=="silk" else "capsule"} {k}'
            users=sorted(o.name for o in D.objects if o.type=='MESH' and o.data.name==name)
            assert users==sorted(expected_fruit.get(name,set())),name
            mesh=D.meshes.get(name)
            if users:
                assert mesh is not None and k in (0,1) and int(mesh.users)==len(users)
                r=check_mesh(g,mesh);r['actual_linked_native_actor_count']=len(users);donors.append(r)
            else:
                assert k in (2,3)
                r=dict(recipe_name=name,source_recipe_vertices=len(g.p),source_recipe_faces=len(g.f),
                       source_recipe_raw_position_sha256=arrayhash(np.asarray(g.p,dtype='<f4')),
                       actual_native_linked_actor_count=0,actual_native_unlinked_datablock_present=mesh is not None,
                       actual_source_only_recipe_not_claimed_linked_native=True)
                if mesh is not None:
                    assert mesh.users==0
                    r['actual_optional_unlinked_mesh_geometry']=check_mesh(g,mesh)
                unused_recipe_rows.append(r)
    assert len(donors)==17 and len(unused_recipe_rows)==4
    # Actual source original organ owner locations/55 authored dates, actual every fruit actor linked donor.
    # Their source actors are not generic replacement geometry. Existing source
    # original raw rotation and scale curves remain finite, unchanged in this
    # probe; old binary missing means their original raw byte custody separate.
    organ_counts={};seat_checks=0;maxerr=0.
    for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
        seen=set()
        for row in A[key]:
            assert row['name'] not in seen;seen.add(row['name'])
            o=D.objects[row['name']];ar=L.axes[row['axis']]
            assert o.type=='MESH'
            assert int(o['Hinged on actual axis'] if kind=='leaf' else o['Bearing axis'])==row['axis']
            if kind=='fruit':
                k=row['axis']%4
                name=f'{"Dry" if row["dry"] else "Green"} actual {"legume" if sp=="silk" else "capsule"} {k}'
                assert row['name'] in expected_fruit[name] and o.data.name==name and k in (0,1)
                assert row['length_m']==fruit_source_lengths[k]
            elif kind=='leaf':
                assert o.data.name==f"Native twice-divided compound leaf • {int(o['Compound morphology variant']):02d}"

            loc=np.column_stack([action(o,'location',k,F)for k in range(3)])
            expected=np.asarray([tuple(ar.point(row['station'],L.age(int(f)),int(f)))for f in F],dtype='<f4')
            err=float(np.max(np.linalg.norm(loc.astype('f8')-expected.astype('f8'),axis=1)))
            assert np.array_equal(loc,expected),(o.name,kind,err)
            maxerr=max(maxerr,err);seat_checks+=len(F)
            for path in ('rotation_euler','scale'):
                assert all(np.isfinite(action(o,path,i,F)).all() for i in range(3))
        organ_counts[kind]=len(seen)
    result=dict(scope="Independent actual native V1 reconstructed scene stock: all original raw wood coordinates, exact radial input replay, true donor geometry and native 55-date source organ owner locations. Original historical native .blend not claimed identical; actual full mature source correction, roots/branch union/season/optical final hold.",species=sp,new_original_source_master_sha256=SHA,new_original_author_receipt_sha256=recovery.sha(P.with_suffix('.author.json')),exact_metadata_receipt_sha256=meta_sha,exact_recovered_source_prior_raw_archive_sha256=raw_sha,all_actual_original_wood_axes_checked=len(wood_rows),all_actual_original_native_wood_keys_checked=total,all_original_wood_key_coordinate_matches=True,all_exact_radial_replay_prior_coordinate_matches=True,actual_native_true_leaf_flower_fruit_donor_rows=donors,actual_original_source_unused_recipe_rows=unused_recipe_rows,actual_original_source_unused_fruit_variant_ids=[2,3],all_actual_original_fruit_actor_donor_assignments_exact=True,actual_original_fruit_variant_counts={k:len(v)for k,v in expected_fruit.items()},actual_native_all_organ_owner_counts=organ_counts,actual_native_all_organ_seat_key_count=seat_checks,actual_organ_source_native_max_location_error_m=maxerr,
        old_original_binary_scene_identity_not_claimed=True,complete_native_original_stock_scope_pass=True)
    (out/'actual-native-reconstructed-original-stock-receipt.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':
    sp,p,s,m,raw,rsha,out=sys.argv[sys.argv.index('--')+1:]
    root=Path(__file__).resolve().parents[2]
    main(root,sp,Path(p).resolve(),s,m,Path(raw).resolve(),rsha,Path(out).resolve())
