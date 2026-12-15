"""Read the six native flower carriers back without Python handlers.
The master is never saved. Temporary copies expose real instancer inputs.
"""
import sys,hashlib,json,bpy,math,numpy as np,collections,time
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
dest=Path(sys.argv[sys.argv.index('--')+1]);dest.mkdir(parents=True,exist_ok=True)
whole=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
s,p=(next(c for c in bpy.data.scenes if c.name.startswith(k))for k in ('01','04'))
def at(sc,f):
    if bpy.context.scene!=sc:bpy.context.window.scene=sc
    sc.frame_set(int(f),subframe=float(f-int(f)))
    return bpy.context.evaluated_depsgraph_get()
def prop(m,name,vector=False):
    d=m.attributes[name].data;q=np.empty(len(d)*(3 if vector else 1),dtype='f');d.foreach_get('vector' if vector else 'value',q)
    return q.reshape(-1,3).astype('d') if vector else q.astype('d')
def query(q):
    r=np.empty(len(q)*3,'f');q.foreach_get('co',r);return r.reshape(-1,3).astype('d')
def probe(sc,o):
    temp=o.copy();temp.name='Survey • '+o.name;sc.collection.objects.link(temp);temp.hide_render=True
    mod=temp.modifiers[0];mod.node_group=mod.node_group.copy();t=mod.node_group
    t.links.new(t.nodes['Trajectory'].outputs[0],t.nodes['Group Output'].inputs[0])
    return temp
def read(dg,tmp):
    m=tmp.evaluated_get(dg);tr=np.array(m.matrix_world)
    mesh=m.data;q=query(mesh.vertices)
    world=lambda v:v@tr[:3,:3].T+tr[:3,3]
    if not len(q):return dict(xyz=q)
    z=dict(xyz=world(q),hinge=world(prop(mesh,'Hinge at insertion',True)),landing=world(prop(mesh,'Destination',True)))
    for tag,k in [('j','Whorl number'),('lost','Lost contact'),('index','Flower number'),('type','Tepal type'),('day','Days loose'),('spent','Age after flight'),('open','Folding into a cup'),('height','Clearance'),('size','Tepal base size'),('stain','Tissue age'),('dry','Fine decay')]:
        z[tag]=prop(mesh,k)
    for key in ['j','index','type']:z[key]=z[key].astype('i')
    return z
def carriers(sc):
    field=sc==s;f='Field / ' if field else 'Profile / '
    return [sc.objects[k] for k in [('' if field else 'P / ')+'Flower • before leaves',f+'Side flowers',f+'Early cups']]
def fmt(v):return [round(float(x),7)for x in v]
def site(z,k):
    return np.flatnonzero(z['index']==k) if len(z['xyz']) else []
def real(dg,name):
    a=[];count=collections.Counter();sol=[]
    for i in dg.object_instances:
        if not i.is_instance:continue
        if i.parent.name!=name:continue
        n=i.object.name.split()[0];count[n]+=1
        if n=='Tepal':a.append((i.object.name,tuple(i.matrix_world.translation)))
        if n=='Cup':sol.append(tuple(i.matrix_world.translation))
    return a,count,sol

def compare(sc):
    orchard=sc==s
    objs=carriers(sc);tmp=[probe(sc,o)for o in objs]
    sites=[len(o.data.vertices)for o in objs]
    field=sc.name[:2]
    ages=[(6,d)for d in [58,78,99,116]]+[(25,d)for d in [41,54,61,66,70,74,78,82,86,90,94,98,102,107,115,119,125,133,151]]
    samples=[];maxerror=0.;count=0;anchor=0.;floor=0.;nchecks=0
    for year,day in ages:
        f=1144+365*(year-2)+day;dg=at(sc,f)
        q=collections.defaultdict(list);h=collections.Counter()
        for inst in dg.object_instances:
            if not inst.is_instance:continue
            k=inst.object.name.split()[0]
            if k=='Tepal':
                assert inst.parent.name in [o.name for o in objs]
                i,j=map(int,inst.object.name.split()[1].split('.'))
                q[inst.parent.name].append((i*9+j,*tuple(inst.matrix_world.translation)))
            h[k]+=1
        data=dict(year=year,day=day,frame=f,centres=h['Cup'],rings=h['Stamen'],blades=h['Blade'],fruit=h['Fruit'],tepals=h['Tepal'])
        total=np.zeros(7,'i')
        for o,observer in zip(objs,tmp):
            z=read(dg,observer);actual=np.asarray(q[o.name]).reshape(-1,4)
            assert len(z['xyz'])==len(actual),(f,o.name,len(z['xyz']),len(actual))
            if not len(actual):continue
            xyz=z['xyz'];ser=z['type']
            assert np.all((z['j']>=0)&(z['j']<=8))
            assert len(np.unique(9*z['index']+z['j']))==len(actual)
            assert np.array_equal(ser%9,z['j'])
            assert np.array_equal(ser//9,prop(o.data,'form')[z['index']].astype(int))
            assert np.all((prop(o.data,'rest seasons')[z['index']].astype('i8')&(1<<(year-2)))==0)
            # Match each visible, native tepal in specimen order. Compensate
            # for Blender traversal order on hosts that regroup instances.
            error=np.linalg.norm(actual[:,1:]-xyz,axis=1)
            if error.max()>.00002 or not np.array_equal(ser,actual[:,0]):
                for k in np.unique(ser):
                    a=actual[actual[:,0]==k,1:];b=xyz[ser==k]
                    assert len(a)==len(b)
                    tree=KDTree(len(a))
                    for i,v in enumerate(a):tree.insert(v,i)
                    tree.balance();error[ser==k]=np.array([tree.find(v)[2]for v in b])
            assert error.max()<.000025,(o.name,f,error.max());maxerror=max(maxerror,float(error.max()));count+=len(error)
            held=z['lost']==0.;land=z['lost']==1.;air=~(held|land)
            if held.any():anchor=max(anchor,float(np.linalg.norm(xyz[held]-z['hinge'][held],axis=1).max()))
            if land.any():floor=max(floor,float(np.linalg.norm(xyz[land]-z['landing'][land],axis=1).max()))
            assert np.all(np.isfinite(xyz)) and np.all(z['size']>.0)
            cv=np.bincount(z['index'][held],minlength=len(o.data.vertices))
            assert cv.max()<=9
            total+=np.array([held.sum(),air.sum(),land.sum(),(cv==9).sum(),((cv>0)&(cv<9)).sum(),(held&(z['open']>.99)).sum(),(land&(z['dry']>.7)).sum()],dtype='i')

        data.update({k:int(v)for k,v in zip(['on_flower','airborne','at_rest','all_nine','partly_shed','open_on_flower','dark_at_rest'],total)})
        assert sum(total[:3])==h['Tepal']
        if day in (41,151):assert data['tepals']==0
        if day==78 and (year>6 or orchard):assert data['on_flower']>0
        samples.append(data)
        print('PETAL',field,year,day,total,flush=True)
    assert anchor<.000015 and floor<.000015
    for o in tmp:bpy.data.objects.remove(o,do_unlink=True)
    return dict(sites=sites,measured=count,max_origin_error_mm=round(maxerror*1000,6),max_heel_error_mm=round(anchor*1000,6),max_ground_error_mm=round(floor*1000,6),samples=samples)

def insertion(sc,day=72):
    # Cross-check each tepal still attached at the selected time against the
    # independently evaluated central instance, not a socket value copied out
    # by the new node tree. Reconstruct its heel in the same frame.
    samples=0;peak=0.;supports=0
    heels=query(bpy.data.objects['Heel index • from 16 source flowers'].data.vertices)
    assert heels.shape==(144,3)
    for o in carriers(sc):
        tmp=probe(sc,o)
        f=1144+23*365+day
        dg=at(sc,f);z=read(dg,tmp)
        if not len(z['xyz']):
            bpy.data.objects.remove(tmp,do_unlink=True);continue
        matches=collections.defaultdict(list);visits=collections.defaultdict(list)
        for inst in dg.object_instances:
            if not inst.is_instance or inst.parent.name!=o.name:continue
            n=inst.object.name.split()
            if n[0]=='Cup':matches[int(n[1])].append(np.array(inst.matrix_world)[:3,:4])
            if n[0]=='Tepal':
                i,j=map(int,n[1].split('.'));visits[9*i+j].append(tuple(inst.matrix_world.translation))
        ck=0
        for i,a in matches.items():
            A=np.array(a);supports+=len(A)
            for j in range(9):
                idx=i*9+j;arr=z['xyz'][(z['lost']==0.)&(z['type']==idx)]
                if not len(arr):continue
                expected=A[:,:,:3]@heels[idx]+A[:,:,3]
                tree=KDTree(len(expected))
                for k,v in enumerate(expected):tree.insert(v,k)
                tree.balance()
                # The full sweep already checked native tepal positions
                # against these points, grouped independently by prototype.
                distances=np.array([tree.find(v)[2] for v in arr])
                peak=max(peak,float(distances.max()));samples+=len(arr);ck+=len(arr)
        assert ck==np.count_nonzero(z['lost']==0.),(o.name,ck,len(z['xyz']))
        bpy.data.objects.remove(tmp,do_unlink=True)
    print('SEATS',sc.name,samples,peak*1000,flush=True)
    assert samples>5000 and peak<.000025,(samples,peak)
    return dict(day=day,year=25,centres=supports,compared=samples,max_heel_to_receptacle_error_mm=round(peak*1000,7))

# The historical mature study has a full blossom at site 558; it was an
# earlier camera landmark. We follow that stock through the same study,
# plus a 24-year-calendar observation on its own branch.
def member():
    o=carriers(s)[0];t=probe(s,o)
    at(s,481.)
    def site_at(f):
        g=at(s,f);z=read(g,t);ix=site(z,558)
        arms=[]
        for i in ix:
            arms.append(dict(segment=int(z['j'][i]),prototype=int(z['type'][i]),pitch_phase=round(float(z['open'][i]),6),
             detached=float(z['day'][i]),elapsed=float(z['spent'][i]),loss=float(z['stain'][i]),post=float(z['dry'][i]),
             progress=float(z['lost'][i]),scale=float(z['size'][i]),origin=fmt(z['xyz'][i]),socket=fmt(z['hinge'][i]),target=fmt(z['landing'][i])))
        return sorted(arms,key=lambda a:a['segment'])
    base=site_at(481.)
    assert len(base)==9 and all(j['progress']==0. for j in base)
    start=np.array([481.-q['detached'] for q in base])
    times=np.array([q['detached']-q['elapsed'] for q in base])
    rank=np.argsort(start)
    # First and last release, body of the descent and continuing wear.
    assert len(np.unique(start.round(4)))==9
    k=int(rank[0]);born=start[k];dur=times[k]
    frames=[(str(f),f)for f in (465,470,475,476,480,481,482,484,485,486,487,488,489,490,491,492,493,494,495,501)]
    frames.extend([('drop%02d'%j,born+dur*j/12.)for j in range(13)])
    frames.extend([('rest',born+dur+.16),('later',born+dur+2.43)])
    target=[]
    for lab,f in frames:
        arms=site_at(f);a=[q for q in arms if q['segment']==k]
        target.append(dict(label=lab,frame=round(float(f),7),
            attached=sum(q['progress']==0 for q in arms),aloft=sum(0.<q['progress']<1. for q in arms),landed=sum(q['progress']==1. for q in arms),
            tracked=a[0]if a else None))
        print('READ',lab,round(float(f),4),target[-1]['attached'],target[-1]['landed'],flush=True)
    down=[a['tracked']for a in target if a['label'].startswith('drop')]
    assert len({q['prototype']for q in down})==1
    assert down[0]['progress']<.00015 and down[-1]['progress']>.99985
    assert np.ptp([q['scale']for q in down])<.00004
    stop=target[-2]['tracked'];later=target[-1]['tracked']
    assert np.max(np.abs(np.array(stop['origin'])-later['origin']))<.000005
    assert stop['post']<later['post']
    assert stop['origin'][2]<.098 and down[0]['origin'][2]>5.
    # Release on this site completes before the old aggregate expands.
    bpy.data.objects.remove(t,do_unlink=True)
    return dict(site=558,carrier=o.name,form=int(prop(o.data,'form')[558]),release_frames=start.tolist(),air_times=times.tolist(),
        angle_order_earliest_to_latest=rank.tolist(),segment=k,samples=target)
result={'SHA256':whole,'scope':'Two native Blender poses in years 6 and 25. Counts include all attached and detached segments until they clear. The individual close-up observes one fertile tip in the separate mature survey. The landing check compares positions with assigned resting sites; no mesh collision solver.'}
for sc in (s,p):result[sc.name[:2]]=compare(sc);result[sc.name[:2]]["insertion"]=insertion(sc,74)
result['tracked']=member()
(dest/'flowerproof.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Passed individual tepal and native instance readback')



