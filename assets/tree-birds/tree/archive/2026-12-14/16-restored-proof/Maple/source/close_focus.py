"""Native close observation optics over real sockets. No crop or duplicate specimen."""
from first_green_utils import *
from mathutils import Matrix,Euler
from leader import ring_positions
import math,json
Y=V((0.,1.,0.));Z=V((0.,0.,1.))
def blend_at(v,start,stop):
    a=max(.0,min(1.,(v-start)/(stop-start)))
    return a*a*(3.-2.*a)
def unit(ang):return Euler(tuple(map(float,ang)))
def cam(folder,label,front,aim,width,lens=95.,fnum=90.,offset=0.):
    c=D.cameras.new(label);c.lens=lens;c.clip_start=.00013;c.clip_end=65.
    c.dof.use_dof=True;c.dof.aperture_blades=9;c.dof.aperture_fstop=fnum
    d=width*lens/36.;c.dof.focus_distance=d+offset
    a=D.objects.new(label,c);folder.objects.link(a)
    a.rotation_mode='QUATERNION';a.rotation_quaternion=(-front).to_track_quat('-Z','Y')
    a.location=front*d+aim;return a
def pin(folder,cs,name,p,ob):
    o=obj(folder,name,[p],[],[])
    wind=next(m for m in ob.modifiers if m.type=='LATTICE')
    h=o.modifiers.new('The same wind as the socket','LATTICE');h.object=wind.object;h.strength=wind.strength
    for c in cs:
        c.parent=o;c.parent_type='VERTEX';c.parent_vertices=(0,0,0)
        c.matrix_parent_inverse=Matrix.Identity(4)
    return o
def dynamic(c,front,views):
    focus=c.data.dof
    poses=[(a,w*c.data.lens/36.,p,n)for a,w,p,n in views]
    keys(c,'location',[(a,p+front*d)for a,d,p,n in poses])
    keys(focus,'focus_distance',[(a,d)for a,d,p,n in poses])
    keys(focus,'aperture_fstop',[(a,n)for a,d,p,n in poses])
def bud_lens(s,C,idx,front):
    s.frame_set(2693)
    o=D.objects['Acer | cohort stations 4']
    assert read(o,'bud_mask')[idx]==1. and read(o,'last_flush')[idx]>910
    rest=unit(read(o,'rest_facing')[idx]);br=unit(read(o,'bud_facing')[idx]).to_matrix()@Z
    chord=float(read(o,'chord_m')[idx]);start=2649.+float(read(o,'bud_break')[idx])
    p=V(ring_positions(o)[idx]);front=V(front).normalized()
    tmp=rest.copy();tmp.x+=.67
    up=((tmp.to_matrix()@Y).rotation_difference(br)@tmp.to_quaternion()).to_euler('XYZ',tmp)
    c=cam(C,'AD · A bud and the palm within',front,V((0,0,0)),.014,95.,185.)
    fixed=cam(C,'AH · One leaf through the year',front,(rest.to_matrix()@Y)*chord*.40,.128,87.,49.)
    pin(C,[c,fixed],'First green | observation at the base of the bud',p,o)
    c['socket']=idx;c['rest_chord']=chord;c['break']=start;c['front']=front[:]
    views=[]
    for d in range(-16,55):
        t=d+start;progress=blend_at(d,0.,21.);opening=blend_at(d,3.,14.1)
        dip=.286*blend_at(d,6.,14.)*(1.-blend_at(d,14.,28.))
        down=rest.copy();down.x+=.8*(1.-blend_at(d,.0,20.))-dip
        now=Euler(tuple(a+opening*(b-a) for a,b in zip(up,down)))
        aim=br*.00143*(1.-progress)+(now.to_matrix()@Y)*(.47*progress*chord)
        w=.01165+(1.992*chord-.01165)*blend_at(d,-.6,21.1)
        views.append((t,w,aim,201.*.01165/w+26.))
    dynamic(c,front,views)
    print('EYE AD',idx,c['break'],chord,flush=True)
    D.texts.new('First green | lens record').from_string(json.dumps(dict(idx=idx,front=front[:],start=start,chord=chord)))
    return c
def floret(s,C):
    s.frame_set(2486)
    seat=D.objects['Stigma seat 07/00'];flower=D.objects['Calyx 07/00']
    norm=(flower.matrix_world.to_quaternion()@Z).normalized()
    low=V((-.366,.211,-.906))
    front=(norm*.775+low*.366+V((.045,.172,.014))).normalized()
    c=cam(C,'AG · The nectar ring',front,norm*.0012,.01186,102.,181.)
    h=c.constraints.new('COPY_LOCATION');h.use_offset=True;h.target=seat
    c['socket']=seat.name;c['front']=front[:]
    print('EYE AG',tuple(front),flush=True)
    return c
def overview(s,C,book):
    s.frame_set(2719)
    o=D.objects[book['stem']];de=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(de)
    pts=np.empty(len(ev.data.vertices)*3,'f');ev.data.vertices.foreach_get('co',pts)
    centers=pts.reshape(-1,book['ring_count'],8,3).mean(2)
    p=read(o,'fg_base')[::book['width']*book['ring_count']]
    options=[]
    for j,q in enumerate(book['points']):
        if not q['on_leader'] or q['span']<.205:continue
        a=V(centers[j,0]);b=V(centers[j,-1]);v=(b-a).normalized()
        r=V((a.x,a.y,0.));r.normalize()
        if abs(v.z)>.926:continue
        eye=v.cross(Z).normalized()
        if eye.dot(r)<0.:eye.negate()
        front=(eye*.855+.33*r+.316*Z-v*.124).normalized()
        front=(front-v*.76*front.dot(v)).normalized()
        delta=centers[:,-1]-np.asarray(b)
        reach=np.linalg.norm(delta,axis=1);reach[j]=10.
        sep=reach.min();exposed=front.dot(r)
        score=.87*exposed+.88*min(.332,sep)+.293*a.z+.127*b.xy.length+.063*(-b.y)+.64*v.z+.24*(b-a).length
        cost=0
        for at in (.12,.42,.8,1.):
            q0=np.asarray(a.lerp(b,at))
            depth=(centers.reshape(-1,3)-q0)@np.asarray(front)
            nearby=(depth>.052)&(depth<.97)
            if nearby.any():
                rp=centers.reshape(-1,3)[nearby]-q0-np.outer(depth[nearby],front)
                cost+=np.exp(-np.sum(rp*rp,axis=1)/.0125).sum()/15.
        score-=.29*cost
        score+=.063*(q['start']-2659)+.025*(q['duration']-42.)
        options.append((float(score),j,front,a,b))
    options.sort(reverse=True,key=lambda x:x[0]);assert options
    print('SIGHTLINES',[(round(x,5),i) for x,i,*_ in options[:6]],flush=True)
    _,j,front,a,b=options[0]
    q=book['points'][j]
    # A low view against sky leaves the extension readable through the
    # crowded crown; AF stays above the tip to see the opposite blades.
    top_front=front.copy()
    v=(b-a).normalized()
    eye=v.cross(Z).normalized()
    if eye.dot(a)<0.:eye.negate()
    front=(eye-.694*Z+V((a.x,a.y,0.)).normalized()*.05).normalized()
    front=(front-v*front.dot(v)).normalized()
    w=.148+1.07*(b-a).length
    base=V(p[j])
    c=cam(C,'AE · At the far end of the branch',front,(b-a)*.482,w,81.,16.)
    pin(C,[c],'First green | observation at the bud scar',base,o)
    c['width']=w;c['axis']=j;c['front']=front[:]
    cfg=dict(base=base[:],front=front[:],aim=((b-a)*.482)[:],width=w,start=q['start'],duration=q['duration'])
    D.texts.new('First green | branch optics').from_string(json.dumps(cfg))
    near=(top_front+Z*.327).normalized()
    top=cam(C,'AF · The uppermost pair',near,V((.0,.0,-.006)),.138,87.,63.)
    ix=q['first_vertex']+book['width']*(book['ring_count']-1)
    top.parent=o;top.parent_type='VERTEX';top.parent_vertices=(ix,ix,ix)
    top.matrix_parent_inverse=Matrix.Identity(4)
    top['axis']=j;top['from_ring_vertex']=ix
    s['fg_line']=j
    print('EYE AE',j,q['start'],q['duration'],a,b,w,flush=True)
def existing_arm(C,cfg):
    c=cam(C,'AE · At the far end of the branch',V(cfg['front']),V(cfg['aim']),cfg['width'],81.,16.)
    pin(C,[c],'First green | observation at the bud scar',V(cfg['base']),D.objects['Acer | annual wood 4'])
    return c
def optics(s,book):
    C=D.collections.new('25 | First green · the bud, the shoot and the flower')
    s.collection.children.link(C)
    s['fg_bud']=8094
    bud_lens(s,C,s['fg_bud'],[.6794757,-.2342657,.695293])
    floret(s,C);overview(s,C,book)
    cam(C,'AI · Silver at the junction',V((.128,-.974,.185)).normalized(),V((-.046,-.012,.318)),.303,88.,24.,-.097)

