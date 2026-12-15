"""A second, nonparented holder for the existing pod mesh.
Only the owner changes; the stalk, rendered surface and transform at the
handoff stay in place. Rotation after separation is a keyed study.
"""
def catcher(o,serial,coll,ports,t):
    c=o.copy();c.animation_data_clear();c.parent=None
    c.hide_viewport=False;c.hide_render=False
    for x in list(c.keys()):del c[x]
    c.name='Grain · spent shell %02d'%serial
    c.rotation_mode='QUATERNION'
    c.matrix_parent_inverse=Matrix.Identity(4)
    c.matrix_world=world(o,t);c.color=field(o,'color',t,o.color)
    c['Grain · husk']=o.name
    c['Grain · cast']=t
    mod=c.modifiers[-1];assert mod.type=='NODES' and o.data==c.data
    mod[ports['Transfer']]=4500.
    assert o.modifiers[-1][ports['Transfer']]==float(t)
    coll.objects.link(c)
    c.update_tag()
    return c
def land_shell(catcher,serial,cam,width,points):
    c=catcher;o=D.objects[c['Grain · husk']]
    rng=random.Random(8147+serial)
    t=int(c['Grain · cast'])
    c.animation_data_create();action=D.actions.new(c.name+' · wind')
    c.animation_data.action=action
    schedules(c,t)
    start,q,size=world(o,t).decompose()
    points=points*np.asarray(size)
    def minz(ori):
        return float((points@np.asarray(ori.to_matrix())[2]).min())
    def heel(ori):
        return .018-minz(ori)
    # Rest the already opened valves on a long edge. The smallest of a
    # handful of plausible non-inverted poses gives the least visible air
    # between the two lips and the plane. This is not a physics simulation.
    axis=V((rng.uniform(-.8,.8),rng.uniform(-.9,.9),.82)).normalized()
    angle=rng.uniform(2.51,5.7)*(-1 if serial%2 else 1.)
    origin=q@V((0.,0.,1.))
    candidates=[]
    for a in range(12):
        estimate=Quaternion(V((0.,0.,1.)),angle)@Quaternion(V((0.,1.,0.)),pi/2)@Quaternion(V((0.,0.,1.)),pi*a/6)
        h=heel(estimate)
        vertical=points@np.asarray(estimate.to_matrix())[2]+h
        candidates.append((float(vertical.mean()),a,estimate))
    lean=min(candidates)[2]
    rest=Quaternion(axis,rng.uniform(-.037,.037))@lean
    duration=round(18.+2.2*sqrt(start.z)+rng.uniform(-1.1,1.1))
    gust=V((rng.uniform(-.214,.274),rng.uniform(-.212,.23),0.))
    gust.x*=1. if abs((cam@(start+gust)).x)<width-.25 else -1.
    finish=start+gust
    touch=Quaternion(axis,.166)@rest
    flight={1:(start.copy(),q.copy(),size),t:(start,q,size)}
    for k in [2,5,9,13,17,duration-2]:
        if k>=duration:continue
        u=k/duration
        r=(Quaternion(axis,angle*u)@q).slerp(touch,fade((u-.52)/.48))
        p=start.lerp(finish,u)
        p.y+=.048*sin(u*2*pi)
        p.z=(1.-u**1.53)*start.z+u**1.53*heel(touch)
        flight[t+k]=(p,r,size)
    at=t+duration
    def land(k,ori,dist,h):
        p=finish+gust*dist;p.z=heel(ori)+h;flight[at+k]=(p,ori,size)
    land(0,touch,0.,0.)
    land(2,Quaternion(axis,-.065)@rest,.056,.0098)
    land(4,rest,.087,0.)
    keypose(c,flight)
    c['Grain · impact']=at;c['Grain · rest']=at+4
