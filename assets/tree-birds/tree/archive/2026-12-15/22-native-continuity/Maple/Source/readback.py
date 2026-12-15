"""Geometry/animation readback from the reopened native master. Run with --disable-autoexec."""
from pathlib import Path
import sys,hashlib,json,collections
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(here))
from first_green_utils import *
from mathutils.kdtree import KDTree
s=bpy.context.scene
g=bpy.context.evaluated_depsgraph_get()
assert s.frame_start==1 and s.frame_end==2940
ledger=json.loads(D.texts['After the Rain | Bud history'].as_string())
fruit=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
flowers=[D.objects[o['floret']] for item in fruit['sites']for o in item['flowers']]
wings=[x for item in fruit['sites']for x in item['launches']]
n=s['ar_new_shoots'];assert n==505 and len(ledger['live_indices'])==n and s['ar_leaf_count']==n*6
live=np.array(ledger['live_indices'],int)
assert len(flowers)==177 and len(wings)==90
studies={}
for f in ('after_the_rain','collars','first_green_utils','next_flush','year'):
    code=D.texts['After the Rain | '+f+'.py'].as_string().rstrip()
    assert code==(here/(f+'.py')).read_text().rstrip(),f
    studies[f]=hashlib.sha256(code.encode()).hexdigest()
log=dict(master_sha256=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),parent=s['parent_maple_sha256'],
    embedded_source=studies,cambium=json.loads(s['ar_cambium']),frames={},launches={},surveys={})
log['external_dependencies']=len([q for q in bpy.utils.blend_paths(absolute=True,packed=False) if q and not q.startswith('<')])
log['nonpacked_images']=[im.name for im in D.images if im.source=='FILE' and not im.packed_file]
wood,leaves,buds,roots=[D.objects[ledger[k]]for k in ('stem','field','buds','parents')]
post=leaves.copy();post.modifiers.remove(post.modifiers[-1]);s.collection.objects.link(post)
old=D.objects['First green | extending wood'];firsts=D.objects['First green | four pairs to a shoot']
paired=D.objects['Opposite | scales at the leaf bases'];bole=D.objects['Wood '+s['tree_root_id']]
sleeve=first(D.objects,'Cambium | fluted collar')
sites=read(paired,'pb_site');plan=read(paired,'ar_year')
assert np.array_equal(np.where(plan[:,0]>=0)[0],live)
assert np.all(read(buds,'pb_site')[:,0]==np.repeat(np.arange(n)*96,6)+np.tile(np.repeat(np.array([3,7,11])*8,2),n))
assert len(np.unique(live//8))==216
def xyz(o):
    z=o.evaluated_get(g)
    a=np.empty(3*len(z.data.vertices),'f');z.data.vertices.foreach_get('co',a)
    m=np.array(z.matrix_world)
    return a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def dist(p):return np.linalg.norm(p,axis=-1)
def mm(x):return round(float(x*1000),8)
def idx(k):return ledger['live_indices'].index(k)
def pt(o):return o.evaluated_get(g).matrix_world.translation.copy()
def maxima(v):return max([0.]+v)
def tree_at(coords):
    tree=KDTree(len(coords))
    for i,p in enumerate(coords):tree.insert(V(p),i)
    tree.balance()
    return tree
def hi(p):return round(float(np.max(p))*1000,6)
def mark(f):s.frame_set(int(f),subframe=f-int(f))
turns={}
for w in wings:
    turns.setdefault(w['t']+180,[]).append(w)
for t in sorted(turns):
    mark(t)
    for w in turns[t]:
        o=D.objects[w['name']]
        assert not o.hide_render and o.constraints[0].influence==0
        st=D.objects[o['parent_stigma']]
        log['launches'][o.name]=dict(release=t,offset_mm=mm((pt(o)-pt(st)).length))
from mathutils.bvhtree import BVHTree
mark(2800)
moss=D.objects['Under the keys | moss hummocks']
bed=BVHTree.FromPolygons(xyz(moss).tolist(),[p.vertices[:]for p in moss.data.polygons])
for t in sorted(set(D.objects[w['name']]['touchdown_frame']+180 for w in wings)):
    mark(t)
    for w in wings:
        o=D.objects[w['name']]
        if t!=o['touchdown_frame']+180:continue
        posed=xyz(o);lo=posed[int(posed[:,2].argmin())]
        hit=bed.ray_cast(V((lo[0],lo[1],.1)),V((0.,0.,-1.)),.2)[0]
        assert hit is not None
        log['launches'][o.name].update(touched=t,moss_gap_mm=mm(lo[2]-hit.z))
for t in (1,760,1260,1801,2546,2596,2645,2666,2687,2720,2772,2781,2793,2806,2810,2811,2824,2833,2835,2839,2841,2843,2846,2849,2853,2859,2864,2873,2897,2940):
    mark(t)
    row={};log['frames'][t]=row
    base=xyz(bole).reshape(-1,16,3)[0];row['base_diameter_mm']=mm(dist(base[:8]-base[8:]).mean())
    if not sleeve.hide_render:
        q=xyz(sleeve).reshape(-1,76,3)
        pick=np.abs(q[:20,:,2]-.04).argmin(0);around=q[pick,np.arange(76)]
        row['outer_mean_radius_40mm_up_mm']=mm(dist(around[:,:2]).mean())
    present=[o for o in flowers if not o.hide_render and not o.hide_viewport and o.scale.x>.02]
    row['flowers_gt_2pct']=len(present)
    row['floret_max_gap_mm']=mm(maxima([(pt(o)-pt(o.parent)).length for o in present]))
    origins=[];loose=0;down=0;paired_wings=0
    for w in wings:
        o=D.objects[w['name']]
        if o.hide_render:continue
        if o.constraints[0].influence>.5:
            origins.append((pt(o)-pt(D.objects[o['parent_stigma']])).length)
            paired_wings+=1
        else:
            loose+=1
            if t>=w['t']+(180 if t>2650 else 0)+w['duration']:down+=1
    row.update(wings_on_tree=paired_wings,wing_origin_max_mm=mm(maxima(origins)),released=loose,settled=down)
    if t==2810:
        for w in wings:
            o=D.objects[w['name']]
            log['launches'][o.name]['settled_origin_mm']=mm(pt(o).z)
    if t>=2687:
        prior=xyz(old).reshape(-1,8,3)
        p=prior[sites[:,0].astype(int)//8];mean=p.mean(1)
        diam=dist(p-mean[:,None]).mean(1)*2.
        row['tracked_pair_diameter_mm']=mm(diam[130])
        rest=read(roots.evaluated_get(g),'ar_seat')
        error=np.linalg.norm(rest-mean,axis=1)
        row['axil_median_distance_to_node_mm']=mm(np.median(error))
        if t>=2833:
            now=xyz(wood).reshape(n,12,8,3);center=now.mean(2)
            seats=xyz(post)
            rims=now[:,0]
            delta=center[:,0]-rest[live]
            tip=dist(np.diff(center,axis=1)).sum(1)
            axis=np.repeat(center[:,ledger['pairs']],2,axis=1).reshape(-1,3)
            size=dist(rims-center[:,0,None]).mean(1)*2.
            row.update(new_shoot_root_gap_max_mm=hi(dist(delta)),new_leaf_socket_gap_max_mm=hi(dist(axis-seats)),
                        new_shoots_over_10mm=int((tip>.01).sum()),total_extension_m=round(float(tip.sum()),5),
                        tracked_pair_shoot_lengths_mm=[mm(tip[idx(i)])for i in (130,131)],
                        tracked_pair_shoot_diameters_mm=[mm(size[idx(i)])for i in (130,131)])
            sockets=tree_at(seats)
    visits=collections.Counter();errors=[];old_set=[];new_set=[];pair_sites=[]
    for dupli in g.object_instances:
        if not dupli.is_instance or not dupli.parent:continue
        key=dupli.object.name
        host=dupli.parent.original
        if key.startswith('Leaf ·'):
            m=dupli.matrix_world
            visits['all_leaf_instances']+=1
            visits['leaf_instances_with_scale_over_0_01']+=int(m.col[1].xyz.length>.01)
            if host==leaves:
                visits['this_year_leaves']+=1
                _,j,err=sockets.find(m.translation)
                errors.append(err)
            elif host==firsts:visits['previous_tip_leaves']+=1
        if host==paired:
            if key.startswith('After the Rain | Scar'):visits['leaf_scars']+=1
            elif key.startswith('After the Rain |'):visits['opening_scales']+=1
            elif key.startswith(('Opposite | Lateral scales','Opposite | Upper pair')):visits['closed_buds']+=1
        if host==buds and key.startswith(('Opposite | Lateral scales','Opposite | Upper pair')):visits['new_resting_buds']+=1
    row['this_year_leaf_instance_gap_max_mm']=mm(maxima(errors))
    row['counts']=dict(visits)
    print('POSE',t,row['base_diameter_mm'],row['flowers_gt_2pct'],paired_wings,down,row.get('new_shoots_over_10mm',0),visits['all_leaf_instances'],visits['this_year_leaves'],visits['new_resting_buds'],visits['leaf_scars'],row['this_year_leaf_instance_gap_max_mm'],flush=True)
r=log['frames']
log['surveys']=dict(long_shoots=int((live%8>=6).sum()),lateral_shoots=int((live%8<6).sum()),
    measured_wave_sizes=[int((plan[:,0]==k).sum())for k in (0,1,2)],undisturbed_buds=int((plan[:,0]<0).sum()),
    post_wind_shoot_bases=n*sum('new_shoot_root_gap_max_mm'in a for a in r.values()),
    observed_new_leaf_origins=sum(a['counts'].get('this_year_leaves',0) for a in r.values()))
log['limits']='Native scene samples after evaluation. Positions are compared at centres and instance origins, not all points on every organ; not a full intersection, stress, germination or climate study.'
(out/'readback.json').write_text(json.dumps(log,indent=2))
assert max(abs(a['moss_gap_mm'])for a in log['launches'].values())<.01
assert max(a['offset_mm']for a in log['launches'].values())<.05
assert r[2810]['settled']==90 and r[2940]['wings_on_tree']==90
assert r[2846]['flowers_gt_2pct']==177 and r[2824]['flowers_gt_2pct']==0
assert r[2824]['counts'].get('all_leaf_instances',0)==0
assert r[2824]['counts']['leaf_scars']==1728
assert r[2940]['counts']['new_resting_buds']==3030 and r[2940]['counts']['this_year_leaves']==3030
assert r[2940]['new_shoots_over_10mm']==n and r[2940]['counts']['closed_buds']==1223
assert r[2940]['base_diameter_mm']>r[2772]['base_diameter_mm']
for a in r.values():
    for k in ('new_shoot_root_gap_max_mm','new_leaf_socket_gap_max_mm','this_year_leaf_instance_gap_max_mm','floret_max_gap_mm','wing_origin_max_mm'):
        assert a.get(k,0.)<.02,(k,a[k])
print('NATIVE CONTACTS PASS',flush=True)
