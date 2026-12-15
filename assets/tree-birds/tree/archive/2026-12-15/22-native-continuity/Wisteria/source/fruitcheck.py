"""Native fruit readback on a reopened, compressed copy. No construction
code imported. Other branches are dropped read-only for this check."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from mathutils import Matrix,Vector
D=bpy.data;s=bpy.context.scene
h=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
pods={o.name:o for o in s.objects if 'Grain · floral axis' in o}
leaves={o['Grain · husk']:o for o in s.objects if 'Grain · husk' in o}
seeds=defaultdict(list)
for o in s.objects:
    if 'Grain · mother'in o:seeds[o['Grain · mother']].append(o)
assert len(pods)==68 and pods.keys()==seeds.keys()==leaves.keys() and all(len(x)==3 for x in seeds.values())
tables=[o for o in s.objects if 'Grain · variation'in o]
hold=set(tables)
events=defaultdict(list)
ordered=[]
for name,o in sorted(pods.items()):
    rac=D.objects[o['Grain · floral axis']]
    p=o.parent
    while p:
        hold.add(p);p=p.parent
    assert rac.parent==o.parent and len(o.data.vertices)==361
    children=sorted(seeds[name],key=lambda x:x.name);l=leaves[name]
    assert l.data==o.data
    for k,obj in enumerate([*children,l]):
        src='Grain · husk' if k==3 else 'Grain · mother'
        assert obj[src]==name
        cast=obj['Grain · cast'];foot=obj['Grain · impact'];end=obj['Grain · rest']
        assert o['Grain · open']<cast<foot<end<=1092
        if k==3:assert cast==o['Grain · transfer']
        else:assert cast<o['Grain · transfer']-7
        for prop in ('hide_render','hide_viewport'):
            a=obj.animation_data.action.fcurves.find(prop)
            assert a.evaluate(obj.get('Grain · first visible',cast)-1)>.5
            assert a.evaluate(obj.get('Grain · first visible',cast))<.5
            assert a.evaluate(1092)<.5
        for f,mode in [(cast-1,'carried'),(cast,'released'),(foot,'first'),(end,'rest'),(1092,'late')]:
            events[f].append((o,obj,mode,k))
    hold.update([o,l,*children])
    ordered.append({'pod':name,'axis':rac.name,'clocks':[o['Grain · open'],*[x['Grain · cast']for x in children],o['Grain · transfer'],l['Grain · impact'],l['Grain · rest']]})
D.batch_remove(ids=[o for o in D.objects if o not in hold]);D.orphans_purge(do_recursive=True)
def stats(x):
    v=np.asarray(x);assert np.isfinite(v).all()
    return dict(n=len(x),low=float(v.min()),median=float(np.median(v)),high=float(v.max()))
def coords(obj):
    q=obj.evaluated_get(dep)
    v=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def pos(obj):
    return np.array(obj.evaluated_get(dep).matrix_world)
def absolute(o,p):
    T=pos(o)
    return p@T[:3,:3].T+T[:3,3]
lo=defaultdict(list);N=Counter();shell_count=[];cast_mm=[];throw_mm=[];seat_mm=[];pitch=[];joined=[];projection=[]
for f in sorted(events):
    s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
    for pod,x,mode,k in events[f]:
        N[(mode,k)] +=1
        if mode=='carried' and k==3:
            assert x.hide_render and not pod.hide_render
            p=coords(pod);assert len(p)>3400
            shell_count.append(len(p));continue
        assert not x.hide_render and not x.hide_viewport
        if mode in ('carried','released'):
            q=pos(pod);r=pos(x)
            if k<3:
                seat=q[:3,:3]@np.array(x['Grain · centre'])+q[:3,3]
                dist=np.linalg.norm(r[:3,3]-seat)*1000.
                if mode=='carried':seat_mm.append(dist)
                else:cast_mm.append(dist)
                assert not pod.hide_render and len(coords(pod))>3400
                assert len(x.constraints)==1 and x.constraints[0].target==pod
                assert x.constraints[0].influence==float(mode=='carried')
            else:
                assert len(coords(pod))==0
                p=coords(x)
                assert len(p)>3400
                throw_mm.append(1000.*np.max(np.linalg.norm((r[:3,:3]-q[:3,:3])@p.T+(r[:3,3]-q[:3,3])[:,None],axis=0)))
            continue
        p=absolute(x,coords(x));assert len(p)>350
        lo[('seed' if k<3 else 'shell')+'_'+mode].append((float(p[:,2].min())-.018)*1000.)
    if f%15==0:print('READ',f,flush=True)
print('POSE',stats(seat_mm),stats(cast_mm),stats(throw_mm),'LANDING',[(q,stats(v))for q,v in lo.items()],flush=True)
assert len(seat_mm)==len(cast_mm)==204 and len(shell_count)==len(throw_mm)==68
assert max(max(seat_mm),max(cast_mm),max(throw_mm))<.007
assert all(max(map(abs,v))<.03 for v in lo.values())
out={'master_sha256':h,'fruit':len(pods),'seeds':len(seat_mm),'shells':len(shell_count),'surface_vertices':stats(shell_count),
     'attached_seed_centre_error_mm':stats(seat_mm),'launch_seed_centre_error_mm':stats(cast_mm),'shell_transfer_max_vertex_error_mm':stats(throw_mm),
     'lowest_point_minus_ground_mm':{k:stats(v)for k,v in lo.items()},'dates_checked':len(events),'calendar':ordered,
     'scope':'Evaluated Blender geometry on recorded event frames. Each attached seed and its launch share the same fruit-local seat. Shell appearance and handoff are checked at the previous whole frame and handoff frame respectively. Landing checks measure lowest evaluated points at first contact, rest and last frame against 18 mm studio ground. No self-collision, occlusion or between-frame clearance claim.'}
# Distinguish a hidden kernel from one protruding through the outer skin.
# Material filtering deliberately excludes the seed ties, which should meet it.
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s.frame_set(886);dep=bpy.context.evaluated_depsgraph_get()
rows=[]
for name,o in sorted(pods.items()):
    assert not o.hide_render and o['Grain · open']>886
    fruit=o.evaluated_get(dep).data
    slot={i for i,m in enumerate(fruit.materials) if m and m.name=='Grain · Outer velvet'}
    assert len(slot)==1
    skin=[list(p.vertices) for p in fruit.polygons if p.material_index in slot]
    assert len(skin)>600
    wire=BVHTree.FromPolygons(absolute(o,coords(o)).tolist(),skin)
    for bean in seeds[name]:
        assert not bean.hide_render
        body=absolute(bean,coords(bean))
        bv=BVHTree.FromPolygons(body.tolist(),[list(p.vertices)for p in bean.data.polygons])
        hits=wire.overlap(bv)
        centre=pos(bean)[:3,3]
        ray=Vector(pos(bean)[:3,1]).normalized()
        # Through both broad faces, from the centre of the sleeping seed.
        dist=[wire.ray_cast(Vector(centre),ray*sign,.03)[3] for sign in (1,-1)]
        rows.append((bean.name,len(hits),dist))
out['closed_shell_check']={'frame':886,'bodies':len(rows),'outer_skin_intersections':[k for k,n,r in rows if n],
    'rays_at_broad_faces':2*len(rows),'successful_rays':sum(d is not None for k,n,r in rows for d in r),
    'hit_distance_mm':stats([d*1000 for k,n,r in rows for d in r if d is not None]),
    'scope':'Triangle overlap with the labelled outer velvet only; two opposite thickness rays per seed. This excludes funicles, nap, lips, the inner lining and other dates.'}
assert len(rows)==204
print('SEATING',out['closed_shell_check'],flush=True)
Path('fruit-check.json').write_text(json.dumps(out,indent=2))
