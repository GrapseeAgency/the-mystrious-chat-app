"""Independent measure of leaf abscission in the reopened blend.
Two temporary probes expose point positions immediately before they feed
the original leaf instancers. The output master itself is never written.
"""
import bpy,numpy as np,hashlib,sys,json,time,math,collections
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
path=Path(sys.argv[sys.argv.index('--')+1])
whole=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def ar(v):
    q=np.empty(3*len(v),'f');v.foreach_get('co',q);return q.reshape(-1,3).astype('d')
def prop(v,k):
    a=v.attributes[k].data;q=np.empty(len(a),'f');a.foreach_get('value',q);return q
def fmt(v):return [round(float(x),6) for x in v]
def calendar(y,d):return 1144+(y-2)*365+d
def probe(s,o):
    temp=o.copy();temp.name='Survey • '+o.name
    s.collection.objects.link(temp);temp.hide_render=True
    m=temp.modifiers[0];m.node_group=m.node_group.copy();t=m.node_group
    geo=t.nodes['Bend with branch'].outputs[0]
    for n,title in [('Visible organs','Opening'),('Detach','Fall progress'),('Math.007','Size')]:
        a=t.nodes.new('GeometryNodeStoreNamedAttribute');a.data_type='FLOAT';a.domain='POINT'
        t.links.new(geo,a.inputs['Geometry']);a.inputs['Name'].default_value=title
        t.links.new(t.nodes[n].outputs[0],a.inputs['Value']);geo=a.outputs['Geometry']
    t.links.new(geo,next(n for n in t.nodes if n.type=='GROUP_OUTPUT').inputs[0])
    return temp
def query(dg,o,t):
    m=t.evaluated_get(dg)
    data=m.data;v=ar(data.vertices)
    local=np.array(m.matrix_world)
    coords=v@local[:3,:3].T+local[:3,3]
    flag=prop(data,'Opening')>.5
    dusk=prop(data,'Autumn per blade')
    dry=prop(data,'Fallen tissue')
    velocity=prop(data,'Fall progress')
    size=prop(data,'Size')
    return coords,flag,dusk,dry,velocity,size
def survey(s):
    bpy.context.window.scene=s
    field=s.name.startswith('01');pre='Field / ' if field else 'Profile / ';stem='' if field else 'P / '
    O=[s.objects[stem+'Leaf • living calendar'],s.objects[pre+'Soft terminal leaves']]
    temp=[probe(s,o) for o in O];coverage=[];profiles=[]
    # The mature tree has retired all temporary nursery shoots by year 25.
    for o in O:
        v=o.data
        assert np.all(prop(v,'airborne')==1.)
        release=prop(v,'end');delay=prop(v,'settled delay');clear=prop(v,'return to soil')
        flight=prop(v,'duration cap')
        assert np.all(release+clear<359.) and np.all(delay>flight) and np.all(clear>delay)
        coverage.append(dict(name=o.name,enabled=len(release),max_flight_civil_proxy_days=round(float(max(flight)),4),minimum_hold=float(np.min(delay-flight))))
    max_distance=0.;max_floor_error=0.;visits=0;under=None
    for day in [182,258,272,282,287,293,297,300,304,308,312,318,323,328,335,343,355,365]:
        s.frame_set(calendar(25,day));d=bpy.context.evaluated_depsgraph_get()
        allstats=np.zeros(8,dtype=int)
        arrays=collections.defaultdict(list)
        for it in d.object_instances:
            if it.is_instance and it.object.name.startswith('Blade '):arrays[it.parent.name].append(tuple(it.matrix_world.translation))
        assert set(arrays).issubset({o.name for o in O}),list(arrays)
        for o,t in zip(O,temp):
            xyz,live,amber,age,p,sz=query(d,o,t)
            # In Blender 4.3.2 Instance on Points emits visible sites in input order.
            # Sort lexicographically if a backend uses a different block order.
            real=np.array(arrays[o.name],dtype='d').reshape(-1,3); predicted=xyz[live]
            assert len(real)==len(predicted),(day,o.name,len(real),len(predicted))
            if len(real):
                delta=np.linalg.norm(real-predicted,axis=1)
                if delta.max()>.00002:
                    tree=KDTree(len(predicted))
                    for ix,v in enumerate(predicted):tree.insert(v,ix)
                    tree.balance();delta=np.array([tree.find(v)[2] for v in real])
                assert delta.max()<.00002,(day,o.name,delta.max())
                max_distance=max(max_distance,delta.max());visits+=len(real)
            still=live&(p<.000001)
            free=live&(p>=.000001)&(p<.999999)
            rested=live&(p>=.999999)
            # An endpoint threshold can contribute at most a few microns
            # of the flight. Measure all exactly saturated endpoints.
            pinned=live&(p==1.)
            if np.any(pinned):
                vertical=xyz[pinned,2]-o.matrix_world.translation.z
                error=np.max(abs(vertical-prop(o.data,'rest height')[pinned]))
                max_floor_error=max(max_floor_error,error)
                assert error<.00002,(day,o.name,error)
            allstats+=np.array([live.sum(),still.sum(),free.sum(),rested.sum(),(still&(amber<.15)).sum(),(still&(amber>.64)).sum(),(rested&(age>.7)).sum(),pinned.sum()])
        vals=dict(zip(['total','attached','airborne','landed','attached_low_colour','attached_high_colour','dried_on_ground','saturated_landings'],map(int,allstats)))
        assert vals['total']==sum(vals[x]for x in ('attached','airborne','landed'))
        profiles.append(dict(day=day,frame=calendar(25,day),**vals));print(s.name[:2],profiles[-1],flush=True)
    assert profiles[0]['total']==profiles[0]['attached']==(45624 if field else 29570)
    assert profiles[-1]['total']==0
    assert max(r['airborne'] for r in profiles)>0
    assert max(r['landed'] for r in profiles)>0
    assert any(r['attached_low_colour']>0 and r['attached_high_colour']>0 for r in profiles)
    assert all(x['attached']>=y['attached'] for x,y in zip(profiles,profiles[1:]))
    # Compare identical summer state with a single changed wind-group
    # control in memory. No scene, map or frame is changed on disk.
    s.frame_set(calendar(25,182))
    group=bpy.data.node_groups['Wind • through the crown'];knob=group.nodes['Leaf load • strength'].outputs[0]
    def locations():
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        main=s.objects[stem+'trunk']
        q=ar(main.evaluated_get(dg).data.vertices);below=q[q[:,2]<.12]
        wood=np.concatenate([ar(x.evaluated_get(dg).data.vertices)for x in s.objects if x.get('V67 ID')])
        typ,young=query(dg,O[0],temp[0])[:2]
        return below,wood,typ[young]
    loaded=locations();assert knob.default_value==1.
    knob.default_value=0.;free=locations();knob.default_value=1.
    names=['collar','wood','main_blade_pivots'];movement={}
    for name,u,v in zip(names,loaded,free):
        assert u.shape==v.shape
        dy=(v-u)*1000
        movement[name]=dict(vertices=len(dy),max_lift_mm=round(float(dy[:,2].max()),4),mean_lift_mm=round(float(dy[:,2].mean()),4),peak_xy_diff_mm=round(float(abs(dy[:,:2]).max()),4))
    print('LOAD',s.name[:2],movement,flush=True)
    assert movement['collar']['max_lift_mm']<.02 and movement['wood']['max_lift_mm']>11.
    assert movement['main_blade_pivots']['max_lift_mm']>11.
    if field:
        grass=s.objects['Hummocks • 01 only']
        raw=ar(grass.data.vertices).reshape(-1,5,3);radius=np.linalg.norm(raw[:,0,:2],axis=1)
        measurements=[]
        for yr,day in [(2,78),(2,182),(14,182),(25,182),(25,355)]:
            s.frame_set(calendar(yr,day));view=bpy.context.evaluated_depsgraph_get()
            q=ar(grass.evaluated_get(view).data.vertices).reshape(-1,5,3)
            err=np.max(abs(q[:,:2]-raw[:,:2]));assert err<1e-6
            def heights(a,b):
                h=q[(radius>=a)&(radius<b),4,2]-raw[(radius>=a)&(radius<b),0,2]
                return np.round(1000*np.percentile(h,[25,50,95]),3).tolist()
            measurements.append(dict(year=yr,day=day,max_foot_error_mm=1000.*float(err),near_under_40cm=heights(0.,.40),middle_90_to_180cm=heights(.9,1.8),outside_6m=heights(6.,30.)))
        assert measurements[3]['middle_90_to_180cm'][1]<measurements[1]['middle_90_to_180cm'][1]
        under=dict(n=len(raw),height_mm_percentiles=[25,50,95],measurements=measurements)
    for t in temp:bpy.data.objects.remove(t,do_unlink=True)
    return dict(samples=profiles,flight_channels=coverage,compared_origins=visits,largest_pivot_distance_mm=round(float(max_distance)*1000.,7),largest_floor_height_error_mm=round(float(max_floor_error)*1000.,7),branch_load=movement,meadow=under)
result=dict(SHA256=whole,scope='18 measured dates of year 25 in each view. Flight classification is by Detach 0…1 and 1e-6 endpoint tolerance. All leaf origins were checked against the point stream entering the instancer. Fully saturated landings checked against the local rest-height attribute, not grass collision. Load is a separate same-frame read of the published tree with an in-memory switch disabled; no copy is saved. Colour is the attribute driving the shader, not a read of rendered pixels.')
for name in ('01','04'):result[name]=survey(next(x for x in bpy.data.scenes if x.name.startswith(name)))
(path/'abscission.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')



