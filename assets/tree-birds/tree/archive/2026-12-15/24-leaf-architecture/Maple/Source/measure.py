"""Read the saved native leaf surface, curved petiole, and existing seasons."""
import sys,json,math,hashlib,collections
from pathlib import Path
H=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(H))
from first_green_utils import *
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
tag='Between the Lobes | '
native=Path(D.filepath);out=Path(sys.argv[-1]).resolve();out.mkdir(exist_ok=True,parents=True)
master=hashlib.sha256(native.read_bytes()).hexdigest()
preliminary=master=='48e7824fb5e311acb7e0ca7b96fa9e2fdf3cc4fef31a79921cde6877274a1031'
book=json.loads(D.texts[tag+'Tissue ledger'].as_string())
lo,hi=book['former_tube'];assert hi-lo==56 and book['rowsAfter']==19
assert s.frame_end==3120 and s['bl_templates']==38 and s['sw_revision']==2
def collect(o):
    z=o.evaluated_get(d);a=np.empty(3*len(z.data.vertices),dtype='f');z.data.vertices.foreach_get('co',a)
    return z,a.reshape(-1,3).astype('d')
def observe(o,last):
    c=o.copy();s.collection.objects.link(c)
    if not last:c.modifiers.remove(c.modifiers[-1])
    c.hide_set(False);c.hide_viewport=False;c.hide_render=True
    return c
def norms(p):return np.linalg.norm(p,axis=-1)
def angles(tube):
    a=np.diff(tube,axis=0);a/=np.maximum(norms(a)[:,None],1e-13)
    return np.degrees(np.arccos(np.clip((a[1:]*a[:-1]).sum(-1),-1,1)))
pairs=[(D.objects[name],observe(D.objects[name],True),observe(D.objects[name],False))for name in book['source_templates']]
src={}
for f in ('between.py','leaf_flow.py','first_green_utils.py'):
    t=D.texts[tag+f].as_string().rstrip()
    assert t==(H/f).read_text().rstrip() or (preliminary and f=='between.py')
    src[f]=hashlib.sha256(t.encode()).hexdigest()
# Link-for-evaluation copies are not the actual instanced leaves.
report=dict(master_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),parent=s['bl_parent_sha256'],
    source=src,variants=len(pairs),observations={},calendar={},stage_controls={},archive_scene=s.name,
    external_blend_paths=list(bpy.utils.blend_paths(absolute=False,packed=False)),
    external_images=[q.name for q in D.images if q.source=='FILE' and not q.packed_file])
fruit=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
flowers=[D.objects[x['floret']]for a in fruit['sites']for x in a['flowers']]
wings=[D.objects[x['name']]for a in fruit['sites']for x in a['launches']]
poses=(1,80,760,1260,1801,2472,2824,2846,2940,2970,2990,3004,3019,3026,3039,3064,3089,3120)
damages=[];curvature=[];move_samples=0;anchor_n=0;components=[]
for frame in poses:
    s.frame_set(frame)
    row={}
    for ob,after,before in pairs:
        a,p=collect(after);b,q=collect(before)
        assert len(p)==len(q)-56+152 and len(q)>hi and np.isfinite(p).all(),(ob.name,frame,len(p),len(q))
        v=read(a,'bl_fibre')
        r=(np.linalg.norm(v[:,:2],axis=1)>.5)
        assert int(r.sum())==152
        idx=np.round(v[r,2]*18).astype(int)*8+(np.round(np.mod(np.arctan2(v[r,1],v[r,0]),math.tau)*8/math.tau).astype(int)%8)
        assert set(idx.tolist())==set(range(152))
        tube=p[r][np.argsort(idx)].reshape(19,8,3)
        rawt=q[lo:hi].reshape(7,8,3)
        outbody=p[~r];oldbody=np.concatenate((q[:lo],q[hi:]),axis=0)
        roots=float(max(norms(tube[0]-rawt[0]).max(),norms(tube[-1]-rawt[-1]).max()))
        blade0=float(np.linalg.norm(outbody[0]-oldbody[0]))
        maxfore=float(norms(outbody-oldbody).max())
        rad=norms(tube-tube.mean(1)[:,None]).min()
        assert roots<.000002 and blade0<.000002 and .0<rad and maxfore<.12,(ob.name,frame,roots,blade0,rad,maxfore)
        shell=(np.roll(tube,1,axis=1)-tube)[:-1];length=(tube[1:]-tube[:-1])
        area=norms(np.cross(shell,length)).min()
        assert area>1e-14,(ob.name,frame,area)
        q0=angles(rawt.mean(1));q1=angles(tube.mean(1))
        changed=int(np.count_nonzero(norms(outbody-oldbody)>.00002))
        k0=float(q0.max());k1=float(q1.max())
        components.append((k0,k1))
        curvature.append(k0-k1);move_samples+=changed;anchor_n+=16
        row[ob.name]=[roots,blade0,maxfore,rad,area,k0,k1,changed]
    report['observations'][frame]=row
    if frame in (1,760,1260,1801,2940,2970,3004,3026,3039,3064,3120):
        n=collections.Counter()
        for x in d.object_instances:
            if not x.is_instance or not x.parent:continue
            if x.object.name.startswith('Leaf ·'):n['living_or_in_flight_leaf_instances']+=1
            if x.object.name.startswith('Windrow ·'):n['litter']+=1
        open_now=sum(not o.hide_render and not o.hide_viewport and o.scale.x>.02 for o in flowers)
        wings_up=sum(not o.hide_render and o.constraints[0].influence>.5 for o in wings)
        wings_down=sum(not o.hide_render and o.constraints[0].influence<.5 for o in wings)
        report['calendar'][frame]=dict(n,flowers_above_2pct=open_now,wings_attached_halves=wings_up,wings_released_halves=wings_down)
    old=s.camera.evaluated_get(d)
    port=next(o for o in s.objects if o.name.startswith('BD ·')).evaluated_get(d)
    err=max(abs(a-b)for x,y in zip(old.matrix_world,port.matrix_world)for a,b in zip(x,y))
    assert err<1e-6 and old.data.lens==port.data.lens and old.data.ortho_scale==port.data.ortho_scale
    assert preliminary or abs(port.data.shift_y-.44)<1e-6
    report['stage_controls'][frame]=dict(matrix_delta=err,width_lens=old.data.lens,projection=port.data.type)
    print('LEAF POSE',frame,len(row),round(max(q[0]for q in row.values()),9),round(float(np.median(curvature)),4),flush=True)
# Independently check the two added macro lenses are observing a
# real retained socket at their stated dates.
report['macro_sockets']=[]
for c in ('BE','BF'):
    camera=next(o for o in s.objects if o.name.startswith(c+' ·'))
    s.frame_set(camera['frame'])
    expected=V(camera['socket_world'])
    choices=[(x.matrix_world.translation-expected).length for x in d.object_instances
        if x.is_instance and x.parent and x.parent.original.name==camera['host'] and x.object.name==camera['leaf_variant']]
    match=min(choices,default=99.0)
    assert match<.00001,(c,match)
    # The focus point lies on the same stem-side line of the camera.
    local=camera.matrix_world.inverted()@expected
    assert local.z<0. and abs(local.z+camera.data.dof.focus_distance)<.018
    report['macro_sockets'].append(dict(camera=c,frame=camera['frame'],host=camera['host'],variant=camera['leaf_variant'],socket_error_mm=1000.*match))
cal=report['calendar']
assert cal[1]['living_or_in_flight_leaf_instances']==10
assert not cal[3004].get('living_or_in_flight_leaf_instances',0)
assert cal[3026]['flowers_above_2pct']==177 and cal[3064]['wings_attached_halves']==90
assert cal[3120]['living_or_in_flight_leaf_instances']==26638
assert sum(a>b for a,b in components)>=.80*len(components)
assert not report['external_images'] and not report['external_blend_paths']
report['summary']=dict(evaluated_template_poses=len(poses)*len(pairs),petiole_endpoints_checked=anchor_n,
    petiole_endpoint_error_template_units=max(a[0]for rows in report['observations'].values()for a in rows.values()),
    lamina_origin_error_template_units=max(a[1]for rows in report['observations'].values()for a in rows.values()),
    largest_edge_adjustment_template_units=max(a[2]for rows in report['observations'].values()for a in rows.values()),
    positions_changed_2e_5_units=move_samples,max_segment_turn_parent_median_degrees=float(np.median([p[0]for p in components])),
    max_segment_turn_child_median_degrees=float(np.median([p[1]for p in components])),
    template_poses_peak_turn_lower=sum(a>b for a,b in components),
    scope='Native geometry sampled after evaluation; endpoints and blade origin are matched. Turns are per local ring segment, not stress or measured plant physiology. Temporary probes do not write to the scene.')
(out/('survey-preflight.json' if preliminary else 'survey.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('VERIFIED PETIOLE AND SEASONS',report['summary'],flush=True)
