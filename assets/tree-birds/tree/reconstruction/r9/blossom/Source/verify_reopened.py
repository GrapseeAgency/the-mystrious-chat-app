"""Fresh-file verification of the native Yoshino R9 shape, crop and optional perch."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_crown as crown
import grow_habitat as habitat
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(args):
    file=Path(bpy.data.filepath)
    got=digest(file)
    if got!=args.expected_sha256:raise ValueError('reopened bytes do not match expected master')
    scene=bpy.context.scene
    receipt=json.loads(args.crown_receipt.read_text())
    assert crown.BASE.get(receipt['parent_master'])==receipt['parent_sha256']
    assert receipt['original_wood_mesh_objects']==1503
    original_r8_group=bpy.data.node_groups['Yoshino | r8 recreated corymb wind']
    originals=bpy.data.collections['C | Pedicel and flower templates']
    assert len(originals.objects)==21
    for o in originals.objects:
        assert any(m.type=='NODES' and m.node_group==original_r8_group for m in o.modifiers)
    objects,wood,parts=crown.scope(scene)
    assert len(objects)==receipt['architecture_participants']
    target={o.name for o in objects}
    authored={o.name for o in scene.objects if o.modifiers.get(crown.GROUP)}
    assert authored==target,(len(authored),len(target))
    for o in objects:
        m=o.modifiers[crown.GROUP]
        assert m.type=='NODES' and m.node_group.name==crown.GROUP and m.show_render and m.show_viewport

    # Re-evaluate the preserved source object families and all organ instance IDs
    # for independent verifiability of the stored crown receipt.
    measurements=[]
    for row in receipt['native_geometry_readback']:
        f=row['frame']
        pose=crown.sample(scene,objects,wood|parts[crown.CROWN],f)
        count=sum(rec[0] for rec in pose['meshes'].values())
        width=np.ptp(np.asarray(pose['wood']),axis=0)
        err=float(np.max(np.abs(width-np.asarray(row['changed_wood_span_xyz_m']))))
        assert count==row['original_vertex_count'] and err<=1.2e-5,(f,count,err)
        assert len(pose['origins'])==row['original_organ_instances'],f
        assert pose['lens'][0]==row['matched_camera'],f
        measurements.append(dict(frame=f,wood_span_m=list(width),actual_instances=len(pose['origins']),
                                 native_mesh_vertex_count=count,max_span_difference_m=err))
        del pose
        print('YOSHINO_REOPEN_FRAME_OK',f,flush=True)

    habitat_samples=[]
    if args.habitat_receipt:
        h=json.loads(args.habitat_receipt.read_text())
        assert h['new_woody_mesh']==habitat.NAME
        twig=bpy.data.objects[habitat.NAME]
        host=bpy.data.objects[h['original_wood_host']]
        assert twig['native_parent']==host.name and host.name in bpy.data.collections[crown.WOODY].objects
        assert twig.modifiers[habitat.GROUP].node_group.name==habitat.GROUP
        ring,n=h['native_ring_indices'],h['native_ring_outward_vertex']
        for v in h['root_and_growth']:
            frame=v['frame'];dg=habitat.at(scene,frame)
            if not v['visible']:
                assert twig.hide_render and twig.hide_viewport,(frame,'young twig changed')
                habitat_samples.append(dict(frame=frame,visible=False));continue
            assert not twig.hide_render and not twig.hide_viewport
            C,S,R,U=habitat.current_parent(host,ring,n,dg)
            p=habitat.get_points(twig.evaluated_get(dg).data)
            assert len(p)==habitat.NS*habitat.NR
            root=p[:habitat.NR].mean(0)
            residual=float(np.linalg.norm(root-(C+.67*(S-C))))
            assert residual<3.e-6,(frame,residual)
            b=BVHTree.FromObject(host,dg,deform=True)
            hit,normal,_,_=b.ray_cast(Vector(S+U*.025),Vector(-U),.055)
            assert hit is not None and normal is not None,(frame,'lost native bark root')
            inner=float((np.asarray(hit)-root)@U)
            assert .001<inner<.030 and float(np.asarray(normal)@U)>.40,(frame,inner)
            assert abs(inner-v['measured_inset_below_parent_bark_m'])<2.e-5,(frame,inner)
            habitat_samples.append(dict(frame=frame,visible=True,physical_inset_m=inner,root_error_m=residual))
    if args.perch_fit:
        p=json.loads(args.perch_fit.read_text())['adult_mount']
        b=json.loads(args.bird_receipt.read_text())
        assert p and p['wood_object']==b['perch'] and p['window']==b['perch_frames']
        if p['wood_object']==habitat.NAME:assert habitat_samples,'missing physical twig reopen proof'
        col=bpy.data.collections['Yoshino R9 | Verified mature woodland perch']
        mount,=[o for o in col.objects if o.type=='EMPTY' and o.get('native_branch')]
        rig,=[o for o in col.objects if o.type=='ARMATURE']
        bird_mesh=[o for o in col.objects if o.type=='MESH' and o.data.shape_keys]
        assert len(rig.data.bones)==b['native_rig_bones'] and bird_mesh
        assert mount['source_asset_sha256']==b['asset_sha256']
        assert any(not t.mute and 'authentic perch idle' in t.name
                   for t in rig.animation_data.nla_tracks)
        start,end=p['window']; all_tracks=[]
        for frame in (1,928,start,start+(end-start)//2,end,end+1):
            expected=start<=frame<=end
            scene.frame_set(frame);bpy.context.view_layer.update()
            assert all(o.hide_render is not expected for o in bird_mesh),(frame,expected)
            if not expected: continue
            row=p['sampled_frames'][frame-start]
            dg=bpy.context.evaluated_depsgraph_get()
            rt=mount.evaluated_get(dg);r=rig.evaluated_get(dg)
            seat=np.asarray(row['location']);t=np.asarray(row['basis_columns'][0])
            gap=float(np.linalg.norm(np.asarray(rt.matrix_world.translation)-seat))
            assert gap<=1.0e-6,(frame,gap)
            spacing=.018773965003002543
            p0,p1=seat-t*spacing*.5,seat+t*spacing*.5
            a0,a1=[np.asarray(r.matrix_world@r.pose.bones[n].head) for n in ('Foot.L','Foot.R')]
            err=min(max(np.linalg.norm(a0-p0),np.linalg.norm(a1-p1)),
                    max(np.linalg.norm(a1-p0),np.linalg.norm(a0-p1)))
            assert err<.003 and abs(np.linalg.norm(a0-a1)-spacing)<.001,(frame,err)
            all_tracks.append(dict(frame=frame,root_delta_m=gap,max_actual_foot_seat_delta_m=float(err)))
        bird=dict(native_real_bird=True,independent_pose_checks=all_tracks,exact_art=b['asset_sha256'],track=b['perch_frames'])
    else:
        bird=dict(native_real_bird=False,reason='This verification is crown only, not a complete bird delivery.')
    output=dict(master=file.name,exact_master_sha256=got,reopened=True,original_r9_recovered=False,
                original_r8_parent_sha256=receipt['parent_sha256'],original_wood_count=len(wood),
                architecture_samples=measurements,actual_habitat=habitat_samples,actual_bird=bird,native_visual_render_verified=False)
    with args.report.open('x') as f:
        json.dump(output,f,indent=2,allow_nan=False);f.write('\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--expected-sha256',required=True)
    p.add_argument('--crown-receipt',required=True,type=Path)
    p.add_argument('--habitat-receipt',type=Path)
    p.add_argument('--perch-fit',type=Path)
    p.add_argument('--bird-receipt',type=Path)
    p.add_argument('--report',required=True,type=Path)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if bool(args.perch_fit)!=bool(args.bird_receipt):p.error('bird verification needs both receipts')
    verify(args)
