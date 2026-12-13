"""Edit the pinned day-1800 .blend in place in memory. Save a different file.
Blender 4.3.2 --disable-autoexec; all animation is baked as curves or node fields."""
import bpy,sys,os,json,math,random,hashlib
from pathlib import Path
from collections import defaultdict, Counter
from mathutils import Matrix,Vector,Quaternion
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from branching import *
from maple_nodes import *
args=sys.argv[sys.argv.index('--')+1:]
pose,dest=map(lambda s:Path(s).resolve(),args[:2])
assert dest!=Path(bpy.data.filepath).resolve()
ref='a9f05a7bcb24dff799af4225261fa998e4dcca70600d99048189483dc8d3d2e7'
assert hashlib.sha256(pose.read_bytes()).hexdigest()==ref,'Incorrect source pose. Use the pinned replay.'
doc=json.loads(pose.read_text());s=bpy.context.scene
assert s['source_day']==1800 and len(bpy.data.collections['Editable leaf organs'].objects)==3678
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
def log(*a):print('MAPLE:',*a,flush=True)
def col(label,link=True):
    c=bpy.data.collections.new(label)
    if link:s.collection.children.link(c)
    return c
def simplemesh(c,name,P,F,mats,sm=True):
    me=bpy.data.meshes.new(name);me.from_pydata(P,[],F);me.update()
    for m in mats:me.materials.append(m)
    if sm and len(F):me.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=np.bool_))
    obj=bpy.data.objects.new(name,me);c.objects.link(obj);return obj
def key(o,name,verts):
    k=o.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.asarray(verts,dtype='f').ravel());return k
def shared_curve(k,seq):
    set_curve(k,'value',seq)
    return k.id_data.animation_data.action
def bind(k,action):
    k.id_data.animation_data_create();k.id_data.animation_data.action=action
def linkmod(o,gn):
    mod=o.modifiers.new('Growth · stations and cohorts','NODES');mod.node_group=gn
s.frame_start=1;s.frame_end=FINAL;s.render.fps=24
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for i,(f,l) in enumerate([(1,'D1800 | original crown'),(81,'First autumn'),(115,'Dormancy'),(152,'Flush I'),(203,'Young summer'),(332,'Flush II'),(390,'Open crown'),(514,'Flush III'),(577,'Spreading'),(686,'Flush IV'),(752,'Full summer'),(794,'Gold'),(803,'Vermilion'),(815,'Release'),(837,'Winter'),(869,'Reopening buds'),(941,'Renewal')]):
    s.timeline_markers.new(l,frame=f)
s.name='Maple | Garden • 1800 → renewal'
s['based_on']='GrapseeAgency/the-mystrious-chat-app cf183ac9dfa7dafa67983e1ce06a2c3799b121d6 · continuation/rebuild.sh 1800'
s['pose1800_sha256']=ref
s['study_scope']='Editable synthetic continuation. Dates compress seasons; no botanical age, collision-free motion, animal load or Profile qualification.'
s['calendar']='Frame 1 = original day 1800; spring at 129 then every 180 frames. Four additional wood flushes, then spring renewal.'
s['date_offset']=1799
s['year_length']=180
s['tree_root_id']='1c73bbb2b483902c68e1709e'
wood={o['source_organ_id']:o for o in bpy.data.collections['Source woody axes'].objects}
leaves=list(bpy.data.collections['Editable leaf organs'].objects)
old_by_id={l['id']:l for l in doc['leaves']}
age=[(1,0),(129,0),(152,.037),(198,.185),(236,.217),(309,.217),(333,.259),(390,.425),(418,.458),(489,.458),(516,.506),(570,.698),(600,.735),(669,.735),(700,.797),(754,.974),(780,1),(FINAL,1)]
bark=next(iter(wood.values())).data.materials[0]
lamina=leaves[0].data.materials[0]
budmat=next(m for m in bpy.data.materials if m.name.startswith('Natural bud'))
cbranch=col('05 | Annual extensions · four flushes')
cfo=col('06 | Leaf stations · select by point')
proto=col('07 | Inherited leaf palette · hidden in scene',False)
coBud=col('08 | Copper bud prototype',False)
R=random.Random(93731)
A=Renewal(doc);W=A.W
assert set(W)==set(wood)
log('Graph',A.report())
# The exact mesh already inside the day-1800 file is reused as a local palette.
lib={}
for o in leaves:
    name=o.data.name
    typ=int(name.split()[2])
    if typ not in lib or o['source_area_q']>lib[typ]['source_area_q']:lib[typ]=o
assert len(lib)==19
bounds={}
for typ in sorted(lib):
    mesh=lib[typ].data.copy()
    ob=bpy.data.objects.new('Leaf · seven lobes · %02d'%typ,mesh);proto.objects.link(ob)
    ob['inherited_from']=lib[typ]['source_organ_id']
    keys=mesh.shape_keys.key_blocks
    set_curve(keys['Membrane unfolds'],'value',seasonal([(0,1),(10,.9),(22,.27),(36,0),(179,0)]))
    set_curve(keys['Seasonal curl'],'value',seasonal([(0,.13),(33,0),(118,0),(144,.27),(162,.52),(179,.56)]))
    set_curve(keys['Midrib flex'],'value',[(f,.12+.10*sin(.216*f+typ)) for f in range(0,FINAL+8,5)])
    keys['Blade edge'].value=.17+.08*sin(typ)
    verts=np.array([v.co[:] for v in mesh.vertices[:526]])
    lo,hi=verts.min(0),verts.max(0);bounds[typ]=(Vector((lo+hi)*.5),Vector((hi-lo)*.50))
P=[(0,0,-.001)]
for j,(z,r) in enumerate([(.0005,.00155),(.0026,.00188),(.004,.0011)]):
    P.extend((r*cos(i*pi/4),r*sin(i*pi/4),z) for i in range(8))
P.append((0,0,.0068))
F=[(0,1+(i+1)%8,1+i) for i in range(8)]+[(17+i,17+(i+1)%8,25) for i in range(8)]
for j in [1,9]:
    for i in range(8):
        a=j+i;b=j+(i+1)%8;F.append((a,b,b+8,a+8))
bud=simplemesh(coBud,'Bud | axillary scale',P,F,[budmat])
gn=annual_instances(proto,bud)
colors(lamina,bark,s)
log('Node groups ready')
# Increase ring radii on the actual source meshes; all bases/IDs, branch axes,
# original leaf transforms and shared end rings stay in the same coordinate space.
ends={};grow_action=None
for k,w in W.items():
    ob=wood[k];me=ob.data;V=np.empty((len(me.vertices),3),dtype=np.float32);me.vertices.foreach_get('co',V.ravel())
    B=V.reshape(-1,16,3);M=B.copy()
    assert len(B)==len(w['rings'])
    for i,(r,rad) in enumerate(zip(w['rings'],A.radii[k])):
        center=V.dtype.type(world(r['centerM'])-ob.location)
        if i==0 and w['along']==1 and w['parentId'] in ends:
            M[i]=ends[w['parentId']]-np.asarray(ob.location);continue
        radial=B[i]-center;length=np.maximum(1.e-10,np.linalg.norm(radial,axis=1))
        if np.max(length)<1.e-7:continue
        fluting=.012 if rad<.003 else .024 if rad<.05 else .036
        theta=np.arctan2(radial[:,1],radial[:,0])
        z=r['centerM'][1];grooves=(1.+fluting*np.sin(5*theta+3*z)+fluting*.60*np.cos(3*theta-1.2*z))
        if z<.23 and rad>.06:grooves+=.074*np.cos(6*theta+.5)*math.exp(-z*9)
        M[i]=center+radial*(np.maximum(length,rad*grooves)/length)[:,None]
    ends[k]=M[-1].copy()+np.asarray(ob.location)
    ob.shape_key_add(name='Basis',from_mix=False)
    key1=key(ob,'Annual cambium',M)
    if not grow_action:grow_action=shared_curve(key1,age);grow_action.name='Annual cambium | four growth windows'
    else:bind(key1,grow_action)
    ob['full_collar_m']=A.radii[k][0]
log('Inherited cambium',len(W))
# Small channels remain indexed on the source. No parent graph surgery.
for o in leaves:
    p=o.location.copy();q=o.rotation_quaternion.copy();sc=o.scale.copy()
    fall=R.uniform(85.8,103.4);duration=R.uniform(6.1,12.4)
    keep=R.uniform(.1,1.)<.12;drift=Vector((R.uniform(-.26,.82),R.uniform(-.40,.43),0))
    landing=Vector((p.x+drift.x,p.y+drift.y,.008+R.random()*.009))
    mid=p.lerp(landing,.42)+Vector((.12*R.uniform(-1,1),.15*R.uniform(-1,1),.016))
    via=q@Quaternion(Vector((1,.15,.33)),R.uniform(-1.45,1.45))
    ql=Quaternion(Z,R.uniform(-pi,pi))
    set_curve(o,'location',[(1,p),(fall,p),(fall+duration*.48,mid),(fall+duration,landing)])
    set_curve(o,'rotation_quaternion',[(1,q),(fall,q),(fall+duration*.48,via),(fall+duration,ql)])
    death=125. if keep else fall+duration
    set_curve(o,'scale',[(1,sc),(death,sc),(death+3,(0.,)*3)])
    set_curve(o,'hide_render',[(1,False),(death+3,True)],kind='CONSTANT')
    set_curve(o,'hide_viewport',[(1,False),(death+3,True)],kind='CONSTANT')
    o['release_frame']=fall
s.frame_set(1)  # Read the original socket locations, sizes and facing, not the litter pose.
log('Day-1800 leaves',len(leaves))

def make_tracks(o,Y,T,yr):
    # Growth and wood deposition are separate keys. Both the physical sockets
    # and their parent cross-sections have the same two curves in each flush.
    o.shape_key_add(name='Basis',from_mix=False)
    if yr==0:
        k=key(o,'Annual cambium',T);bind(k,grow_action);return
    first=SPRINGS[yr-1];ext=key(o,'Open internodes',Y);thick=key(o,'Layer secondary wood',T);thick.relative_key=ext
    set_curve(ext,'value',[(first,0),(first+6,.025),(first+23,.31),(first+43,.79),(first+64,1)])
    seq=[(first+40,0)]
    for x in range(yr-1,4):
        a=SPRINGS[x];t=1./(5-yr)
        seq += [(a+64,(x-(yr-1)+.49)*t),(a+104,(x-(yr-1)+1)*t)]
        if x<3:seq.append((a+188,(x-(yr-1)+1)*t))
    set_curve(thick,'value',seq)

class ShootLayer:
    def __init__(self):
        self.B=[];self.Y=[];self.T=[];self.F=[];self.parents=[];self.ids=[]
    def add(self,idx,p,rr,width=8,root=False):
        start=len(self.B);Y=self.Y;T=self.T;B=self.B;F=self.F
        prior=None
        for j,c in enumerate(p):
            axis=(p[min(j+1,len(p)-1)]-p[max(j-1,0)]).normalized()
            if prior is None:
                prior=(axis.cross(Z) if abs(axis.z)<.98 else axis.cross(Vector((0,1,0)))).normalized()
            u=(prior-axis*prior.dot(axis)).normalized();v=axis.cross(u);prior=u
            for i in range(width):
                theta=i*math.tau/width;radial=u*cos(theta)+v*sin(theta)
                if root:radial.z*=1.12
                B.append(p[0][:]);Y.append((c+radial*rr[j]*(.53 if not root else .55))[:]);T.append((c+radial*rr[j])[:])
                if j:
                    a=start+width*(j-1)+i;b=start+width*(j-1)+(i+1)%width
                    F.append((a,b,b+width,a+width))
        F.extend([tuple(reversed(range(start,start+width))),tuple(range(len(B)-width,len(B)))])
        self.ids.extend([idx]*(len(B)-start))
    def finish(self,yr):
        o=simplemesh(cbranch,'Acer | annual wood %d'%yr,self.B,self.F,[bark])
        a=o.data.attributes.new(name='shoot_id',type='INT',domain='POINT')
        a.data.foreach_set('value',np.array(self.ids,dtype=np.int32))
        make_tracks(o,self.Y,self.T,yr)
        return o

# Modest irregular basal flares vanishing gradually into the existing loam.
basal=ShootLayer()
for i in range(8):
    a=i*pi/4+R.uniform(-.17,.17);D=Vector((cos(a),sin(a),0));side=D.cross(Z)
    L=R.uniform(.36,.72);r=R.uniform(.048,.091);P=[];rr=[]
    for j in range(13):
        t=j/12
        P.append(D*(L*t)+side*(.028*sin(t*7)+.06*t*t)+Z*(.074*math.exp(-t*5)-.046*t+.006*sin(t*13)))
        rr.append(.003+r*(1-t)**2)
    basal.add(-i-1,P,rr,12,True)
rootobj=simplemesh(cbranch,'Acer | buttress roots · 8 buried tips',basal.B,basal.F,[bark])
make_tracks(rootobj,basal.Y,basal.T,0)

class Cohort:
    def __init__(self):
        self.B=[];self.Y=[];self.T=[];self.attrs=defaultdict(list)
    def add(self,shoot,base,young,final,quat,L,typ,baxis,yr,facing):
        first=SPRINGS[max(0,yr-1)]
        self.B.append(base[:]);self.Y.append(young[:]);self.T.append(final[:])
        reach=R.uniform(.1,.96)
        # Deeper foliage gradually retires after several seasons in shade.
        life=R.choices([2,3,5],[.18,.36,.46])[0] if yr<3 else 5
        until=first+life*180
        if yr==0 and final.z<1.12:until=first+180*R.choice([1,2,2,3])
        rot=quat.to_euler(); land=(R.uniform(-.095,.095),R.uniform(-.19,.19),rot.z+R.uniform(-2.1,2.1))
        data=dict(first_flush=first-.5,last_flush=until-.5,bud_break=R.uniform(1,13)+(0. if yr==0 else 3.),
                 abscission=R.uniform(137.,153.4),float_days=R.uniform(6.0,11.7),rest_facing=tuple(rot),
                 sway=R.uniform(-pi,pi),amplitude=R.uniform(.008,.045),ground_facing=land,
                 landing_delta=(R.uniform(-.49,.95),R.uniform(-.60,.68),-final.z+R.uniform(.006,.015)),
                 retention=R.uniform(11.8,13.2) if reach<.90 else 35.,
                 chord_m=L,variant=typ,bud_birth=first+(19 if yr else -13),bud_mask=1. if facing else 0.,
                 bud_facing=tuple(baxis.to_track_quat('Z','Y').to_euler()),shoot_id=shoot)
        for k,v in data.items():self.attrs[k].append(v)
    def commit(self,yr):
        o=simplemesh(cfo,'Acer | renewal on source sockets' if yr==0 else 'Acer | cohort stations %d'%yr,self.B,[],[],False)
        for n,vs in self.attrs.items():
            vec=isinstance(vs[0],tuple);integer=n in ['variant','shoot_id']
            a=o.data.attributes.new(name=n,type='FLOAT_VECTOR' if vec else 'INT' if integer else 'FLOAT',domain='POINT')
            a.data.foreach_set('vector' if vec else 'value',np.array(vs,dtype=np.int32 if integer else np.float32).ravel())
        make_tracks(o,self.Y,self.T,yr);linkmod(o,gn)
        o['socket_count']=len(self.B)
        return len(self.B)

# Clearance proxy during authoring: a conservative oriented volume per lamina
# at full extension. Not represented as a swept or exact BVH certificate.
class Spacing:
    def __init__(self):self.bins=defaultdict(list);self.count=0;self.rejected=0
    def admit(self,base,rot,scale,typ):
        center,half=bounds[typ];P=base+rot@(center*scale)
        half=half*scale;half.z+=.002;half.x+=.0009;half.y+=.0009
        E=rot.to_matrix().transposed();U,V,T=[E[i].copy() for i in range(3)]
        box=(P,U,V,T,half);r=half.length
        i,j,k=[math.floor(t/.18) for t in P]
        for x in range(i-1,i+2):
            for y in range(j-1,j+2):
                for z in range(k-1,k+2):
                    for pc,a,b,c,h in self.bins.get((x,y,z),()):
                        d=pc-P
                        if d.length>h.length+r:continue
                        for ax in (T,c,U,a,V,b):
                            union=(abs(U.dot(ax))*half.x+abs(V.dot(ax))*half.y+abs(T.dot(ax))*half.z+
                                   abs(a.dot(ax))*h.x+abs(b.dot(ax))*h.y+abs(c.dot(ax))*h.z)
                            if abs(ax.dot(d))>union:break
                        else:self.rejected+=1;return False
        self.bins[(i,j,k)].append(box);self.count+=1;return True
spacing=Spacing();counts={}
sockets=Cohort();source_ids=[]
for o in leaves:
    rec=old_by_id[o['source_organ_id']];k=rec['parentId'];w=W[k]
    n=world(rec['basis']['radial']).normalized();c=world(rec['centerlineM'])
    r=float(np.interp(rec['along'],[v['along'] for v in w['rings']],A.radii[k]))
    if r>.010 or (c.z<1.12 and R.random()<.74):continue
    p=c+n*r*.986;L=clamp(float(o.scale.x)*R.uniform(1.00,1.16),.034,.075)
    typ=int(o.data.name.split()[2]);q=o.rotation_quaternion.copy()
    if not spacing.admit(p,q,L,typ):continue
    source_ids.append(rec['id']);sockets.add(-len(source_ids),o.location,p,p,q,L,typ,n,0,True)
counts[0]=sockets.commit(0)
log('Renewal sockets',counts)
shootlog=[]
for yr in range(1,5):
    mesh=ShootLayer();sockets=Cohort()
    for k,rec in A.shoots.items():
        if rec['yr']!=yr:continue
        idx=yr*100000+int(k.split('.')[1]);P=rec['P'];rr=A.radii[k];L=rec['L']
        mesh.add(idx,P,rr)
        shootlog.append([idx,rec['par'],round(rec['t'],6),len(P)])
        n=clamp(round(L/.064),2,7)
        theta=R.uniform(-.81,.81)
        for i in range(n):
            t=clamp(1-(i+.16)*.88/n+R.uniform(-.013,.013))
            c,d=path_at(P,t);r=float(np.interp(t,np.linspace(0,1,len(P)),rr))
            u=flat(d).cross(Z);v=d.cross(u);angle=theta+pi*.5*i+R.uniform(-.21,.21)
            axis=u*cos(angle)+v*sin(angle);axis.normalize()
            for side in (-1,1):
                a=axis*side
                # Project towards open sky while retaining opposite origins.
                f=flat(a+.43*d+.18*flat(c));f=swing(f,R.uniform(-.28,.28))
                pitch=R.uniform(-.58,.27)+clamp(a.z,-1,1)*.19
                roll=R.uniform(-.40,.40);typ=R.randrange(19)
                q=Matrix((f.cross(Z),f,Z)).transposed().to_quaternion()
                q=q@Quaternion((1,0,0),pitch)@Quaternion((0,1,0),roll)
                chord=R.uniform(.047,.076)*(.99 if yr<4 else 1.03)
                pos=c+a*r*.961
                if not spacing.admit(pos,q,chord,typ):
                    chord*=.85
                    q=q@Quaternion((1,0,0),.51*side)@Quaternion((0,0,1),.46*side)
                    if not spacing.admit(pos,q,chord,typ):continue
                sockets.add(idx,P[0],c+a*r*.961*.53,pos,q,chord,typ,(d*.8+a*.6).normalized(),yr,i==0)
    mesh.finish(yr);counts[yr]=sockets.commit(yr)
    log('Year',yr,'accepted',counts[yr],'rejects so far',spacing.rejected)

def packed(name,txt):
    t=bpy.data.texts.new(name);t.from_string(txt)
packed('Maple · extension ledger.json',json.dumps(dict(axis_columns=['shoot_id','parent','station','ring_count'],axes=shootlog,negative_socket_id_order=source_ids),separators=(',',':')))
s['renewal_stations']=sum(counts.values())
s['added_shoots']=len(shootlog)
s['retained_wood']=len(wood);s['retained_day1800_leaves']=len(leaves)
report=A.report();report.update(station_counts=counts,added_shoots=len(shootlog),source_poses_sha256=ref,day1800_retained_wood=len(wood),day1800_retained_leaves=len(leaves))
dest.with_suffix('.json').write_text(json.dumps(report,indent=2))
exec((Path(__file__).resolve().parent/'stage.py').read_text())
for name in ['growth.py','branching.py','maple_nodes.py','stage.py']:
    packed('Source · '+name,(Path(__file__).resolve().parent/name).read_text())
s.frame_set(803)
log('Saving',dest)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
log('Finished')
