"""Exact source composition for bounded f1–22 Persian Silk native specimen.

This deliberately does not recover an old Blender binary or full lifecycle.
Numerical input is reproducible from saved ordinary source and exact locally
recovered archives; the old source first leaf carrier clock is replayed, not
an old native byte certificate. All active root0 old source foliage included.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import (
    load_inputs,split,candidate,faces2tris,need,sha,D,R,unit,hits,sample,
    clocks,legacy_donor,world_neighbor,pairs,at,build_epigeal_candidate,smooth)
def main(out):
    assert not out.exists()
    src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
    specp=need(R/'persian-silk-tree/specimen.json','33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67')
    ap=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
    kern=need(D.parent/'persian-jacaranda-reviewed-v4-v3/living_structural_axes.py','3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4')
    cp=need(D/'DEC28-SILK-FIRST-PINNATE-ORIGINAL-CLOCK-SOURCE-SUPPORT-v1.json','d4415c6a835b61e56a72bb1df38d074356051fed72acb4c9b0ca8659c89e482a')
    rp=need(R/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
    proof=need(D/'DEC28-SILK-FIRST-PINNATE-ACTUAL-CLOCK-NEIGHBOR-SOURCE-v2.json','8b1a4b800d53108bf1cc78ba3bb92f2d517c990aecbf389392c82a23438306fd')
    woodp=need(D/'actual-silk-young-height-wood-affine-source-v1.json','ea306030d8bfbe9541121e8e312dae9f2e636b3f5bc2dca93fd569aa9387d527')
    organp=need(D/'actual-silk-young-height-organ-affine-source-v1.json','8827773317c4e948f6b5173623865705047cc3e2e705f3666e05a2e4c05f4cbf')
    groundp=need(D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json','20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa')
    pressurep=need(D.parent/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py','1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798')
    camp=need(R/'persian-silk-tree/v3-1-fruit-binding-source/existing_axis_recipe.py','0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81')
    K={};exec(compile(kern.read_bytes(),kern.name,'exec'),K)
    collision={};cpath=need(D.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8');exec(compile(cpath.read_bytes(),cpath.name,'exec'),collision)
    A=json.loads(ap.read_bytes());spec=json.loads(specp.read_bytes());C=json.loads(cp.read_bytes())
    actors=[a for a in A['leaf_anchor_witnesses']if a['axis']==0];assert len(actors)==11
    cl=[clocks(A,K,x)for x in actors]
    assert cl[0][1].tolist()==[a['scale_xyz']for a in C['source_replayed_keyframes']]and cl[0][2].tolist()==[a['rotation_xyz_rad']for a in C['source_replayed_keyframes']]
    frames=np.array([1.,1.5,2.,2.5,3.,4.,5.,6.,8.,10.,12.,15.,22.],dtype='f4')
    W=json.loads(woodp.read_bytes());assert W['actual_pass'] and max(r['actual_active_old_wood_axes']for r in W['rows'] if r['frame']<=22)==0
    O=json.loads(organp.read_bytes());assert O['actual_pass']
    def active(clock,f):
        F,sc,rot,gates,variant=clock
        return max(at(F,sc,f))>0 and not next(v for t,v in reversed(gates)if t<=f)
    selected=[i for i,c in enumerate(cl)if any(active(c,float(f))for f in frames)]
    assert selected==list(range(5)),selected
    meshes={v:legacy_donor(src,spec,v,A['real_leaf_traits'])for v in {cl[i][4]for i in selected[1:]}}
    with np.load(rp,allow_pickle=False)as z:d=z['axis_0000_dates'];raw=z['axis_0000_rings']
    E=load_inputs();Fs,edges,_=split(E.F,len(E.V[0]));fans=[faces2tris(Fs,i)for i in (0,1)]
    def flatten(f):return np.asarray([j for q in f for j in q],dtype='i4'),np.r_[0,np.cumsum([len(q)for q in f])].astype('i4')
    F=cl[0][0];centers=np.asarray([sample(d,raw,fr).astype('f4').mean(1)for fr in F],dtype='f8')
    arrays={'sample_frames':frames,'action_frames':F.astype('f4')}
    af=[]
    for i in selected:
        a=actors[i];fc,sc,rt,gate,variant=cl[i];assert np.array_equal(fc,F)
        j=min(11,int(a['station']*12));u=a['station']*12-j;loc=((1-u)*centers[:,j]+u*centers[:,j+1]).astype('f4')
        t=f'actor_{i:04d}';arrays[t+'_location']=loc;arrays[t+'_rotation']=rt;arrays[t+'_scale']=sc;arrays[t+'_gate']=np.asarray(gate,dtype='f4')
        af.append(dict(actor=a,source_variant=variant,gate=gate))
    for variant,m in meshes.items():
        t=f'legacy_donor_{variant}';arrays[t+'_positions']=m[0].astype('f4');arrays[t+'_faces_flat'],arrays[t+'_face_offsets']=flatten(m[1])
    arrays['root_faces_flat'],arrays['root_face_offsets']=flatten(Fs)
    G=json.loads(groundp.read_bytes());basis=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');press=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');gro=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');goff=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4')
    from hashlib import sha256
    def arrh(v):return sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
    assert arrh(basis)==G['actual_original_ground_vertex_sha256']and arrh(press)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and arrh(gro)==G['actual_original_ground_corner_vertices_sha256']and arrh(goff)==G['actual_original_ground_face_offsets_sha256']
    Cg={'__name__':'exact_prior_source_definitions'};exec(compile(pressurep.read_bytes(),pressurep.name,'exec'),Cg)
    kk=np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f8')
    allf=np.arange(1.,840.01,.5);weights=Cg['eval_bezier'](kk,allf);assert arrh(weights[::2])==G['actual_old_ground_pressure_values_sha256']
    arrays.update(ground_basis=basis,ground_pressure=press,ground_faces_flat=gro,ground_face_offsets=goff,ground_pressure_samples=np.asarray([weights[int((float(f)-1)*2)]for f in frames],dtype='f4'))
    hostposes=[];firstlocal=[];firstworld=[];gvals=[];rows=[];peak=float(cl[0][1][:,1].max());t=None
    for f in frames:
        f=float(f);_,host,c,ax,g,fade,alpha=candidate(E,f,edges);plane=E.field['actual_fixed_initial_original_ground_plane_m'];hostposes.append(host.astype('f4'));gvals.append(g)
        sc=at(F,cl[0][1],f);rt=at(F,cl[0][2],f);q=min(1.,float(sc[1])/peak);row=dict(frame=f,source_root_height_m=float(host[:,2].max()-plane),source_old_active_foliage=[actors[i]['name']for i in selected if active(cl[i],f)])
        if q<=0:
            firstlocal.append(None);firstworld.append(None);rows.append(row);continue
        M=build_epigeal_candidate('first_pinnate',q);v=np.asarray(M.vertices,dtype='f8')/smooth(q);mt=np.asarray(M.triangles,dtype='i4')
        if t is None:t=mt
        else:assert np.array_equal(t,mt)
        hinge=-float(rt[0])*(1.-smooth(min(q/.30,1.)));v=v@Rotation.from_euler('x',hinge).as_matrix().T
        Q=Rotation.from_euler('xyz',rt).as_matrix();P=(v*sc)@Q.T;P[:,2]*=g
        root=M.groups[0];dr=unit(P[root[1]+19]-P[root[1]+18]);radial=unit(dr-ax*(dr@ax));radius=.00072*float(max(sc));ex=[]
        for fan in fans:
            tri=host[fan];dd=(tri-c)@ax;tri=tri[(dd.min(1)<=1e-10)&(dd.max(1)>=-1e-10)];rr=hits(tri,c,radial);assert len(rr)%2;ex.append(rr[0])
        exit=min(ex);assert exit>1.8*radius;pivot=c+radial*(exit-.72*radius);P+=pivot
        pre=pivot.copy();pre[2]=plane+(pre[2]-plane)/g
        loc=at(F,arrays['actor_0000_location'],f);delta=((pre-loc)@Q)/sc;local=v+delta
        # Verify new physical skin position through unchanged old carrier matrix
        # + common affine parent, not a baked replacement actor action.
        replay=(local*sc)@Q.T+loc;replay[:,2]=plane+(replay[:,2]-plane)*g
        assert np.max(np.abs(replay-P))<1e-10
        firstlocal.append(local.astype('f4'));firstworld.append(P.astype('f4'));checks=[]
        for i in selected[1:]:
            p=world_neighbor(actors[i],cl[i],meshes[cl[i][4]],raw,d,f,g,plane)
            if p is None:continue
            for k in (0,1):
                m=meshes[cl[i][4]];ft=faces2tris(m[1],k);n,h=pairs(P[t],p[ft],collision)
                checks.append(dict(actor=actors[i]['name'],fan=k,narrow_pairs=n,contact_pairs=len(h)))
        row.update(source_first_pinnate_clock_q=q,source_first_local_skin_shift_m=delta.tolist(),source_replay_world_error_m=float(np.max(np.abs(replay-P))),companion_leaf_contacts=checks)
        rows.append(row)
    assert t is not None
    held=[r for r in rows if any(c['contact_pairs']for c in r.get('companion_leaf_contacts',[]))]
    assert not held,held
    first=next(x for x in firstlocal if x is not None);firstlocal=[first.copy()if x is None else x for x in firstlocal]
    # f1 original carrier is exactly zero-scale; all local donor points
    # collapse to its actual source carrier location, no visible foliage.
    for i,x in enumerate(firstworld):
        if x is None:
            loc=at(F,arrays['actor_0000_location'],float(frames[i]));g=gvals[i];loc[2]=plane+(loc[2]-plane)*g;firstworld[i]=np.repeat(loc[None],len(first),axis=0).astype('f4')
    arrays.update(root_world_positions=np.asarray(hostposes,dtype='f4'),growth_samples=np.asarray(gvals,dtype='f4'),first_local_positions=np.asarray(firstlocal,dtype='f4'),first_world_positions=np.asarray(firstworld,dtype='f4'),first_triangles=t)
    out.mkdir();payload=out/'early-specimen-native-source-input.npz';np.savez_compressed(payload,**arrays)
    rec=dict(scope='Bounded genuine early specimen only, f1–22 selected source poses. No full lifecycle, old native/matched camera byte identity, app integration, cotyledon identity or final optics. Historical actual nonroot old wood zero throughout window; all source-active root0 old foliage included. Original first leaf action keys retained, source corrected local skin shape with common affine parent. Ground source geometry and pressure exact. Original old camera source recipe and source V4 camera stats to be checked in native author. Legacy neighbor source geometry adapter is not native byte proof.',source_inputs={str(x.relative_to(R)):sha(x)for x in(src,specp,ap,kern,cp,rp,proof,woodp,organp,groundp,pressurep,camp,cpath)},array_archive_sha256=sha(payload),array_archive_bytes=payload.stat().st_size,source_arrays={k:dict(shape=list(v.shape),sha256=arrh(v))for k,v in arrays.items()},frames=frames.tolist(),source_active_root0_actor_count=len(selected),actual_root0_actors=af,old_nonroot_wood_active_through_f22=0,original_camera_name=A['full_profile_camera'],original_camera_source_key_rows=A['life_camera_rows'],fixed_ground_plane_m=plane,source_companion_leaf_sample_contact_pass=not held,rows=rows)
    q=out/'early-specimen-source-composition-receipt.json';q.write_text(json.dumps(rec,indent=2)+'\n');print(sha(q),sha(payload),payload.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
