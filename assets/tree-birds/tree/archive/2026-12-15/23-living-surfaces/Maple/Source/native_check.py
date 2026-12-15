"""Independent evaluated contact and seasonal checks of the saved scene, no scripts from the file used."""
from pathlib import Path
import hashlib,sys,collections,json
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(H))
from first_green_utils import *
s=bpy.context.scene;assert s.get('sw_revision')==2;g=bpy.context.evaluated_depsgraph_get()
NS='Under Silver Wood | ';P='After the Rain | '
out=Path(sys.argv[-1]).resolve();out.mkdir(exist_ok=True,parents=True)
data=json.loads(D.texts[NS+'Branch ledger'].as_string())
old_tube,old_axils,root,wood,leaf,buds=(D.objects[data[k]]for k in ('old_tube','old_axils','seat','stem','leaves','buds'))
old_leaf=D.objects[P+'Three pairs on new wood']
shoots=data['shoots'];n=len(shoots)
ref=np.array([o['old_axil']for o in shoots],dtype=int)
ix=np.array([o['first_vertex']for o in shoots],dtype=int)
assert n==s['sw_new_tips'] and len(ref)==len(set(ref))
row_id=np.array([i*12+j for i,x in enumerate(shoots)for j in x['whorls'] for _ in (0,1)],dtype=int)
plan=read(old_axils,'sw_period')
assert np.all(plan[:,0][ref]>=0) and set(np.flatnonzero(plan[:,0]>=0))==set(ref)
assert len(row_id)==len(leaf.data.vertices)==s['sw_new_leaves']
exacts={}
for name in ['tea.py','bough.py','collars.py','next_flush.py','year.py','first_green_utils.py']:
    text=D.texts[NS+name].as_string()
    assert text.rstrip()==(H/name).read_text().rstrip(),name
    exacts[name]=hashlib.sha256(text.encode()).hexdigest()
new_sockets=leaf.copy();new_sockets.modifiers.remove(new_sockets.modifiers[-1]);s.collection.objects.link(new_sockets)
fruits=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
florets=[D.objects[r['floret']]for x in fruits['sites']for r in x['flowers']]
wing_rows=[item for x in fruits['sites']for item in x['launches']]
wings=[D.objects[item['name']]for item in wing_rows]
def fetch(o):
    q=o.evaluated_get(g)
    k=np.empty(len(q.data.vertices)*3,dtype='f');q.data.vertices.foreach_get('co',k)
    w=np.array(q.matrix_world,dtype=float);return k.reshape(-1,3)@w[:3,:3].T+w[:3,3]
def off(a,b):return np.linalg.norm(a-b,axis=-1)
def mm(a):return round(1000.*float(a),8)
def pt(o):return o.evaluated_get(g).matrix_world.translation
def clock(f):s.frame_set(int(f),subframe=float(f-int(f)))
def tree(pts):
    t=KDTree(len(pts))
    for i,p in enumerate(pts):t.insert(V(p),i)
    t.balance();return t
def mx(x):return max(x,default=0.)
forms=collections.Counter()
for o in bpy.data.objects:
    if o.name in (NS+'Three shadows inside the abscission surface',NS+'Return across the exposed stem'):
        forms[o.name]=dict(v=len(o.data.vertices),polygons=len(o.data.polygons),native_attributes=[x.name for x in o.data.attributes])
assert forms[NS+'Three shadows inside the abscission surface']['v']==320
log=dict(parent=s['sw_parent_sha256'],master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),
    trees=exacts,forms=forms,path_dependencies=list(bpy.utils.blend_paths(absolute=False,packed=False)),
    image_dependencies=[i.name for i in D.images if i.source=='FILE' and not i.packed_file],
    wave_counts=[int((plan[:,0]==i).sum())for i in range(3)],stay_dormant=int((plan[:,0]<0).sum()),
    calendar={},starts={},landings={})
clock(2984)
moss=D.objects['Under the keys | moss hummocks']
bed=BVHTree.FromPolygons(fetch(moss).tolist(),[x.vertices[:]for x in moss.data.polygons])
readings=collections.defaultdict(list)
for item,o in zip(wing_rows,wings):
    readings[item['t']+366].append((o,0))
    readings[o['touchdown_frame']+366].append((o,1))
for f,items in sorted(readings.items()):
    clock(f)
    for o,mode in items:
        assert not o.hide_render and o.constraints[0].influence<.01,(o.name,f)
        if not mode:
            m=(pt(o)-pt(D.objects[o['parent_stigma']])).length
            log['starts'][o.name]=[f,mm(m)]
        else:
            q=fetch(o);x=q[int(q[:,2].argmin())]
            hit=bed.ray_cast(V((x[0],x[1],.1)),V((0,0,-1)),.2)[0]
            assert hit is not None
            log['landings'][o.name]=[f,mm(x[2]-hit.z)]
assert len(log['starts'])==len(log['landings'])==90
for f in (1,760,1260,1801,2720,2940,2956,2972,2990,3004,3012,3016,3020,3026,3033,3041,3064,3089,3120):
    clock(f);lab=collections.Counter();row=dict()
    centre=fetch(D.objects['Wood '+s['tree_root_id']]).reshape(-1,16,3)[0]
    row['stem_at_first_ring_diameter_mm']=mm(off(centre[:8],centre[8:]).mean())
    if f>=3011:
        a=fetch(wood).reshape(n,12,8,3).mean(axis=2);now=fetch(new_sockets);mapped=a.reshape(-1,3)[row_id]
        station=tree(now);seat=read(root.evaluated_get(g),'ar_seat')[ref,:]
        row.update(roots_count=len(seat),roots_max_gap_mm=mm(off(seat,a[:,0,:]).max()),
            leaf_mount_count=len(mapped),leaf_mount_max_gap_mm=mm(off(now,mapped).max()),
            watched_tip_lengths_mm=[mm(off(a[j,1:,:],a[j,:-1,:]).sum())for j,u in enumerate(shoots)if u['lineage']==130 and u['old_axil'] in (data['focus'],data['focus']+3)])
    m_l=[]
    for x in g.object_instances:
        if not x.is_instance or not x.parent:continue
        name=x.object.name;parent=x.parent.original
        if name.startswith('Leaf ·'):
            lab['leaf_total']+=1
            if parent==old_leaf:lab['sixth_year_leaves']+=1
            if parent==leaf:
                lab['new_leaf_instances']+=1
                m_l.append(station.find(x.matrix_world.translation)[2])
        elif name.startswith('Windrow ·'):lab['litter']+=1
        if parent==old_axils:
            if name.startswith(NS+'Three shadows'):lab['attached_recessed_leaf_scars']+=1
            if name.startswith(NS+('An axil')) or name.startswith(NS+'At the tip'):lab['opening_tip_buds']+=1
            if name.startswith(('Opposite | Lateral scales','Opposite | Upper pair')):lab['dormant_older_axils']+=1
        elif parent==buds and name.startswith(('Opposite | Lateral scales','Opposite | Upper pair')):lab['future_buds']+=1
    row['new_leaf_instance_max_gap_mm']=mm(mx(m_l));row['counts']=dict(lab)
    open_now=[o for o in florets if not o.hide_render and not o.hide_viewport and o.scale.x>.02]
    visible=[o for o in wings if not o.hide_render]
    row.update(open_or_opening_flowers=len(open_now),max_floret_base_gap_mm=mm(mx([(pt(o)-pt(o.parent)).length for o in open_now])),
               attached_wing_halves=len([o for o in visible if o.constraints[0].influence>.5]),
               released_wing_halves=len([o for o in visible if o.constraints[0].influence<.5]))
    log['calendar'][f]=row
    print('POSE',f,lab,row['open_or_opening_flowers'],row['attached_wing_halves'],row['released_wing_halves'],row.get('roots_max_gap_mm'),flush=True)
log['constraints']='Centres and instance origins, not surface-wide intersections. Real geometry and curves read in Blender. Temporal montage and published snapshots, not an app, ecology or physiology simulation.'
(out/'native.json').write_text(json.dumps(log,indent=2,ensure_ascii=False))
from validate import confirm
print('SIGNED NATIVE READBACK',confirm(log,s['sw_new_leaves']),flush=True)
