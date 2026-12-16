"""Native key poses for the first root, hooked shoot and inherited leaf sockets."""
from first_green_utils import *
from mathutils import Matrix,Quaternion
import math,hashlib
NS='Where the Wing Fell | '
Z=V((0.,0.,1.));X=V((1.,0.,0.));Y=V((0.,1.,0.))
POSES=(1,10,14,18,22,28,33,38,43,48,54,59,64,69,75,82,89,96,104,112,120,128,136,144,151,160,168)
FINAL=168
PROFILE=[(1,.0001),(14,.0004),(26,.0017),(33,.006),(38,.017),(43,.032),(54,.045),(64,.059),(75,.083),(82,.112),
         (89,.144),(96,.188),(104,.243),(112,.296),(120,.347),(128,.385),(136,.414),(147,.465),(160,1.)]
def eased(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)
def transition(t,a,b):
    return eased((t-a)/(b-a))
def state(t,points):
    if t<=points[0][0]:return points[0][1]
    for (a,v),(b,w) in zip(points,points[1:]):
        if a<t<=b:return v+(w-v)*transition(t,a,b)
    return points[-1][1]
def vis(o,birth,death=None):
    for k in ('hide_viewport','hide_render'):
        rows=[(1,birth>1),(birth-1,True),(birth,False)] if birth>1 else [(1,False)]
        if death is not None:rows +=[(death,False),(death+1,True)]
        for t,v in rows:
            setattr(o,k,v);o.keyframe_insert(data_path=k,frame=t)
def keys_shape(o,series):
    first=series[0][1]
    base=o.shape_key_add(name='Actual start of the study',from_mix=False)
    base.data.foreach_set('co',np.asarray(first,dtype='f').ravel())
    for idx,(time,xyz) in enumerate(series[1:],1):
        a=o.shape_key_add(name='Visible phase · %03d'%time,from_mix=False)
        a.data.foreach_set('co',np.asarray(xyz,dtype='f').ravel())
        p=series[idx-1][0]
        if idx+1==len(series):points=[(p,0.),(time,1.)]
        else:points=[(p,0.),(time,1.),(series[idx+1][0],0.)]
        keys(a,'value',points)
def points_world(ob):
    p=ob.data;v=np.empty(3*len(p.vertices),'f');p.vertices.foreach_get('co',v)
    t=np.asarray(ob.matrix_world,dtype='d')
    return v.reshape(-1,3).astype('d')@t[:3,:3].T+t[:3,3]
def hash_points(p):
    return hashlib.sha256(np.asarray(p,dtype='<f4').tobytes()).hexdigest()
def mature_material(mat,as_stem=False):
    copy=mat.copy();copy.name=NS+mat.name
    if not copy.use_nodes:return copy
    g=copy.node_tree
    if g.animation_data:g.animation_data_clear()
    if not as_stem:return copy
    phase=new(g,'ShaderNodeValue','Tender shoot becomes its inherited cortex',-801,-5015)
    keys(phase.outputs[0],'default_value',[(1,1.),(38,1.),(63,.67),(101,.39),(137,.11),(160,0.)])
    for j,n in enumerate([k for k in list(g.nodes) if k.type=='BSDF_PRINCIPLED' and k.outputs[0].is_linked]):
        c=n.inputs[0];prior=c.links[0].from_socket if c.is_linked else tuple(c.default_value)
        mix=blend(g,phase.outputs[0],prior,(.223,.061,.027,1.),'Red green before the first bark',-512,-4999-355*j)
        attach(g,n,0,mix)
    return copy
def between_rings(P,u):
    i=u*(len(P)-1);a=min(len(P)-2,max(0,int(i)));f=i-a
    return (P[a]*(1.-f)+P[a+1]*f)
def locate(p,line):
    q=line[:-1];z=line[1:]-q;f=np.clip(((p-q)*z).sum(1)/np.maximum(1e-14,(z*z).sum(1)),0.,1.)
    a=q+f[:,None]*z
    err=np.linalg.norm(a-p,axis=1)
    i=int(err.argmin());return ((i+f[i])/(len(line)-1),a[i],float(err[i]))
def earliest_stems(scene,origin,wood,dg):
    main=D.objects['Wood '+scene['tree_root_id']]
    tags={}
    for w in D.collections['Source woody axes'].objects:
        if not w.hide_render and w.type=='MESH':
            o=w.evaluated_get(dg);actual=points_world(o)
            assert len(actual)%16==0 and len(actual)>16
            tags[w.name]=dict(original=w,source=o,co=actual,ring=actual.reshape(-1,16,3).mean(1))
    assert len(tags)==7 and main.name in tags
    base=tags[main.name]['ring'][0].copy()
    def height(t):return state(t,PROFILE)+base[2]
    def coordinate(p,t):
        z=max(0.,float(p[2]-base[2]));u=min(1.,z/max(.004,height(t)-base[2]))
        # The hypocotyl unbends as the seed leaves rise. The bend falls
        # away continuously before the original woody shape begins.
        hook=transition(t,28,43)*(1.-transition(t,45,70))
        return p+np.array([.022*hook*u*u,-.009*hook*u*u,.0033*hook*math.sin(math.pi*u)-.021*hook*u**4])
    forest0={}
    mats={}
    for name,entry in tags.items():
        original=entry['original'];p=entry['co'];ring=entry['ring'];q=entry['source']
        source_mat=q.data.materials[0]
        if source_mat.name not in mats:mats[source_mat.name]=mature_material(source_mat,True)
        creates=[]
        for t in POSES:
            ext=max(1.e-4,float(ring[-1,2]-ring[0,2]))
            a=np.clip((height(t)-ring[0,2])/max(ext,.015),.002,1.)
            if t>=160:a=1.
            centres=np.stack([coordinate(between_rings(ring,a*u),t)for u in np.linspace(0,1,len(ring))])
            radial=p.reshape(len(ring),16,3)-ring[:,None,:]
            gain=.21+.79*transition(t,31,149)
            if t>=160:xyz=p.copy()
            else:
                xyz=np.zeros_like(radial)
                for i in range(len(ring)):
                    lo=max(0,i-1);hi=min(len(ring)-1,i+1)
                    v0=V(ring[hi]-ring[lo]);v1=V(centres[hi]-centres[lo])
                    if v0.length<1.e-8 or v1.length<1.e-8:r=Quaternion((1.,0.,0.,0.))
                    else:r=v0.rotation_difference(v1)
                    xyz[i]=centres[i]+np.array([list(r@V(v*gain))for v in radial[i]])
                xyz=xyz.reshape(-1,3)
            creates.append((t,xyz))
        k=NS+'Inherited shaft '+name[5:]
        stage=obj(wood,k,creates[0][1],[poly.vertices[:]for poly in q.data.polygons],[mats[source_mat.name]])
        stage['source_object']=name
        stage['source_pose_sha256']=hash_points(p)
        keys_shape(stage,creates)
        t0=29 if name==main.name else next(t for t in range(29,152)if height(t)>ring[0,2]+.001)
        vis(stage,t0)
        forest0[name]=dict(o=stage,frame0=t0,poses={f:xy.reshape(-1,16,3).mean(1)for f,xy in creates},rest=ring,source_sha=hash_points(p),vertices=len(p))
    return base,tags,forest0,height,main.name
def leaf_parts(scene,flower,tags,stems,dg):
    seen=[]
    for q in dg.object_instances:
        if not q.is_instance or not q.parent or not q.object.name.startswith('Leaf ·'):continue
        m=q.matrix_world.copy()
        p=np.array(m.translation)
        a=min((locate(p,k['ring'])+(name,)for name,k in tags.items()),key=lambda o:o[2])
        seen.append(dict(m=m,rank=(round(float(p[2]),4),float(p[0]),float(p[1])),root=a,source=q.object.original.name,
            persistent=tuple(int(d)for d in q.persistent_id[:2]),host=q.parent.original.name))
    assert len(seen)==10
    seen.sort(key=lambda a:a['rank'])
    baked={};mats={};ordered=[]
    for i,a in enumerate(seen):
        n=a['source'];src=D.objects[n].evaluated_get(dg);m=a['m'];u,centre,off,tube=a['root']
        if n not in baked:
            mesh=D.meshes.new_from_object(src,preserve_all_data_layers=True,depsgraph=dg)
            assert len(mesh.vertices)==3965,(n,len(mesh.vertices))
            for j,k in enumerate(list(mesh.materials)):
                if k.name not in mats:mats[k.name]=mature_material(k)
                mesh.materials[j]=mats[k.name]
            baked[n]=mesh
        ob=D.objects.new(NS+'True leaf %02d'%i,baked[n]);flower.objects.link(ob)
        ob['inherited_variant']=n;ob['parent_host']=a['host'];ob['instance_pid']=a['persistent']
        ob['source_world_matrix']=[z for row in m for z in row];ob.rotation_mode='QUATERNION'
        loc,rot,size=m.decompose()
        o0=stems[tube]['frame0'];birth=max(o0+2,(84,84,99,99,104,104,117,117,132,132)[i])
        for f in sorted(set(POSES)|{birth}):
            row=stems[tube]['poses'];t0=max([t for t in row if t<=f]);t1=min([t for t in row if t>=f])
            q=row[t0] if t0==t1 else row[t0]*(1.-(f-t0)/(t1-t0))+row[t1]*((f-t0)/(t1-t0))
            feel=between_rings(q,u);radius=.21+.79*transition(f,31,149)
            point=V(feel+(np.array(loc)-centre)*radius)
            rise=transition(f,birth-1,birth+16)
            tilt=Quaternion(X,(1.-rise)*(.94+.12*math.sin(i)))
            ob.location=point if f<160 else loc
            ob.rotation_quaternion=(rot@tilt)if f<160 else rot
            ob.scale=size*(.08+.92*rise) if f<160 else size
            for k in ('location','rotation_quaternion','scale'):ob.keyframe_insert(data_path=k,frame=f)
        vis(ob,birth)
        ordered.append(dict(name=ob.name,first=birth,variant=n,asset_host=a['host'],asset_index=list(a['persistent']),shaft=tube,
                           source_matrix=[list(k)for k in a['m']],axis_fraction=u,seating_distance_m=off,vertices=len(ob.data.vertices)))
    return ordered
def tube_edges(n,k):
    faces=[]
    for i in range(n-1):
        a=i*k;b=(i+1)*k
        for j in range(k):r=(j+1)%k;faces.append((a+j,a+r,b+r,b+j))
    faces.extend([tuple(reversed(range(k))),tuple(range((n-1)*k,n*k))])
    return faces
def sweep(curve,thick,n,k):
    p=[V(curve(u/(n-1)))for u in range(n)]
    q=[]
    for i,pt in enumerate(p):
        y=(p[min(n-1,i+1)]-p[max(0,i-1)]).normalized()
        x=y.cross(Y if abs(y.y)<.93 else X).normalized();z=y.cross(x)
        w=thick(i/(n-1))
        for j in range(k):
            theta=2.*math.pi*j/k;q.append(pt+w*(x*math.cos(theta)+z*math.sin(theta)))
    return q
def root_family(folder,base,material):
    # Path in absolute depth, so a lateral does not slide as the radicle lengthens.
    def tap(d):
        return V((base[0]+.143*d*math.sin(12*d)+.0014*math.sin(39*d),
                  base[1]-.096*d*math.sin(15*d)+.0018*math.sin(24*d),base[2]-d))
    def length(t):return state(t,[(1,.0001),(12,.00018),(14,.0015),(20,.0081),(26,.017),(39,.037),(56,.052),(78,.087),(108,.132),(144,.169),(168,.184)])
    actors=[]
    root=NS+'The primary root'
    frames=[]
    for f in POSES:
        p=sweep(lambda u:tap(length(f)*u),lambda u:(.000924+.00112*transition(f,51,150))*(.067+.933*(1-u)**.78),23,8)
        frames.append((f,p))
    o=obj(folder,root,frames[0][1],tube_edges(23,8),[material]);vis(o,13)
    keys_shape(o,frames)
    for n,d in enumerate([.012,.020,.026,.034,.042,.051,.067,.085,.111,.134]):
        birth=next(f for f in range(16,148)if length(f)>=d+.004)+6+n%3
        site=tap(d);w=.013+.017*(.5+.5*math.sin(n*2.61))+.021*math.cos(n*.321)**2
        theta=2.4+n*2.399
        stop=V((math.cos(theta),math.sin(theta),0.))
        group=[]
        for f in sorted(set(POSES)|{birth}):
            v=max(.013,transition(f,birth-3,birth+33+n*2))*w
            geometry=sweep(lambda u:site+stop*v*u+Z*(-.71*v*u*u),lambda u:(.00034+.00029*transition(f,birth,birth+43))*(.14+.86*(1-u)),11,6)
            group.append((f,geometry))
        a=obj(folder,NS+'Side root %02d'%n,group[0][1],tube_edges(11,6),[material])
        a['fixed_parent_depth_m']=d;vis(a,birth);keys_shape(a,group)
        actors.append(dict(name=a.name,birth=birth,depth=d,anchor=list(site),nominal_length=w))
    o['depth_schedule']=[length(f)for f in POSES];o['root_socket_world']=base[:]
    return o.name,actors,length
