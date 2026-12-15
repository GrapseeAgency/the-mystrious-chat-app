"""Fit the original seeds against the subdivided inner and outer pod walls.
Keep every original seed carrier, date, and ground trajectory. This source
searches pose control ranges for editable growth; it is not a dynamics solver."""
import numpy as np
from math import floor
from mathutils import Matrix,Quaternion,Vector as V,Euler
from mathutils.bvhtree import BVHTree
from collections import defaultdict

def shell_pose(P,u):
    r=P[1]
    for i,(a,b) in enumerate(((0.,2.),(2.,3.5),(3.5,5.),(5.,6.5),(6.5,8.5),(8.5,12.)),2):
        if u>=b:r=P[i]
        elif u>a:
            t=(u-a)/(b-a);r=r+(t*t*(3.-2*t))*(P[i]-r);break
        else:break
    return r

def fit_kernels(s):
    D=bpy.data
    pods={o.name:o for o in s.objects if 'Grain · floral axis'in o}
    seeds=sorted((o for o in s.objects if 'Grain · mother'in o),key=lambda x:x.name)
    assert len(pods)==68 and len(seeds)==204
    DB={}
    for variant in (2,3,4):
        m=D.meshes['Grain · three seats '+str(variant)]
        array=[]
        for i in range(8):
            A=np.empty(len(m.vertices)*3,'f');m.attributes['Grain · pose '+str(i)].data.foreach_get('vector',A);array.append(A.reshape(-1,3).astype('d'))
        DB[variant]=(np.stack(array),ShellSurface(m))
    def fc(o,path,num):return [o.animation_data.action.fcurves.find(path,index=i)for i in range(num)]
    def val(controls,t):return [v.evaluate(t)for v in controls]
    def vertex(m):
        a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
    def object_key(seq,f,v,ty='LINEAR'):
        for c,w in zip(seq,v):
            key=c.keyframe_points.insert(f,w,options={'FAST'})
            key.interpolation=ty
    def update(seq):
        for f in seq:f.update()
    shapes=[(1.,1.,1.),(1.,.92,1.),(.98,.925,.987),(.96,.89,.987),(.94,.82,.975),
            (.925,.745,.975),(.903,.805,.964),(.89,.729,.947),(.874,.66,.947),
            (.854,.705,.94),(.833,.624,.94),(.82,.587,.939),(.807,.53,.923),
            (.785,.49,.91),(.759,.48,.91),(.734,.47,.91)]
    pre=[(0.,0.),(0.,.00019),(0.,-.00019),(0.,.00042),(0.,-.00042),(.00035,0.),(-.00035,0.),
         (.00035,.00042),(-.00035,.00042),(.00035,-.00042),(-.00035,-.00042),
         (0.,.00083),(0.,-.00083)]
    # The fitted body follows its local wall and not a stationary translate
    # from the first release. Max inward padding is 4 mm at complete parting.
    clear=[0.]+[v*.00025 for v in range(1,17)]
    placements={}
    limited=[]
    for count,o in enumerate(seeds):
        mother=pods[o['Grain · mother']]
        mod=mother.modifiers[-1];p={x.name:x.identifier for x in mod.node_group.interface.items_tree if x.item_type=='SOCKET' and x.in_out=='INPUT'}
        size=np.asarray(mod[p['Size']],dtype='d')
        orient=Euler(mod[p['Direction']]).to_quaternion()
        position=V(mod[p['At stalk']])
        span,body=DB[int(mother['Grain · variation id'])]
        scale=fc(o,'scale',3);loc=fc(o,'location',3);rot=fc(o,'rotation_quaternion',4)
        cast=int(o['Grain · cast']);first=int(o['Grain · first visible']);start=o['Clasp · touch phase']
        t0=float(mother['Grain · open']);speed=float(mother['Grain · speed'])
        arm=world(mother,cast)
        row=(8,14,20)[int(o.name[-1])-1]
        target=vertex(o.data);faces=[tuple(f.vertices)for f in o.data.polygons]
        def make(f):
            M=Matrix.LocRotScale(V(val(loc,f)),Quaternion(val(rot,f)).normalized(),V(val(scale,f)))
            if f==cast:M=arm.inverted()@M
            L,R,S=M.decompose()
            rr=np.asarray((orient.inverted()@R).to_matrix())
            centre=np.asarray(orient.inverted()@(L-position))
            ar=shell_pose(span,(f-t0)*speed)*size
            wall=ar[:378].reshape((27,14,3))[row,9:12].mean(0)
            wall_sign=1. if (centre-wall)@rr[:,1]>=0 else -1.
            return body.trees(ar,('inner','outer')), rr, np.asarray(S), centre, wall_sign,wall
        dates=(886,cast-.5,cast-.125,cast-.03125,cast)
        pack=[make(f)for f in dates]
        def fit(data,A,off):
            tree,r,z,L,sign,wall=data
            pts=(target*(A*z))@r.T+L+off
            return not tree.overlap(BVHTree.FromPolygons(pts.tolist(),faces))
        closed,first_open,*_=pack
        chosen=None
        diagnostic=[]
        for j,aspect in enumerate(shapes):
            A=np.asarray(aspect)
            # Maintain near the middle of the two walls with a small seat
            # shift along local width and thickness only.
            for dx,dy in pre:
                v=np.array([dx,dy,0.])
                if not fit(closed,A,closed[1]@v):continue
                if not fit(first_open,A,first_open[1]@v) and not fit(first_open,A,first_open[1]@(v+np.array([0.,first_open[4]*.0038,0.]))):continue
                candidate=[]
                for q in pack[1:]:
                    rid=q[1]
                    for e in clear:
                        vv=v.copy();vv[1]+=q[4]*e
                        off=rid@vv
                        if fit(q,A,off):
                            candidate.append((off,e));break
                    else:break
                if len(candidate)==4:
                    chosen=A,v,candidate
                    break
            if chosen:break
            if j in (len(shapes)//2,len(shapes)-1) and count<4:diagnostic.append([aspect,fit(closed,A,np.zeros(3))])
        if not chosen:
            # Strictly identify unresolved parts for the next review. Use
            # modest deformation, not an arbitrarily tiny model to claim a fit.
            limited.append(o.name)
            A=np.array([.90,.72,.965]);v=np.zeros(3)
            candidate=[(np.zeros(3),0.) for _ in pack[1:]]
        else:A,v,candidate=chosen
        if count<4:print('CASE',count,o.name,A,list(v),[x[1] for x in candidate],diagnostic,flush=True)
        base=V(val(loc,1.));base_q=Quaternion(val(rot,1.)).normalized()
        # The dormant seed is laid into its lobe before it becomes visible.
        # Its pose corrections turn with the same held lining before launch.
        all_times=[float(k.co.x)for k in loc[0].keyframe_points]
        prev0={f:V(val(loc,f))for f in all_times}
        held_old={f:V(val(loc,f))for f in dates[1:-1]}
        side_nudge=base_q@V(v)
        for f,pos in prev0.items():
            if f>=cast:continue
            offset=Quaternion(val(rot,f)).normalized()@V(v)
            object_key(loc,f,pos+offset,'CONSTANT'if f in (1.,cast-.03125)else 'LINEAR')
        for f,(off,e)in zip(dates[1:-1],candidate):
            object_key(loc,f,held_old[f]+orient@V(off),'CONSTANT'if f==cast-.03125 else 'LINEAR')
        last=arm.to_3x3()@(orient@V(candidate[-1][0]))
        exact_local=V(o['Clasp · seat'])+orient@V(candidate[-1][0])
        o['Nodo · fitted cast seat']=list(exact_local)
        restkeys=[]
        source_radius=np.array(val(scale,1.))
        for f in all_times:
            if f<cast:continue
            delta=max(0.,1.-(f-cast)/4.25)
            pos=prev0[f]+last*(delta*delta*(3.-2.*delta))
            if f>=o['Grain · impact']:
                axis=np.asarray(Quaternion(val(rot,f)).normalized().to_matrix())[2]
                extent=np.asarray(val(scale,f));old=float(((target*extent)@axis).min());cur=float(((target*(extent*A))@axis).min())
                pos.z+=old-cur
            restkeys.append((f,pos))
        for f in loc:f.update()
        for f,pos in restkeys:object_key(loc,f,pos)
        update(loc)
        for dim,c in enumerate(scale):
            for key in c.keyframe_points:key.co.y*=A[dim]
        for f,t in ((first,.40),(first+10,.68),(first+23,1.)):
            object_key(scale,f,source_radius*A*t,'LINEAR'if t<1 else 'CONSTANT')
        update(scale)
        o['Nodo · seat aspect']=list(A)
        o['Nodo · closed offset']=list(side_nudge)
        o['Nodo · fill frames']=(first,first+10,first+23)
        placements[o.name]={'scale':list(A),'padding_mm':[round(t*1000,3)for v0,t in candidate],'after_fit_local_dimensions_mm':list(np.ptp(target*source_radius*A,axis=0)*1000.)}
        if count%50==0:print('FIT',count,o.name,list(A),len(limited),flush=True)
    s['Nodo · unresolved analytical seed seats']=len(limited)
    print('NATIVE FIT EXCEPTIONS',limited,flush=True)
    return {'fitted':len(seeds)-len(limited),'available':len(seeds),'exceptions':limited,'seed_poses':placements}
