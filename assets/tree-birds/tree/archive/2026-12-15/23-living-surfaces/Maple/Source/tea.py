"""Extend the signed Japanese maple from the mature outer branch; no recreation or app dependencies."""
from pathlib import Path
import sys,json,hashlib,random,math,time
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from first_green_utils import *
from mathutils import Matrix,Quaternion,Euler
from math import sin,cos,pi
from collections import defaultdict
from year import append,action
from next_flush import growth
from collars import root_positions,split_vector,inst,burst,find
BASE='2c563bc6d4cce79d11c3bbcb35f3375335043f4fde63fe2854f6a946908424b9'
NS='Under Silver Wood | '
START, END=3009,3120
P='After the Rain | '
Y=V((0,1,0));Z=V((0,0,1));X=V((1,0,0))
seed=7579330
s=bpy.context.scene
def say(*m):print('SILVER',*m,flush=True)
def addcopy(graph,n=None):
    if n is None:return graph.copy()
    return n.copy()
def prune(g):
    live=set()
    def climb(n):
        if n in live:return
        live.add(n)
        for i in n.inputs:
            for l in i.links:climb(l.from_node)
    climb(next(n for n in g.nodes if n.type=='GROUP_OUTPUT'))
    for n in list(g.nodes):
        if n not in live:g.nodes.remove(n)
def morph(o,name,npc):
    b=o.data.shape_keys
    if b is None:o.shape_key_add(name='As previously saved',from_mix=False)
    k=o.shape_key_add(name=NS+name,from_mix=False)
    k.data.foreach_set('co',np.asarray(raw(o)+npc,dtype='f').ravel())
    return k
def calendar():
    ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
    record=defaultdict(list);wings={};attest=[]
    for site in ledger['sites']:
        for item in site['launches']:
            wing=D.objects[item['name']]
            wings[action(wing)]=item
            record[item['t']+366].append(item)
    ctr=set()
    for key in ('18 | Under the leaves · bloom and flight','26 | Opposite · where the twig thickens','07 | Inherited leaf palette · hidden in scene','21 | In the litter · nineteen folded fans'):
        for o in D.collections[key].objects:
            if key.startswith('26 ')and not o.name.startswith('Opposite | flower stalk'):continue
            ctr.add(action(o))
            if o.type=='MESH':ctr.add(action(o.data.shape_keys))
    for mat in D.materials:
        if mat.use_nodes and mat.name.startswith(('Lamina |','Acer |','Windrows |')):
            ctr.add(action(mat.node_tree))
    repeated=0
    for a in ctr:
        if a is None:continue
        for f in a.fcurves:
            if f.data_path=='location' or 'influence' in f.data_path:continue
            if f.keyframe_points[-1].co[0]<2820. and a not in wings:continue
            if a in wings and f.data_path=='rotation_euler':
                t=wings[a]['t']+180.
                repeated+=append(f,t-1.,2829.,186.)
            else:
                repeated+=append(f,2824.,3009.,180.)
    g=bpy.context.evaluated_depsgraph_get()
    for t,items in sorted(record.items()):
        s.frame_set(t)
        for w in items:
            o=D.objects[w['name']];a=action(o);st=D.objects[o['parent_stigma']]
            prior=w['t']+180.;duration=float(o['touchdown_frame']-w['t']);assert duration>0.
            data=[a.fcurves.find('location',index=j)for j in range(3)]
            delta=st.evaluated_get(g).matrix_world.translation-V([f.evaluate(prior)for f in data])
            for j,f in enumerate(data):
                old=[tuple(p.co)for p in f.keyframe_points if prior<=p.co[0]<=2827.]
                assert old and old[0][0]==prior
                for x,val in old:
                    u=max(0.,min(1.,(x-prior)/duration))
                    wav=sin(pi*u)**2*sin(7.3*u+j*.7+w['source_vertex']*.11)
                    f.keyframe_points.insert(x+186.,val+delta[j]*(1.-u*u*(3.-2.*u))+(.043 if j<2 else .004)*wav,options={'FAST'})
                f.update()
            f=next(f for f in a.fcurves if 'influence' in f.data_path)
            append(f,prior-1,2829,186.)
            assert f.evaluate(t)==0 and f.evaluate(t-1)==1,(o.name,t)
            attest.append([o.name,int(t),int(t+duration),'repeat of original landing, fresh drift and actual origin'])
    # Bring the actual lowest wing point, not the pivot, to its moss.
    # The contact time need not equal the rounded spin envelope.
    from mathutils.bvhtree import BVHTree
    def placed(o):
        q=o.evaluated_get(g);p=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',p)
        m=np.asarray(q.matrix_world)
        return p.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    s.frame_set(2984)
    moss=D.objects['Under the keys | moss hummocks']
    bed=BVHTree.FromPolygons(placed(moss).tolist(),[p.vertices[:]for p in moss.data.polygons])
    touch=defaultdict(list)
    for name,_,_,_ in attest:touch[D.objects[name]['touchdown_frame']+366].append(D.objects[name])
    for t,items in sorted(touch.items()):
        s.frame_set(t)
        for o in items:
            xyz=placed(o);lo=xyz[int(xyz[:,2].argmin())]
            hit=bed.ray_cast(V((lo[0],lo[1],.1)),V((0,0,-1)),.2)[0]
            assert hit is not None
            shift=float(hit.z-lo[2]);assert abs(shift)<.00045,(o.name,t,shift)
            if abs(shift)<5e-9:continue
            f=action(o).fcurves.find('location',index=2)
            at=f.evaluate(t);updated=False
            for key in f.keyframe_points:
                q=float(key.co[0])
                if q<t-3 or q>3010:continue
                d=min(1.,max(0.,(q-(t-3))/3.));c=shift*d*d*(3-2*d)
                key.co[1]+=c;key.handle_left[1]+=c;key.handle_right[1]+=c
                updated|=abs(q-t)<1.e-5
            if not updated:f.keyframe_points.insert(t,at+shift,options={'FAST'})
            f.update()
    s['sw_fruit_passes']=len(attest)
    D.texts.new(NS+'Wind ledger').from_string(json.dumps(attest))
    s['sw_added_calendar_controls']=repeated
def oldwood():
    start=3012
    canopy=D.objects[P+'Sixth-year internodes']
    g=canopy.modifiers[0].node_group
    n=g.nodes['Current diameter'];old=n.inputs['Scale'].links[0].from_socket
    f=g.nodes['Tree calendar'].outputs['Frame']
    d=ramp(g,f,start,3115.,1.,1.128,'Silver Wood | reinforcing the sixth-year shoots',-1585,-2253)
    attach(g,n,'Scale',op(g,'MULTIPLY',old,d,'Silver Wood | a second ring under the cork',-1290,-2165))
    # New periderm thickens only after return of the sap, never scales the whole tree.
    for o in s.objects:
        if not o.name.startswith(('Cambium | fluted collar','Silver branch |')):continue
        if not o.data.shape_keys:continue
        own=o.data.shape_keys.key_blocks.get(P+'new cambium')
        if own is None:continue
        dx=(raw(o,own.name)-raw(o))*.53
        blk=morph(o,'Mature cambium',dx)
        keys(blk,'value',[(1,0.),(3009,0.),(3030,.13),(3068,.62),(3110,1.),(END,1.)])
    for o in D.collections['Source woody axes'].objects:
        if o.type!='MESH' or not o.data.shape_keys:continue
        k=o.data.shape_keys.key_blocks.get(P+'wood at the base')
        if not k:continue
        shape=morph(o,'Mature wood under the grey bark',(raw(o,k.name)-raw(o))*.53)
        keys(shape,'value',[(1,0.),(3009,0.),(3030,.13),(3068,.62),(3110,1.),(END,1.)])
    def periderm(material,year_of_wood):
        g=material.node_tree;p=g.nodes['Principled BSDF']
        c=p.inputs[0].links[0].from_socket
        clock=new(g,'ShaderNodeValue','Silver Wood | season in outer layers',-1722,-1426)
        keys(clock.outputs[0],'default_value',[(1,1.),(2940,2940.),(END,END*1.)])
        age=ramp(g,clock.outputs[0],2956.,3088.,0.,.73 if year_of_wood==5 else .67,'Periderm forms without a colour jump',-1344,-1484)
        rind=paint(g,'fg_rind',-2120,-2355).outputs['Vector']
        seam=new(g,'ShaderNodeTexNoise','Weathered pores in local coordinates',-1493,-1958)
        attach(g,seam,0,vec(g,'MULTIPLY',rind,(3.,3.,255.),'Several sizes of pore',-1812,-2077))
        attach(g,seam,'Scale',3.1);attach(g,seam,'Detail',2.)
        tone=ramp(g,seam.outputs['Fac'],.19,.79,.01,.96,'Patch of thin grey skin',-1104,-1810)
        base=blend(g,tone,(.079,.039,.024,1.),(.249,.194,.136,1.),'Grey brown, warmed by the old red',-847,-1826)
        paint0=blend(g,age,c,base,'Older grey above younger red',-550,-1508)
        attach(g,p,0,paint0)
        rough=op(g,'ADD',.512,op(g,'MULTIPLY',age,.13,'A less glassy cuticle',-736,-2151),'Older shoots scatter more light',-489,-2094)
        attach(g,p,'Roughness',rough)
    periderm(canopy.data.materials[0],6)
    periderm(D.objects['First green | extending wood'].data.materials[0],5)
def cushion(folder):
    # An uneven, slightly concave exposed leaf scar. The traces are
    # pigment in the recessed skin, flush with it, not raised cylinders.
    template=D.objects[P+'Scar and three traces'];a=template.data.materials[0]
    base=template.data.materials[1].copy();base.name=NS+'Recessed cork after the leaf'
    g=base.node_tree;bs=g.nodes['Principled BSDF'];c=bs.inputs[0].links[0].from_socket
    pos=paint(g,'sw_trace_space',-2479,-1340).outputs['Vector']
    marks=[]
    for i,(y,z,r) in enumerate([(-.34,.074,.072),(.018,-.055,.087),(.364,.096,.061)]):
        q=vec(g,'MULTIPLY',vec(g,'SUBTRACT',pos,(0.,y,z),'One trace origin %d'%i,-2110,-1450-i*372),(0.,1.,.83),'Elongate a trace %d'%i,-1887,-1460-i*372)
        n=new(g,'ShaderNodeVectorMath','Bundle distance %d'%i,-1610,-1430-i*372);n.operation='LENGTH';attach(g,n,0,q);n=n.outputs['Value']
        marks.append(ramp(g,n,r*.39,r,1.,0.,'Fading bundle outline %d'%i,-1310,-1440-i*372))
    mark=op(g,'MAXIMUM',marks[0],op(g,'MAXIMUM',marks[1],marks[2],'Second and third traces',-1077,-1932),'Three flush marks',-844,-1528)
    link=blend(g,mark,c,(.074,.039,.019,1.),'Tissue darkens inside the trace',-551,-1510)
    attach(g,bs,0,link);attach(g,bs,'Roughness',.721)
    pts=[];faces=[];q=[];indices=[]
    rr=[1.17,1.01,.88,.743,.57,.38,.194,.057]
    for i,r in enumerate(rr):
        for j in range(40):
            m=2*pi*j/40.;y=.73*cos(m)*r*(1.+.047*sin(m*5.1));z=.36*sin(m)*r+.204*y*y-.35
            xd=[-.25,.058,.143,.092,.056,.03,.024,.02][i]
            x=.994+xd-.28*y*y+.063*z
            pos=(x,y,z)
            pts.append(pos);q.append((x,y,z+.35))
            if i:
                a0=i*40+j;b0=i*40+(j+1)%40
                faces.append((a0-40,b0-40,b0,a0));indices.append(int(i>=3))
    faces.append(tuple(range(7*40,8*40)));indices.append(1)
    o=obj(folder,NS+'Three shadows inside the abscission surface',pts,faces,[a,base],indices)
    stamp(o,'sw_trace_space',q)
    stamp(o,'pb_join',[(.11,.14,.21)for _ in q]);stamp(o,'pb_grain',q);return o
def seeds(studio,masters):
    stem=D.objects[P+'Sixth-year internodes'];old=D.objects[P+'Three pairs on new wood'];carrier=D.objects[P+'New summer axils']
    ledger=json.loads(D.texts[P+'Bud history'].as_string());B=read(carrier,'pb_site');facing=read(carrier,'pb_out')
    branches=ledger['shoots'];root=np.empty((3030,3),dtype='f');f=np.empty((3030,3),dtype='f')
    s.frame_set(2976);G=bpy.context.evaluated_depsgraph_get()
    co=np.array([v.co[:]for v in stem.evaluated_get(G).data.vertices],dtype='f')
    for i,row in enumerate(B):
        j=int(row[0]);root[i]=co[j:j+8].mean(0)
        f[i]=root[i]-co[j-8:j].mean(0)
    rng=random.Random(seed)
    sel=[-1]*len(B);priority=[];chosen=[]
    special=set(next(j for j,a in enumerate(branches)if a['source']==130)*6+k for k in (2,5))
    for i,p in enumerate(root):
        st=i//6;pair=(i%6)//2;a=branches[st];v=V(f[i]).normalized()
        light=np.clip(.875+.063*p[2]+.026*math.hypot(*p[:2]),.79,1.25)
        chance=[.025,.085,.338][pair]*light*(.73 if not a['tip'] else 1.05)
        rad=V(co[int(B[i,0])]-p).length
        if i not in special and (rad<.00015 or (pair<2 and v.z<-.37) or rng.random()>chance):continue
        priority.append((i in special,.31*pair+.43*rad*1000.+.14*v.z+rng.random()*.29,i))
    for _,_,i in sorted(priority,reverse=True):
        if any((i//6==j//6 and (i%6)//2==(j%6)//2)or np.linalg.norm(root[i]-root[j])<.033 for j in chosen) and i not in special:continue
        chosen.append(i);sel[i]=rng.choices([0,1,2],[6,3,1])[0] if i not in special else (0 if i%6==2 else 1)
    drop=2829.+read(old,'abscission')
    timing=[(k,3014.+5.*k if k>=0 else 0.,float(t))for k,t in zip(sel,drop)]
    stamp(carrier,'sw_period',timing)
    # Keep all older datablocks and all earlier geometry. The copied
    # point graph has no render output and reads the deformed rim itself.
    position=carrier.copy();position.name=NS+'Seats after the bark hardens';studio.objects.link(position)
    preserved=carrier.modifiers[0].node_group
    g=preserved.copy();g.name=NS+'Three frames at the same node';position.modifiers[0].node_group=g
    a=next(n for n in g.nodes if n.type=='GROUP_INPUT');b=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
    attach(g,b,0,root_positions(g,a.outputs[0]));prune(g)
    g=preserved.copy();g.name=NS+'The most recent leaf cushions';carrier.modifiers[0].node_group=g
    f0=attr(g,'sw_period','FLOAT_VECTOR',-1243,-2920);wave,opens,falls=split_vector(g,f0,'Cohort, swell and abscission',-901,-2872)
    clock=g.nodes['Wood calendar'].outputs['Frame']
    age=op(g,'SUBTRACT',clock,opens,'The spring return at this seat',-401,-2640)
    past=op(g,'SUBTRACT',clock,falls,'Once the leaf leaves',22,-2942)
    released=op(g,'MULTIPLY',op(g,'GREATER_THAN',wave,-.01,'Of the living tips',178,-3582),op(g,'GREATER_THAN',clock,2998.,'After the branches are bare',211,-3145),'The next wave is awake',561,-2938)
    factor=op(g,'MULTIPLY',ramp(g,age,-13.,1.,1.,1.35,'Scales swell before leaves',398,-2523),ramp(g,age,8.,23.,1.,0.,'Loose scales fade behind the leaf',366,-3609),'Scale size as they part',712,-2746)
    just=ramp(g,past,.15,1.22,0.,1.,'A scar emerges underneath',1342,-1540)
    scar=cushion(masters)
    r=g.nodes['Z reaches the tip, X faces the blade'].outputs[0];join=g.nodes['Shoulders and scales']
    scar_size=op(g,'MULTIPLY',just,find(g,'Living radius'),'Scar belongs to the bark',2797,-1596)
    inst(g,join,'A scar follows each leaf',g.nodes['Moving seat | At the node'].outputs[0],scar,r,op(g,'GREATER_THAN',just,.021,'Visible after leaf fall',2832,-2098),scar_size,-1203)
    for j,tag in enumerate(('An axil','At the tip')):
        oldn=g.nodes[tag];oldgate=oldn.inputs['Selection'].links[0].from_socket
        attach(g,oldn,'Selection',op(g,'MULTIPLY',oldgate,op(g,'SUBTRACT',1.,released,'Dormant · '+tag,1450,600-j*350),tag+' keeps the winter shape',1836,684-j*370))
        here=op(g,'MULTIPLY',released,op(g,'GREATER_THAN',factor,.025,'Still on the stem · '+tag,1670,-3298-j*341),tag+' lifts in its own wave',2150,-3321-j*370)
        for k in range(3):
            t=3014.+5*k;variant=D.objects['Opposite | '+('Upper pair'if j else'Lateral scales')]
            w=burst(variant,masters,30+k,t);w.name=NS+tag+' %d'%k
            y=-2522-(j*3+k)*785
            d=new(g,'FunctionNodeCompare',tag+' · group %d'%k,3115,y);d.data_type='FLOAT';d.operation='EQUAL'
            for key,v in [('A',wave),('B',k),('Epsilon',.002)]:attach(g,d,key,v)
            gate=op(g,'MULTIPLY',oldgate,op(g,'MULTIPLY',d.outputs[0],here,'Open at this date · '+str(j*3+k),3418,y),tag+' from scales · '+str(k),3656,y)
            size=op(g,'MULTIPLY',factor,find(g,'Scale elongation'),'Growth beneath last spring · '+str(j*3+k),3460,y-270)
            inst(g,join,tag+' at new spring %d'%k,oldn.inputs['Points'].links[0].from_socket,w,r,gate,size,y)
    return stem,root,f,facing,position,sel,special,ledger,drop
from bough import limbs
def lenses(studio,stem,scene,data):
    current=json.loads(D.texts[P+'Bud history'].as_string())
    j=next(i for i,k in enumerate(current['shoots'])if k['source']==130)
    i=j*6+2
    site=int(read(D.objects[P+'New summer axils'],'pb_site')[i,0])
    scene.frame_set(3008)
    g=bpy.context.evaluated_depsgraph_get();v=stem.evaluated_get(g).data.vertices
    centre=sum((v[k].co for k in range(site,site+8)),V((0.,0.,0.)))*.125
    below=sum((v[k].co for k in range(site-8,site)),V((0.,0.,0.)))*.125
    N=(centre-below).normalized()
    A=V(read(D.objects[P+'New summer axils'],'pb_out')[i]);A=(A-N*A.dot(N)).normalized();E=N.cross(A)
    direction=D.objects[next(o.name for o in s.objects if o.name.startswith('AV ·'))].rotation_quaternion@Z
    if E.dot(direction)<0:E.negate()
    def camera(code,name,d,span,f,along,lateral):
        eye=d.normalized();lens=D.cameras.new(code+' · '+name);lens.lens=83.;lens.clip_start=.00016;lens.clip_end=42.
        lens.dof.use_dof=True;lens.dof.aperture_blades=9;lens.dof.aperture_fstop=f
        distance=lens.lens*span/36.;lens.dof.focus_distance=distance
        o=D.objects.new(lens.name,lens);studio.objects.link(o)
        lens.sensor_fit='HORIZONTAL'
        o.rotation_mode='QUATERNION';o.rotation_quaternion=(-eye).to_track_quat('-Z','Y')
        o.parent=stem;o.parent_type='VERTEX';o.parent_vertices=(site,0,0);o.matrix_parent_inverse=Matrix.Identity(4)
        o.location=centre-v[site].co+N*along+A*lateral+eye*distance
        o['old_seat_id']=i
    camera('BA','Where the paired leaf once joined',E*.55+A*.93-N*.16,.0091,200.,-.00013,.0003)
    camera('BB','The two youngest twigs on the old pair',E*.74+A*.63+N*.091+Z*.42,.0618,139.,.0159,.0063)
    camera('BC','Old and new across the branch',E*.82+A*.46-N*.11+Z*.34,.157,89.,.032,.0065)
    return i
def main():
    args=sys.argv[sys.argv.index('--')+1:]
    path=Path(D.filepath);target=Path(args[0]).resolve()
    assert not target.exists() and target!=path and s.frame_end==2940
    assert hashlib.sha256(path.read_bytes()).hexdigest()==BASE
    assert s['ar_new_shoots']==505 and s['ar_bud_count']==3030
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    s['sw_revision']=2;s['sw_parent_sha256']=BASE;s['sw_parent_commit']='e18afecf45ba2d1b6316fa46c2ca86cf4346e76d'
    s['sw_parent_blob']='eb8fd24b9a13784194b63e33e58dde276306f479'
    s.frame_end=END
    say('begin',len(s.objects),BASE)
    calendar();say('calendar',s['sw_added_calendar_controls'],s['sw_fruit_passes'])
    studio=D.collections.new('32 | Under Silver Wood · the next branch order')
    s.collection.children.link(studio)
    masters=D.collections.new('33 | Under Silver Wood · native tissue forms');masters.use_fake_user=True
    optics=D.collections.new('34 | Under Silver Wood · macro lenses')
    s.collection.children.link(optics)
    oldwood();pack=seeds(studio,masters)
    say('bud selection',sum(x>=0 for x in pack[5]))
    tube,leaves,buds,table=limbs(pack,studio,growth,s)
    index=lenses(optics,pack[0],s,table)
    data=dict(old_tube=pack[0].name,old_axils=P+'New summer axils',seat=pack[4].name,focus=index,stem=tube.name,
              leaves=leaves.name,buds=buds.name,shoots=table)
    D.texts.new(NS+'Branch ledger').from_string(json.dumps(data,separators=(',',':')))
    s.name='Maple | Under Silver Wood';s.render.filepath='//frames/Maple-Under-Silver-Wood-'
    for t,n in [(2940,'The previous scene ended here'),(2958,'Paired wings slip from the tree'),(2971,'Old leaves colour and loosen'),(2999,'Winter on the youngest wood'),
        (3013,'The new apex stirs'),(3026,'Small flowers under the red and green leaves'),(3041,'The crown returns'),(3064,'Winged fruit in the shade'),(3120,'These leaves now have their own buds')]:
        s.timeline_markers.new(n,frame=t)
    D.texts.new(NS+'Start here').from_string("""
The same Japanese maple continues from its signed After the Rain file.
F remains the camera through the whole growth sequence; B still fits the phone profile.
After frame 2940, look at the red leaf tips change in the canopy, then at frame 2999 for winter.
BA focuses on the recessed scar on a branch grown in the previous study. BB follows the new sprout.
The earliest branches keep their old shape data, and the relative paths allow offline playback without scripts.
This is a seasonal native scene and a visual growth study. It is not an app build or a physiology solver.
""".strip())
    for f in ('tea.py','bough.py','collars.py','next_flush.py','year.py','first_green_utils.py'):
        D.texts.new(NS+f).from_string((HERE/f).read_text())
    s.frame_set(1);bpy.context.view_layer.update()
    say('saving',len(s.objects),len(table),s['sw_new_leaves'])
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    say('saved',target.stat().st_size)
if __name__=='__main__':main()
