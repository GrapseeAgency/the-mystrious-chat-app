"""A Crown Open to the Sky: in-place native architecture pass over released R8.

Use the exact GitHub Studio or Profile master. This is a new reconstruction, not
the historical R9 binary. No external geometry, app paths, or seasons are added.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np

BASE = {
    'Yoshino-R8-Studio-Rebuilt.blend': 'e812eea6be39f95966aa816657cd7338c1ce2012ffdab44314086a10fa13e5e5',
    'Yoshino-R8-Profile-Rebuilt.blend': '128d29313a067451a4b779ed9c8ecbf298f10c5a92f23a092a31bb3d7281627c',
}
GROUP = 'Yoshino R9 | A Crown Open to the Sky'
WOODY = '01 Woody organs'
CROWN = '06 | Sweeping lateral fans'
BARK = {'Living Forks | exact branch seats and wind', '14 | Where the branches were'}
SCOPE = frozenset({WOODY, CROWN} | BARK | {
    '02 | Nursery leaves', '03 | Last-order spurs', '04 | Flowers and leaves', '05 | Windfall',
    '07 | New umbel and leaf stations', '10 | Transient nurse branches',
    '11 | Spurs in the young crown', '12 | First leaves on reaching boughs',
    '13 | Shoots across two summers',
})
FRAMES = (1, 611, 928, 1180, 1374, 1430, 1567, 1625, 1807)
EARLY = {1, 611, 928}
ADULT = {1374, 1430, 1567, 1625, 1807}
# Original radii are asymmetric. Do not replace the original axes with a circle.
AGE = (928., 1365.)
RADIUS = (.44, 2.05)
FOOT = (1.25, 3.65)
HAUNCH = (5.35, 7.55)
SHOULDER = (6.20, 8.08)
SX, SY, DROP = (.335, .30, .86)

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def smooth(p, a, b):
    q=np.clip((p-a)/(b-a),0.,1.)
    return q*q*q*(q*(q*6.-15.)+10.)

def field(p, f):
    x,y,z=p.T
    outer=smooth(np.hypot(x,y),*RADIUS)*smooth(f,*AGE)
    lower=smooth(z,*FOOT)
    # A restrained upper lateral spread keeps the leading body and only drops outer shoulders.
    spread=outer*lower*(1.-smooth(z,*SHOULDER))
    down=outer*lower*(1.-smooth(z,*HAUNCH))
    return np.column_stack((SX*x*spread,SY*y*spread,-DROP*down))

class Nodes:
    def __init__(self,g): self.g=g
    def new(self,typ,label,x,y):
        n=self.g.nodes.new(typ); n.label=label; n.location=(x,y); return n
    def feed(self,a,b):
        if isinstance(a,bpy.types.NodeSocket): self.g.links.new(a,b)
        else: b.default_value=a
    def math(self,op,a,b,label,x,y):
        n=self.new('ShaderNodeMath',label,x,y); n.operation=op
        self.feed(a,n.inputs[0]); self.feed(b,n.inputs[1]); return n.outputs[0]
    def map(self,a,lims,reverse,label,x,y):
        n=self.new('ShaderNodeMapRange',label,x,y); n.interpolation_type='SMOOTHERSTEP'; n.clamp=True
        for p,k in zip((a,*lims,*((1.,0.) if reverse else (0.,1.))),
                       ('Value','From Min','From Max','To Min','To Max'),strict=True):
            self.feed(p,n.inputs[k])
        return n.outputs['Result']
    def xyz(self,a,b,c,label,x,y):
        n=self.new('ShaderNodeCombineXYZ',label,x,y)
        for p,k in zip((a,b,c),'XYZ',strict=True): self.feed(p,n.inputs[k])
        return n.outputs['Vector']

def create_group():
    if GROUP in bpy.data.node_groups:
        raise RuntimeError('Already has an R9 architecture group')
    g=bpy.data.node_groups.new(GROUP,'GeometryNodeTree')
    g.description=('Lifetime-aged Yoshino shoulder spread across original wood and its organ origins. '
                   'Original seasons, corymb edits and branch identities are not rewritten.')
    for mode in ('INPUT','OUTPUT'):
        g.interface.new_socket(name='Geometry',in_out=mode,socket_type='NodeSocketGeometry')
    k=Nodes(g)
    incoming=k.new('NodeGroupInput','R8 geometry, after its own growth and breeze',-1440,520)
    outgoing=k.new('NodeGroupOutput','Original wood and organs remain separately editable',1320,520)
    p=k.new('GeometryNodeInputPosition','Position in exact original orchard space',-1440,220).outputs['Position']
    s=k.new('ShaderNodeSeparateXYZ','Growth axis and original asymmetric crown',-1220,220)
    k.feed(p,s.inputs[0]); x,y,z=s.outputs
    xy=k.xyz(x,y,0.,'Radius from living trunk',-1030,410)
    r=k.new('ShaderNodeVectorMath','Orchard horizontal radius',-835,400)
    r.operation='LENGTH';k.feed(xy,r.inputs[0]); r=r.outputs['Value']
    t=k.new('GeometryNodeInputSceneTime','Tree age, not a season toggle',-1450,-190).outputs['Frame']
    age=k.map(t,AGE,False,'Juvenile exact; reaches mature shoulder once',-1200,-205)
    rad=k.map(r,RADIUS,False,'Hold the root, trunk and branch crotches',-630,400)
    heel=k.map(z,FOOT,False,'No changes on ground or low bole',-1030,-100)
    top=k.map(z,SHOULDER,True,'Leave the leader rather than leveling the top',-1030,-365)
    lower=k.map(z,HAUNCH,True,'Redistribute lower exterior boughs more than apex',-1030,-630)
    mul=lambda a,b,label,x,y:k.math('MULTIPLY',a,b,label,x,y)
    w=mul(age,rad,'One life; the old season animation keeps running',-415,385)
    w=mul(w,heel,'Hold support under the visible crown',-220,385)
    spread=mul(w,top,'Broaden the outer crown with its old asymmetry',-25,290)
    down=mul(w,lower,'Graduated lower shoulder, not a dropped trunk',-25,-510)
    dx=mul(mul(x,SX,'Wider east-to-west',-225,5),spread,'Outer bough curve x',190,320)
    dy=mul(mul(y,SY,'Unequal depth extent',-225,-235),spread,'Outer bough curve y',190,70)
    dz=mul(down,-DROP,'Only reduce upper reach of the outward tiers',190,-180)
    off=k.xyz(dx,dy,dz,'Shared mesh-vertex / organism-origin offset',405,235)
    amp=k.new('ShaderNodeVectorMath','Never rewrite a stationary point',405,-40)
    amp.operation='LENGTH';k.feed(off,amp.inputs[0])
    active=k.math('GREATER_THAN',amp.outputs['Value'],1.e-10,'Exact younger/root controls',620,-40)
    n=k.new('GeometryNodeSetPosition','Original mesh vertices and instance origins',1030,520)
    k.feed(incoming.outputs['Geometry'],n.inputs['Geometry'])
    k.feed(off,n.inputs['Offset']);k.feed(active,n.inputs['Selection'])
    k.feed(n.outputs['Geometry'],outgoing.inputs['Geometry'])
    return g

def scope(scene):
    wood={o.name for o in bpy.data.collections[WOODY].objects if o.type=='MESH'}
    if len(wood)!=1503:
        raise RuntimeError('Unexpected original wood enumeration: '+str(len(wood)))
    scene_names={o.name for o in scene.objects}
    scopes={c:{o.name for o in bpy.data.collections[c].objects if o.type=='MESH' and o.name in scene_names}
            for c in SCOPE}
    support=sorted(set.union(*scopes.values()))
    assert wood.issubset(support)
    # Documented Studio census has 1567, Profile must resolve the same source families.
    assert 1530<=len(support)<=1630 and 'TRUNK' in support
    objects=[bpy.data.objects[n] for n in support]
    for o in objects:
        m=np.asarray(o.matrix_world)
        if o.parent or not np.array_equal(m,np.eye(4)):
            raise RuntimeError('Mesh/organ bank is not in its expected original orchard-space frame: '+o.name)
    return objects,wood,scopes

def mesh_coords(o):
    # A Geometry Nodes bank with only instances may retain an unrelated
    # source-point mesh in evaluated .data. Only its actual evaluated mesh
    # component is visible; its real instances are audited separately.
    m=o.to_mesh()
    if m is None: return np.empty((0,3),'f')
    try:
        a=np.empty(len(m.vertices)*3,'f')
        if len(a):
            m.vertices.foreach_get('co',a)
        return a.reshape(-1,3)
    finally:
        o.to_mesh_clear()

def bounds(rows):
    p=np.concatenate([q for q in rows if len(q)],axis=0)
    return [np.min(p,axis=0).tolist(),np.max(p,axis=0).tolist()]

def sample(scene, targets, woody, frame):
    scene.frame_set(frame);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    selected={o.name for o in targets}
    widths=[]
    meshes={}
    origins={}
    unmodified=[]
    visibility={}
    for o in targets:
        evaluated=o.evaluated_get(dg)
        assert np.array_equal(np.asarray(evaluated.matrix_world),np.eye(4)),(frame,o.name,'nonidentity animation')
        flags=(o.hide_render,o.hide_viewport,evaluated.hide_render,evaluated.hide_viewport)
        visibility[o.name]=flags
        if all(flags):
            # Disabled in both the render and viewport: an unevaluated bank
            # can still offer its unmodified source points through to_mesh().
            meshes[o.name]=(0,np.empty((0,3),'f'),'',[])
            continue
        p=mesh_coords(evaluated)
        if len(p)==0:
            meshes[o.name]=(0,np.empty((0,3),'f'),'',[])
            continue
        h=hashlib.sha256(p.tobytes()).hexdigest()
        idx=np.unique(np.r_[np.linspace(0,len(p)-1,num=min(37,len(p)),dtype=int),np.argmin(p,axis=0),np.argmax(p,axis=0)])
        # Later readback reuses exact input indices, not post-transform extrema.
        meshes[o.name]=(len(p),p,h,idx)
        if o.name in woody:
            # Collapsed unborn rings can occupy future bud coordinates; do not call them silhouette.
            if len(p)>1 and np.max(np.ptp(p,axis=0))>1.e-4: widths.append(p)
    for inst in dg.object_instances:
        parent=inst.parent
        if not inst.is_instance or parent is None:
            continue
        name=parent.original.name
        mat=np.asarray(inst.matrix_world,dtype='f')
        if abs(inst.matrix_world.to_3x3().determinant())<=1.e-11:
            continue
        key=(name,inst.object.original.name,tuple(inst.persistent_id))
        if name not in selected:
            unmodified.append((key,mat.tobytes()))
            continue
        assert key not in origins,(frame,key)
        origins[key]=mat.copy()
    non_scope=hashlib.sha256()
    for key,b in sorted(unmodified):
        non_scope.update(repr(key).encode());non_scope.update(b)
    camera=scene.camera
    assert camera is not None
    camera_sig=np.asarray(camera.matrix_world).tolist()
    return dict(meshes=meshes,origins=origins,wood=bounds(widths),unmodified_instance_hash=non_scope.hexdigest(),
                lens=[camera.name,camera.data.lens,*camera_sig],visibility=visibility)

def measure(a,b,frame):
    assert a['lens']==b['lens'] and a['visibility']==b['visibility'],(frame,'lens/visibility changed')
    assert a['unmodified_instance_hash']==b['unmodified_instance_hash'],(frame,'unmodified origins')
    assert a['meshes'].keys()==b['meshes'].keys() and a['origins'].keys()==b['origins'].keys(),(frame,'identity scope')
    mr=ir=mx=0.
    worst_mesh=None
    shifted=0
    nc=sum(z[0] for z in a['meshes'].values())
    for name,(n,p,h,idx) in a['meshes'].items():
        n2,q,h2,_=b['meshes'][name]
        assert n2==n,(frame,name,n,n2)
        if not n:
            continue
        r=p[idx].astype('d');s=q[idx].astype('d')
        if frame in EARLY:
            assert h==h2,(frame,name,'younger wood changed')
        assert np.array_equal(p[p[:,2]<=FOOT[0]],q[p[:,2]<=FOOT[0]]),(frame,name,'root changed')
        d=s-r
        err=float(np.max(np.linalg.norm(d-field(r,frame),axis=1)))
        if err>mr:
            mr=err
            worst_mesh=name
        mx=max(mx,float(np.max(np.linalg.norm(d,axis=1))))
    a_trans=np.asarray([a['origins'][key][:3,3] for key in a['origins']],dtype='d')
    b_trans=np.asarray([b['origins'][key][:3,3] for key in a['origins']],dtype='d')
    if len(a_trans):
        assert all(np.array_equal(m[:3,:3],b['origins'][key][:3,:3]) for key,m in a['origins'].items()),(frame,'organ orientation changed')
        d=b_trans-a_trans
        target=field(a_trans,frame)
        ir=float(np.max(np.linalg.norm(d-target,axis=1)))
        shifted=int(np.sum(np.linalg.norm(d,axis=1)>1.e-6))
        if frame in EARLY:
            assert np.array_equal(a_trans,b_trans),(frame,'younger origins changed')
        assert np.array_equal(a_trans[a_trans[:,2]<=FOOT[0]],b_trans[a_trans[:,2]<=FOOT[0]]),(frame,'landed origins changed')
    assert mr<1.5e-5 and ir<1.5e-5,(frame,worst_mesh,a['visibility'].get(worst_mesh),mr,ir)
    before=np.ptp(np.asarray(a['wood']),axis=0)
    after=np.ptp(np.asarray(b['wood']),axis=0)
    if frame in ADULT:
        assert shifted>30 and float(np.max(after[:2]-before[:2]))>.55,(frame,before,after,shifted)
    return dict(frame=frame,original_vertex_count=nc,original_organ_instances=len(a['origins']),
                moved_organ_origins=shifted,inactive_mesh_banks=sum(all(v) for v in a['visibility'].values()),
                maximum_sampled_mesh_delta_m=mx,max_mesh_model_residual_m=mr,
                max_instance_model_residual_m=ir,original_wood_span_xyz_m=before.tolist(),
                changed_wood_span_xyz_m=after.tolist(),matched_camera=a['lens'][0])

def author(args):
    master=Path(bpy.data.filepath)
    digest=sha(master)
    if BASE.get(master.name)!=digest:
        raise RuntimeError('Not an exact released R8 parent: '+digest)
    scene=bpy.context.scene
    objects,wood,parts=scope(scene)
    woody=wood|parts[CROWN]
    f0,s0=scene.frame_current,scene.frame_subframe
    def original_data_signature():
        h=hashlib.sha256()
        for o in objects:
            # Validate unchanged raw native data even for banks not visible in
            # a sampled view; this signature is not used as a geometry result.
            h.update(o.name.encode());m=o.data
            p=np.empty(len(m.vertices)*3,'f')
            if len(p):m.vertices.foreach_get('co',p)
            h.update(p.tobytes())
        return h.hexdigest()
    old_raw=original_data_signature()
    g=create_group()
    mods=[o.modifiers.new(GROUP,'NODES') for o in objects]
    for m in mods:
        m.node_group=g
    log=[]
    for frame in FRAMES:
        for m in mods: m.show_viewport=False
        old=sample(scene,objects,woody,frame)
        for m in mods: m.show_viewport=True
        new=sample(scene,objects,woody,frame)
        log.append(measure(old,new,frame))
        del old,new
        print('YOSHINO_R9_NATIVE',json.dumps(log[-1],sort_keys=True),flush=True)
    scene.frame_set(f0,subframe=s0)
    bpy.context.view_layer.update()
    assert original_data_signature()==old_raw,'original raw flower/wood data was modified'
    report=dict(original_raw_mesh_sha256=old_raw,title=GROUP,parent_master=master.name,parent_sha256=digest,original_r9_recovered=False,
                original_wood_mesh_objects=len(wood),architecture_participants=len(objects),
                original_corymb_template_group_preserved='Yoshino | r8 recreated corymb wind' in bpy.data.node_groups,
                native_geometry_readback=log,blender=bpy.app.version_string,
                scope='Native crown geometry/organ-origin evidence. Wide visual review and physical-device/app verification are separate.')
    assert report['original_corymb_template_group_preserved']
    if args.write:
        out=args.write.resolve()
        assert out.suffix=='.blend' and out!=master.resolve() and not out.exists()
        bpy.context.preferences.filepaths.save_version=0
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
        report.update(generated=out.name,generated_sha256=sha(out),generated_bytes=out.stat().st_size)
    with args.report.open('x') as f: json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
    print('YOSHINO_R9_NATIVE_AUDIT_OK',len(log),flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--report',required=True,type=Path)
    cli.add_argument('--write',type=Path)
    author(cli.parse_args(sys.argv[sys.argv.index('--')+1:]))
