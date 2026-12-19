"""Mount the original ordinary Avifauna rig on a certified adult Yoshino twig.

Input is the exact current crown master and its two-foot survey receipt. Only the
measured native window shows the bird; no arrival, account, or app behavior.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ASSET_SHA='4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08'
ART_SHA='f722a07e560954a1f63dba0e29c2d4145a1507cff75997b63a57ff2f8c4c614a'
GROUP='Yoshino R9 | A Crown Open to the Sky'
COLL='Yoshino R9 | Verified mature woodland perch'

def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def activate_idle(owner, start):
    """Keep only actual imported idle; preserve Blender 4.3 action slots."""
    ad=getattr(owner,'animation_data',None)
    if ad is None: raise ValueError('Authored perch_idle is absent on '+owner.name)
    found=[(t,s) for t in ad.nla_tracks for s in t.strips if s.action
           and 'perch_idle' in (t.name+' '+s.name+' '+s.action.name).lower()]
    assert len(found)==1,(owner.name,'idle track count',len(found))
    _,original=found[0]
    action,b,e=original.action,original.action_frame_start,original.action_frame_end
    slot=getattr(original,'action_slot',None)
    ad.action=None
    for tr in ad.nla_tracks: tr.mute=True
    t=ad.nla_tracks.new();t.name='Yoshino mature clearing | authentic perch idle'
    s=t.strips.new('Native perched idle',start,action)
    if slot is not None:s.action_slot=slot
    s.action_frame_start=b; s.action_frame_end=e
    s.blend_type='REPLACE';s.extrapolation='NOTHING';s.influence=1.
    return float(e-b)

def grip_driver(keys,mount,key):
    block=keys.key_blocks.get(key)
    assert block is not None,key
    d=block.driver_add('value').driver; d.type='AVERAGE'
    v=d.variables.new();v.name='grip';v.type='SINGLE_PROP'
    v.targets[0].id=mount;v.targets[0].data_path='["'+key+'"]'

def author(args):
    scene=bpy.context.scene
    f0,s0=scene.frame_current,scene.frame_subframe
    assert GROUP in bpy.data.node_groups and COLL not in bpy.data.collections
    source=Path(bpy.data.filepath)
    fit=json.loads(args.perch_receipt.read_text())
    assert fit['hashed_input']==sha(source)
    cert=fit['adult_mount']
    if not cert: raise RuntimeError('No suitable actual adult support; no bird mounted')
    art=json.loads(args.art.read_text())
    assert sha(args.art)==ART_SHA and sha(args.asset)==ASSET_SHA
    assert art['assetId']==fit['art']=='anuxeve.avifauna.ordinary.v1'
    live_wood=bpy.data.collections['01 Woody organs'].objects
    if cert['wood_object'] not in live_wood:
        assert cert['wood_object']=='Yoshino R9 | Living outer lateral'
        twig=bpy.data.objects[cert['wood_object']]
        host=cert.get('verified_original_wood_host')
        assert host in live_wood and twig['native_parent']==host
        assert twig.modifiers.get('Yoshino R9 | Native bark attachment')
    rows=cert['sampled_frames'];start,end=cert['window']
    assert start>=1374 and [r['frame'] for r in rows]==list(range(start,end+1))
    assert len(rows)>=20 and len(rows)<=80
    ids={o.as_pointer() for o in bpy.data.objects}
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(args.asset.resolve()),import_pack_images=True)
    birds=[o for o in bpy.data.objects if o.as_pointer() not in ids]
    rig,=[o for o in birds if o.type=='ARMATURE']
    assert {'Mount','Foot.L','Foot.R','Head'}<=set(rig.data.bones.keys())
    assert not any(o.type in {'CAMERA','LIGHT'} for o in birds)
    meshes=[o for o in birds if o.type=='MESH' and o.data.shape_keys]; assert meshes
    coll=bpy.data.collections.new(COLL);scene.collection.children.link(coll)
    mount=bpy.data.objects.new('Ordinary chaffinch | verified Yoshino branch seat',None)
    coll.objects.link(mount); mount.rotation_mode='QUATERNION'
    mount['native_branch']=cert['wood_object']; mount['source_asset_sha256']=ASSET_SHA
    mount['verified_window']=f'{start}-{end}'; mount['grip_narrow']=0.;mount['grip_wide']=0.
    original_roots=[o for o in birds if o.parent not in birds]
    for o in birds:
        for old in list(o.users_collection): old.objects.unlink(o)
        coll.objects.link(o)
    for o in original_roots:
        base=o.matrix_world.copy()
        o.parent=mount;o.matrix_world=base
    assert activate_idle(rig,start)>=end-start
    for o in meshes:
        keys=o.data.shape_keys
        assert activate_idle(keys,start)>=end-start
        grip_driver(keys,mount,'grip_narrow');grip_driver(keys,mount,'grip_wide')
    band=art['gripRadiusM'];lo,nom,hi=band['min'],band['nominal'],band['max']
    previous=None
    for row in rows:
        f=row['frame'];radius=row['bark_r_m']
        assert lo<radius<hi and abs(row['foot_radii_m'][0]-row['foot_radii_m'][1])<=.00022
        m=Matrix(row['basis_columns']).transposed()
        assert abs(m.determinant()-1.)<3.e-5
        q=m.to_quaternion()
        if previous is not None and previous.dot(q)<0.:q.negate()
        previous=q.copy()
        mount.location=row['location'];mount.rotation_quaternion=q
        mount['grip_narrow']=max(0.,(nom-radius)/(nom-lo))
        mount['grip_wide']=max(0.,(radius-nom)/(hi-nom))
        for key in ('location','rotation_quaternion','["grip_narrow"]','["grip_wide"]'):
            mount.keyframe_insert(key,frame=f)
    for curve in mount.animation_data.action.fcurves:
        for key in curve.keyframe_points:key.interpolation='LINEAR'
    for o in meshes:
        for f,v in ((1,True),(start-1,True),(start,False),(end,False),(end+1,True)):
            o.hide_render=o.hide_viewport=v
            o.keyframe_insert('hide_render',frame=f);o.keyframe_insert('hide_viewport',frame=f)
        for curve in o.animation_data.action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT'
    error=0.
    for f,visible in [(1,False),(928,False)]+[(r['frame'],True) for r in rows]+[(end+1,False)]:
        scene.frame_set(f);bpy.context.view_layer.update()
        assert all(o.hide_render is not visible for o in meshes),(f,visible)
        if not visible:continue
        row=rows[f-start];dg=bpy.context.evaluated_depsgraph_get()
        target=np.asarray(row['location'])
        rt=mount.evaluated_get(dg);r=rig.evaluated_get(dg)
        mount_error=np.linalg.norm(np.asarray(rt.matrix_world.translation)-target)
        assert mount_error<1.0e-6,(f,mount_error)
        feet=[np.asarray(r.matrix_world@r.pose.bones[n].head) for n in ('Foot.L','Foot.R')]
        t=np.asarray(row['basis_columns'][0]);spacing=art['footSpacingM']
        a,b=target-t*spacing*.5,target+t*spacing*.5
        gap=min(max(np.linalg.norm(feet[0]-a),np.linalg.norm(feet[1]-b)),
                max(np.linalg.norm(feet[1]-a),np.linalg.norm(feet[0]-b)))
        pad_dist=float(np.linalg.norm(feet[0]-feet[1]))
        assert abs(pad_dist-spacing)<.001 and gap<.003,(f,pad_dist,gap)
        error=max(error,float(gap))
    scene.frame_set(f0,subframe=s0)
    report=dict(art_id=art['assetId'],source_sha256=fit['hashed_input'],asset_sha256=ASSET_SHA,
                art_body_length_m=art['artBodyLengthM'],perch=cert['wood_object'],perch_frames=[start,end],
                certified_rig_frames=len(rows),maximum_actual_foot_to_seat_offset_m=error,
                estimated_shared_bark_radius_m=[min(r['bark_r_m'] for r in rows),max(r['bark_r_m'] for r in rows)],
                native_rig_bones=len(rig.data.bones),mature_perch=True,
                proof_scope='Native adult perch with actual authored idle only; no app, flight, account data, or original-R9 recovery claimed.')
    if args.write:
        out=args.write.resolve()
        assert out.suffix=='.blend' and out!=source.resolve() and not out.exists()
        bpy.context.preferences.filepaths.save_version=0
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
        report.update(generated=out.name,generated_sha256=sha(out),generated_bytes=out.stat().st_size)
    with args.report.open('x') as outfile:
        json.dump(report,outfile,indent=2); outfile.write('\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--perch-receipt',required=True,type=Path)
    p.add_argument('--art',required=True,type=Path)
    p.add_argument('--asset',required=True,type=Path)
    p.add_argument('--report',required=True,type=Path)
    p.add_argument('--write',type=Path)
    author(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
