"""The last autumn, dormant interval and new spring of the same Japanese maple."""
from first_green_utils import *
from mathutils import Euler,Matrix,Quaternion
from math import cos,sin,pi
import math,json
from collections import defaultdict
OLDER=2772
JAN=2829
END=2940
def action(o):
    return o.animation_data.action if o and o.animation_data else None
def append(c,after,before,dt):
    # Preserve every source control, including Bezier handles.
    q=c.keyframe_points
    old=[(tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.interpolation,p.easing) for p in q]
    add=[row for row in old if after<=row[0][0]<before and row[0][0]+dt>old[-1][0][0]+.0001]
    if not add:return 0
    q.add(len(add))
    for i,((f,v),l,r,k,e) in enumerate(old+add):
        delta=dt if i>=len(old) else 0.
        x=q[i]
        x.handle_left_type=x.handle_right_type='FREE'
        x.co=(f+delta,v);x.interpolation=k;x.easing=e
        x.handle_left=(l[0]+delta,l[1]);x.handle_right=(r[0]+delta,r[1])
    c.update()
    return len(add)
def calendar(s):
    controls=set()
    for key in ('18 | Under the leaves · bloom and flight','26 | Opposite · where the twig thickens','07 | Inherited leaf palette · hidden in scene','21 | In the litter · nineteen folded fans'):
        for o in D.collections[key].objects:
            if key.startswith('26 ')and not o.name.startswith('Opposite | flower stalk'):continue
            controls.add(action(o))
            if o.type=='MESH':controls.add(action(o.data.shape_keys))
    for mat in D.materials:
        if mat.use_nodes and mat.name.startswith(('Lamina |','Acer |','Windrows |')):
            controls.add(action(mat.node_tree))
    # Some release dates precede the end of the previous animation.
    # End the attached-wing swivel immediately before each actual launch.
    ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
    first_drop={action(D.objects[w['name']]):w['t'] for row in ledger['sites']for w in row['launches']}
    total=0
    for a in controls:
        if not a:continue
        for fc in a.fcurves:
            if 'influence' in fc.data_path or fc.data_path=='location':continue
            if fc.keyframe_points[-1].co[0]>2980:continue
            # Retain the full autogyro rotation, not just the settling pose.
            start=2644
            if a in first_drop and fc.data_path=='rotation_euler':
                start=first_drop[a]-1.
                while fc.keyframe_points[-1].co[0]>=start+180.:
                    fc.keyframe_points.remove(fc.keyframe_points[-1],fast=True)
                fc.update()
            total+=append(fc,start,2828.999,180.)
    s['ar_propagated_keys']=total
    # The source's second autumn ended before release. The inherited
    # destination beds belong to this very tree. Start the new flight at
    # the actual moving stigma; route back to those beds on a fresh drift.
    g=bpy.context.evaluated_depsgraph_get()
    ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
    records=defaultdict(list)
    for r in ledger['sites']:
        for w in r['launches']: records[w['t']+180].append(w)
    for t,rows in sorted(records.items()):
        s.frame_set(t)
        for w in rows:
            o=D.objects[w['name']];st=D.objects[o['parent_stigma']]
            A=action(o);an=st.evaluated_get(g).matrix_world.translation.copy()
            old=w['t'];dur=w['duration'];basis=[A.fcurves.find('location',index=j)for j in range(3)]
            b=V([q.evaluate(old)for q in basis]);delta=an-b
            for k,q in enumerate(basis):
                src=[tuple(p.co)for p in q.keyframe_points if old<=p.co[0]<=2647]
                assert src and src[0][0]==old
                for f,val in src:
                    u=min(1.,max(0.,(f-old)/dur))
                    fall=(1.-u*u*(3.-2.*u))
                    lateral=(.057*sin(6.91*u+.13*w['source_vertex']+k*1.63)*sin(pi*u)**2 if k<2 else .009*sin(pi*u)**2)
                    q.keyframe_points.insert(f+180,val+delta[k]*fall+lateral,options={'FAST'})
                q.update()
            q=next(q for q in A.fcurves if 'influence' in q.data_path)
            append(q,old-1,2649,180)
            # The next release takes place after this new summer.
            assert q.evaluate(t)==0 and q.evaluate(t-1)==1.
    s['ar_landings']=sum(map(len,records.values()))
    # Girth increases on wood, not by stretching the tree or its leaves.
    s.frame_set(2824);g.update()
    sleeves=[o for o in s.objects if o.name.startswith(('Cambium | fluted collar','Silver branch |'))]
    core={o['source_organ_id']:o for o in D.collections['Source woody axes'].objects}
    size=[]
    for i,o in enumerate(sleeves):
        if not o.data.shape_keys:continue
        rings=o['periderm_routes'].split(',')
        base=raw(o)
        data=o.shape_key_add(name='After the Rain | new cambium',from_mix=True)
        orig=raw(o,data.name)
        # Smooth surface offset, reduced over open ends. The wood inside
        # the sleeves gains a smaller increment; both keep their centrelines.
        normal=np.empty_like(base);o.data.vertices.foreach_get('normal',normal.ravel())
        dz=(orig[:,2]-orig[:,2].min())/max(.0001,np.ptp(orig[:,2]))
        thick=(.00245 if o.name.startswith('Cambium') else .00106)
        env=(.62+.38*np.sin(pi*dz))*np.minimum(1.,(1.-dz)*12.)
        data.data.foreach_set('co',(base+normal*env[:,None]*thick).astype('f').ravel())
        keys(data,'value',[(1,0.),(2829,0.),(2847,.13),(2879,.55),(2913,.94),(2940,1.)])
        size.append((o.name,len(base),thick))
        for id0 in rings[:(10 if o.name.startswith('Cambium') else 5)]:
            w=core[id0]
            if not w.data.shape_keys or w.data.shape_keys.key_blocks.get('After the Rain | wood at the base'):continue
            shape=w.shape_key_add(name='After the Rain | wood at the base',from_mix=True)
            p=raw(w,shape.name).reshape(-1,16,3)
            unit=p-p.mean(1,keepdims=True);unit/=np.maximum(1e-12,np.linalg.norm(unit,axis=2,keepdims=True))
            growth=unit*thick*.29
            shape.data.foreach_set('co',(raw(w)+growth.reshape(-1,3)).astype('f').ravel())
            keys(shape,'value',[(1,0.),(2829,0.),(2847,.13),(2879,.55),(2913,.94),(2940,1.)])
    s['ar_cambium']=json.dumps(size)
    print('SLEEVE',size,'RENEWED',total,flush=True)
    # One additional growth ring on the supporting internodes.
    wood=D.objects['First green | extending wood']
    gg=wood.modifiers[0].node_group
    section=gg.nodes['Changing cross section'];before=section.inputs['Scale'].links[0].from_socket
    time=gg.nodes['The last spring'].outputs['Frame']
    extra=ramp(gg,time,2832.,2923.,1.,1.217,'New conducting tissue',-1364,-2272)
    attach(gg,section,'Scale',op(gg,'MULTIPLY',before,extra,'Another annual ring',-801,-2315))
    mat=wood.data.materials[0].node_tree
    surf=mat.nodes['Principled BSDF'];col=surf.inputs[0].links[0].from_socket
    aging=new(mat,'ShaderNodeValue','Cool bark after first winter',-910,-3500)
    keys(aging.outputs[0],'default_value',[(1,0.),(2772,0.),(2805,.19),(2832,.24),(2940,.43)])
    pale=blend(mat,aging.outputs[0],col,(.125,.081,.048,1.),'Silver under cork',-481,-3327)
    attach(mat,surf,0,pale)
    # Return the newer shoots to copper and green even in spring.
    for mat in D.materials:
        if mat.name.startswith(('Bark |','Cortex |')) and mat.use_nodes:
            a=action(mat.node_tree)
            if a:
                for q in a.fcurves:
                    if not any(x in q.data_path for x in ['Calendar of the shoot','Wood | native frame','Time through the second summer']):continue
                    tip=q.keyframe_points[-1].co
                    if tip[0]==2772.:q.keyframe_points.insert(END,tip[1]+END-2772.).interpolation='LINEAR'
