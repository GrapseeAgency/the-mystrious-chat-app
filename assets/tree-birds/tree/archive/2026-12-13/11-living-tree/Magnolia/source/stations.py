"""Find a particular branch site that skips one spring and returns the next.
This script does not save the Blender file. A temporary non-rendering measurement
object reads the same wind deformation on the unchanged annual node coordinates.
"""
import sys,bpy,numpy as np,math,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from math import radians,sin,cos
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
scene=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'));bpy.context.window.scene=scene
terminal=scene.objects['Flower • before leaves']
cover=scene.objects['Bud • winter casing']
bits=np.array([int(v.value)for v in terminal.data.attributes['rest seasons'].data])
ref=terminal.copy();ref.name='Probe | non-rendering'
scene.collection.objects.link(ref);ref.modifiers.clear()
ref.hide_render=True
ref.modifiers.new('On the living wood','NODES').node_group=bpy.data.node_groups['Wind • through the crown']
byday={};registered={}
for age in (19,20,21,22):
    for day in [39,78]:
        f=1144+365*(age-2)+day
        scene.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        p=ref.evaluated_get(dg);v=p.data.vertices
        k=KDTree(len(v))
        for j,x in enumerate(v):k.insert(p.matrix_world@x.co,j)
        k.balance()
        anchors={};alltips=[]
        for inst in dg.object_instances:
            if not inst.is_instance:continue
            typ=inst.object.name.split()[0]
            if typ not in ('Cup','Bud'):continue
            a=inst.matrix_world.translation
            alltips.append(list(a))
            if inst.parent.name not in (terminal.name,cover.name):continue
            coord,index,err=k.find(a)
            if err>.00001:continue
            rec=dict(frame=f,year=age,day=day,position=list(a),organ=inst.object.name,
                     scale=list(inst.matrix_world.to_scale()),up=list(inst.matrix_world.to_3x3().col[2].normalized()),
                     gap_mm=round(1000*err,6))
            anchors.setdefault(index,{})[typ]=rec
        byday[age,day]=np.array(alltips)
        registered[age,day]=anchors
        print('At',age,day,len(anchors),flush=True)
bpy.data.objects.remove(ref,do_unlink=True)
candidates=[]
for y in (20,21):
    yr=[y-1,y,y+1]
    for tip in np.flatnonzero(((bits >> (y-3))&7)==2):
        rows=[]
        try:
            for age in yr:
                rows.append(registered[age,39][tip]['Bud'])
                rows.append(registered[age,78][tip]['Cup' if age!=y else 'Bud'])
        except KeyError:continue
        if 'Cup' in registered[y,78][tip]:continue
        if min(q['up'][2]for q in rows)<.65:continue
        size=[r['scale'][0]for r in rows]
        # Both outer years must hold a full cup and the resting tip must
        # actually be narrow as measured on the saved file.
        if size[2]>.395*min(size[0],size[4])or min(size[1],size[5])<.63:continue
        best=None
        mid=np.array(rows[3]['position']);theta=math.atan2(mid[1],mid[0])
        for angle in [-55,-27,0,28,55]:
            a=theta+radians(angle);w=np.array([cos(a),sin(a),.27]);w=w/np.linalg.norm(w)
            gap=[];low=[]
            for q in rows:
                v=byday[q['year'],q['day']]-np.array(q['position'])[None,:]
                u=v[np.linalg.norm(v,axis=1)>.0001]
                depth=u@w
                margin=np.linalg.norm(u-np.outer(depth,w),axis=1)
                rank=margin+np.maximum(-depth,0.)*.661+np.maximum(depth-1.2,0.)*.77
                gap.append(float(np.min(rank)))
                low.append(float(np.percentile(rank,.8)))
            score=min(gap)+np.mean(gap)*.482+min(low)*.3+.045*np.linalg.norm(mid[:2])
            if best is None or score>best[0]:best=score,w,gap
        candidates.append(dict(station=int(tip),score=round(float(best[0]),6),
            year_at_rest=y,view=list(best[1]),adjacent_sightline_m=np.round(best[2],4).tolist(),samples=rows))
candidates.sort(key=lambda a:-a['score'])
assert len(candidates)>0
for q in candidates[:4]:
    print('STATION',q['station'],q['year_at_rest'],q['score'],np.round(q['samples'][3]['position'],3),q['adjacent_sightline_m'],np.round([z['scale'][0]for z in q['samples']],3))
record=dict(SHA256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
  purpose='Photograph one site over three springs. The organ origins were matched to the nearest point of the wind-deformed flower cage. The index is zero-based. The camera is picked for visibility. Appended lenses are for reading the saved specimen only.',
  selected_count=len(candidates),primaries=candidates[:4])
(folder/'terminals.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')

