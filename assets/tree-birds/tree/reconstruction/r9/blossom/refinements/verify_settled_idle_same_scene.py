"""Yoshino R9 refinement study: a settled look and blink from the already authored idle.

The existing R9 fixtures retain the editable masters. This source-only rehearsal
uses an exact real GLB clip, not newly generated bird motion. Only the bird's
existing action clocks are retimed; trial does not save a Blender master.
"""
import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

GLB_SHA='4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08'
R9_MASTERS={
    'Yoshino-R9-Studio-Rebuilt.blend':'b8ee1d0b313a1464782108d3d0900dc16a09b67219842f8ba9ce43c6b0b6e25f',
    'Yoshino-R9-Profile-Rebuilt.blend':'06986040c73eb12faf343091e0fcce57f008abdf895978daa0e774b5d416773e',
}
COLLECTION='Yoshino R9 | Verified mature woodland perch'
WINDOW=(1374,1397)
SOURCE_SECONDS=(1.03,1.90)

def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def scalar_slerp(a,b,t):
    d=sum(x*y for x,y in zip(a,b,strict=True))
    if d<0.: b=tuple(-v for v in b);d=-d
    d=min(1.,d)
    if d>1.-1e-6:
        q=tuple(x+(y-x)*t for x,y in zip(a,b,strict=True))
    else:
        u=math.acos(d);s=math.sin(u)
        q=tuple((math.sin((1-t)*u)*x+math.sin(t*u)*y)/s for x,y in zip(a,b,strict=True))
    n=math.sqrt(sum(x*x for x in q))
    return tuple(x/n for x in q)

def angular(a,b):
    norm=lambda q:math.sqrt(sum(v*v for v in q))
    d=abs(sum(x*y for x,y in zip(a,b,strict=True)))/(norm(a)*norm(b))
    return math.degrees(2*math.acos(min(1.,d)))

def accessor(doc,blob,i):
    x=doc['accessors'][i];v=doc['bufferViews'][x['bufferView']]
    assert x['componentType']==5126 and 'sparse' not in x and v['buffer']==0
    n={'SCALAR':1,'VEC3':3,'VEC4':4}[x['type']]
    delta=x.get('byteOffset',0)+v.get('byteOffset',0)
    stride=v.get('byteStride',n*4)
    assert x['count']>0 and delta+stride*(x['count']-1)+4*n<=len(blob)
    return [struct.unpack_from('<'+'f'*n,blob,delta+j*stride) for j in range(x['count'])]

def decode(p):
    raw=Path(p).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==GLB_SHA
    magic,version,length=struct.unpack_from('<III',raw)
    assert magic==0x46546c67 and version==2 and length==len(raw)
    sz,kind=struct.unpack_from('<II',raw,12);assert kind==0x4e4f534a
    doc=json.loads(raw[20:20+sz]);size,kind=struct.unpack_from('<II',raw,20+sz)
    blob=raw[28+sz:28+sz+size];assert len(blob)==size and kind==0x004e4942
    act=next(a for a in doc['animations'] if a['name']=='perch_idle')
    channels={}
    for c in act['channels']:
        n=doc['nodes'][c['target']['node']]
        s=act['samplers'][c['sampler']]
        assert s.get('interpolation','LINEAR')=='LINEAR'
        times=[x[0] for x in accessor(doc,blob,s['input'])]
        vals=accessor(doc,blob,s['output'])
        key=(n['name'],c['target']['path'])
        if key[1]=='weights':
            names=doc['meshes'][n['mesh']]['extras']['targetNames']
            assert len(vals)==len(times)*len(names)
            vals=[tuple(v[0] for v in vals[j:j+len(names)]) for j in range(0,len(vals),len(names))]
        channels[key]=(times,vals)
    parents={c:n['name'] for n in doc['nodes'] for c in n.get('children',[])}
    for index,n in enumerate(doc['nodes']):
        if n['name'] in ('Foot.L','Foot.R'):
            assert parents[index]=='Mount'
    assert set(channels)=={('Torso','rotation'),('Torso','translation'),('Head','rotation'),
                          ('Tail','rotation'),('TailTip','rotation'),('EditableBird','weights')}
    return channels,names

def sampled(times,values,t,is_rotation=False):
    assert times[0]<=t<=times[-1]
    k=min(len(times)-2,max(0,bisect.bisect_right(times,t)-1))
    f=(t-times[k])/(times[k+1]-times[k])
    if is_rotation:return scalar_slerp(values[k],values[k+1],f)
    return tuple(a+(b-a)*f for a,b in zip(values[k],values[k+1],strict=True))

def art_probe(p,fps=24.):
    channels,names=decode(p)
    head=channels[('Head','rotation')]
    w=channels[('EditableBird','weights')]
    zero=head[1][0]
    n=WINDOW[1]-WINDOW[0]+1
    old=[i/fps for i in range(n)]
    new=[SOURCE_SECONDS[0]+(SOURCE_SECONDS[1]-SOURCE_SECONDS[0])*i/(n-1) for i in range(n)]
    both=[names.index(x) for x in ('blink.L','blink.R')]
    pad=[names.index(x) for x in ('toes_open.L','toes_open.R','grip_narrow','grip_wide','wing_spread.L','wing_spread.R','call')]
    for c in w[1]:
        assert all(abs(c[i])<1e-10 for i in pad)
    h_old=[angular(zero,sampled(*head,t,True)) for t in old]
    h_new=[angular(zero,sampled(*head,t,True)) for t in new]
    sampled_blinks=[[sampled(*w,t)[i] for t in new] for i in both]
    blink=[max(row) for row in sampled_blinks]
    head_witness=WINDOW[0]+max(range(n),key=h_new.__getitem__)
    blink_witness=[WINDOW[0]+max(range(n),key=row.__getitem__) for row in sampled_blinks]
    old_blink=[max(sampled(*w,t)[i] for t in old) for i in both]
    t_rate=(SOURCE_SECONDS[1]-SOURCE_SECONDS[0])*fps/(n-1)
    assert .86<t_rate<1.20,(fps,t_rate)
    assert min(blink)>.9 and max(old_blink)<.05 and h_new[-1]<.3 and max(h_new)>12.,(blink,old_blink,h_new[-1])
    return dict(glb_sha256=GLB_SHA,visible_frames=list(WINDOW),source_seconds=list(SOURCE_SECONDS),
                tested_fps=fps,rate_relative_to_authored=t_rate,head_old_final_deg=h_old[-1],
                head_new_final_deg=h_new[-1],head_new_max_deg=max(h_new),old_blink_peaks=old_blink,
                new_blink_peaks=blink,editorial_witness_frames=sorted({head_witness,*blink_witness}),
                source_has_no_foot_bone_tracks_and_zero_toe_wing_call_weights=True,
                proven_native_blender=False)

def bpy_trial(args):
    import bpy
    from mathutils.bvhtree import BVHTree
    p=Path(bpy.data.filepath)
    h=digest(p);assert R9_MASTERS.get(p.name)==h,(p.name,h)
    window=bpy.context.window
    assert window is not None,'An actual Blender scene-editing context is required'
    native=window.scene
    initial=(native.frame_current,native.frame_subframe)
    plan=art_probe(args.asset,native.render.fps/native.render.fps_base)
    coll=bpy.data.collections[COLLECTION]
    rig,=[o for o in coll.objects if o.type=='ARMATURE']
    mount,=[o for o in coll.objects if o.type=='EMPTY' and o.get('native_branch')]
    assert mount['source_asset_sha256']==GLB_SHA and mount['verified_window']=='1374-1397'
    assert {'Head','Foot.L','Foot.R','Mount'}<=set(rig.data.bones.keys())
    meshes=[o for o in coll.objects if o.type=='MESH' and o.data.shape_keys]
    assert meshes
    leaf=list({o.data.shape_keys for o in meshes})
    twig=bpy.data.objects[mount['native_branch']]
    host=bpy.data.objects[twig['native_parent']]
    assert twig.modifiers.get('Yoshino R9 | Native bark attachment')
    wood=bpy.data.collections['01 Woody organs']
    assert len(wood.objects)==1503 and host.name in wood.objects
    assert all(o.parent is None or o.parent in list(coll.objects) for o in coll.objects)
    start,end=WINDOW
    controls=(1,928,start-1,end+1,1567,1625)
    frames=list(range(start,end+1))+list(controls)
    witness=sorted({928,start,end,end+1,*plan['editorial_witness_frames']})
    assert len(witness)>=5
    layer=bpy.context.view_layer
    assert layer in list(native.view_layers) and len(native.view_layers)==1
    children=list(layer.layer_collection.children)
    bird_layer,=[child for child in children if child.collection==coll]
    assert not bird_layer.exclude and not native.collection.objects
    original_exclusion={child.collection.name:bool(child.exclude) for child in children}
    assert len(original_exclusion)==len(children)
    current_mode=True

    def active(full):
        # No second Scene: keep the exact frame clock, visibility curves, view layer,
        # action owner and driver dependency graph. Only mask unrelated collections
        # in memory during the fine-grained bird-only comparison.
        nonlocal current_mode
        assert window.scene==native and bpy.context.scene==native and bpy.context.view_layer==layer
        if current_mode==full:return
        for child in children:
            child.exclude=original_exclusion[child.collection.name] if full else child!=bird_layer
        layer.update()
        current_mode=full

    def native_mesh(obj,dg):
        ev=obj.evaluated_get(dg)
        m=ev.to_mesh()
        try:
            coords=tuple(tuple(ev.matrix_world@v.co) for v in m.vertices)
        finally:ev.to_mesh_clear()
        return coords

    def snapshot(f,full):
        active(full)
        native.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        assert deps.scene_eval.original==native and abs(deps.scene_eval.frame_current_final-f)<1.e-6,(f,full)
        rig_now=rig.evaluated_get(deps); m=mount.evaluated_get(deps)
        foot=[rig_now.matrix_world@rig_now.pose.bones[n].head for n in ('Foot.L','Foot.R')]
        lids=[max(float(o.evaluated_get(deps).data.shape_keys.key_blocks[n].value) for o in meshes)
              for n in ('blink.L','blink.R')]
        visible=all(not o.evaluated_get(deps).hide_render and not o.evaluated_get(deps).hide_viewport for o in meshes)
        out=dict(frame=f,visible=visible,foot=foot,origin=[tuple(q) for q in m.matrix_world],lids=lids,
                 grip=(float(m['grip_narrow']),float(m['grip_wide'])),
                 head=rig_now.pose.bones['Head'].matrix_basis.to_quaternion())
        if full:
            out['twig_visible']=not twig.hide_render and not twig.hide_viewport
            if visible:
                assert out['twig_visible']
                out['host_geometry']=native_mesh(host,deps)
                out['twig_geometry']=native_mesh(twig,deps)
                assert out['host_geometry'] and out['twig_geometry']
                bark=BVHTree.FromObject(twig,deps,deform=True)
                q=twig.evaluated_get(deps).matrix_world
                local=q.inverted()
                gaps=[]
                for foot_pos in foot:
                    pos,_,_,_=bark.find_nearest(local@foot_pos)
                    assert pos is not None,f
                    gaps.append((q@pos-foot_pos).length)
                assert max(gaps)<.005,(f,'actual native foot-to-twig distance',gaps)
                out['bark_gaps']=gaps
        return out

    def log(stage):
        print('YOSHINO_IDLE_TIER: '+stage,flush=True)

    def delta(a,b):
        return max((x-y).length for x,y in zip(a['foot'],b['foot'],strict=True))

    def compatible(a,b):
        assert a['visible']==b['visible'],(a['frame'],'visibility differs',a['visible'],b['visible'])
        assert a['origin']==b['origin'],(a['frame'],'actual evaluated mount matrices differ',a['origin'],b['origin'])
        assert a['grip']==b['grip'],(a['frame'],'actual evaluated grip differs',a['grip'],b['grip'])
        if a['visible']:
            assert delta(a,b)<2.e-6 and max(abs(x-y) for x,y in zip(a['lids'],b['lids']))<2.e-5,a['frame']
            assert angular(a['head'],b['head'])<.05,a['frame']

    log('load verified; original full-scene samples')
    full_old={f:snapshot(f,True) for f in witness}
    log('isolated original rig baseline')
    old={f:snapshot(f,False) for f in frames}
    for f in witness:compatible(full_old[f],old[f])
    log('retime exact existing action clocks')
    for owner in [rig,*leaf]:
        ts=[tr for tr in owner.animation_data.nla_tracks if not tr.mute]
        track,=ts;assert 'authentic perch idle' in track.name
        strip,=track.strips
        assert not strip.use_animated_time and not any(fc.data_path=='strip_time' for fc in strip.fcurves)
        a,b=float(strip.action_frame_start),float(strip.action_frame_end)
        ratio=(b-a)/5.6
        assert ratio>15.
        keep=(strip.action,strip.frame_start,strip.frame_end,strip.action_frame_start,strip.action_frame_end,
              strip.blend_type,strip.extrapolation,strip.influence)
        strip.use_animated_time=True
        strip.use_animated_time_cyclic=False
        for f,t in ((start,SOURCE_SECONDS[0]),(end,SOURCE_SECONDS[1])):
            strip.strip_time=a+ratio*t
            assert strip.keyframe_insert(data_path='strip_time',frame=f),(owner.name,f)
        curve,=[fc for fc in strip.fcurves if fc.data_path=='strip_time']
        assert len(curve.keyframe_points)==2
        for key in curve.keyframe_points:key.interpolation='LINEAR'
        curve.update()
        assert keep==(strip.action,strip.frame_start,strip.frame_end,strip.action_frame_start,strip.action_frame_end,
                      strip.blend_type,strip.extrapolation,strip.influence),owner.name
    log('isolated edited rig across every authored frame')
    new={f:snapshot(f,False) for f in frames}
    mx=0.
    for f in frames:
        a,b=old[f],new[f]
        assert a['origin']==b['origin'] and a['grip']==b['grip'] and a['visible']==b['visible']==(start<=f<=end),f
        mx=max(mx,delta(a,b))
    assert mx<2.e-6,('Original foot drift',mx)
    new_end=angular(old[start]['head'],new[end]['head'])
    full_blinks=[max(new[f]['lids'][i] for f in range(start,end+1)) for i in (0,1)]
    assert new_end<1.5 and min(full_blinks)>.80,(new_end,full_blinks)
    log('full-scene measured witness, including live bark')
    full_new={f:snapshot(f,True) for f in witness}
    contacts=[]
    for f in witness:
        a,b=full_old[f],full_new[f]
        compatible(a,old[f])
        compatible(b,new[f])
        assert a['visible']==b['visible']==(start<=f<=end) and a['twig_visible']==b['twig_visible'],f
        assert a['origin']==b['origin'] and a['grip']==b['grip'],f
        if b['visible']:
            assert a['host_geometry']==b['host_geometry'] and a['twig_geometry']==b['twig_geometry'],f
            assert delta(a,b)<2.e-6,f
            assert max(abs(x-y) for x,y in zip(a['bark_gaps'],b['bark_gaps'],strict=True))<2.e-6,f
            contacts.append(dict(frame=f,both_measured_native_foot_to_twig_m=b['bark_gaps']))
    assert len(contacts)>=3
    active(True)
    assert {child.collection.name:bool(child.exclude) for child in children}==original_exclusion
    native.frame_set(initial[0],subframe=initial[1])
    assert digest(p)==h,'Published input bytes changed'
    return dict(**{k:v for k,v in plan.items() if k!='proven_native_blender'},r9_input_sha256=h,
                exact_existing_isolated_bird_pose_frames=frames,maximum_isolated_actual_foot_drift_m=mx,
                full_r9_scene_visibility_frames=witness,
                full_r9_scene_true_contact_and_inherited_root_witness=contacts,
                final_native_head_from_rest_deg=new_end,actual_blink_peaks=full_blinks,
                proven_native_blender=True,master_saved=False)

def main(args):
    result=bpy_trial(args) if args.native_trial else art_probe(args.asset,args.fps)
    out=json.dumps(result,indent=2,allow_nan=False)+'\n'
    if args.report:
        with args.report.open('x') as p:p.write(out)
    else:print(out,end='')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--asset',required=True,type=Path)
    cli.add_argument('--fps',default=24.,type=float)
    cli.add_argument('--native-trial',action='store_true')
    cli.add_argument('--report',type=Path)
    raw=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    main(cli.parse_args(raw))
