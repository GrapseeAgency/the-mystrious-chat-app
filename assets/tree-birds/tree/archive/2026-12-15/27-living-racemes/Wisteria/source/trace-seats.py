"""Locate the support of each existing raceme. Sample the exact Fushi native geometry."""
from pathlib import Path
from collections import Counter
import bpy,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Fushi •')
keep=set();targets=[];inventory=Counter()
for o in s.objects:
    if o.type!='MESH' or not o.name.startswith('A · ')or ('__raceme__'not in o.name or not o.name.split('__raceme__')[-1].isdigit())or 'Site' not in o:continue
    inventory['named axes']+=1
    site=o['Site'];stem=site.split('/')[0]
    h= [D.objects.get(n)for n in ('Axil · '+site,'A · '+stem,'Whip · '+stem)]
    may=[a for a in h if a and a.type=='MESH'and a.parent==o.parent]
    if not may:inventory['missing same-parent support']+=1; continue
    M=o.data
    P=[p for p in M.polygons if len(p.vertices)>4]
    if not(len(P)==4 and all(len(p.vertices)==5 for p in P) and len(M.vertices)==65 and [p.index for p in P]==[0,6,7,58]):
        inventory['different axis cage']+=1; continue
    assert set(P[0].vertices)==set(range(5))and set(P[2].vertices)==set(range(10,15))
    targets.append((o,may));keep.add(o);keep.update(may)
print('AXES',len(targets),'SURFACES',len(keep)-len(targets),flush=True)
print('INVENTORY',dict(inventory),flush=True)
assert len(targets)>=138
def abc(x):
    a=np.empty(len(x)*3,dtype='f');x.foreach_get('co',a)
    return a.reshape(-1,3).astype('d')
nom={}
for o,h in targets:
    k=o.data.shape_keys
    cage=abc(o.data.vertices)
    p=[{
       'name':j.name,
       'max_difference_mm':float(np.max(np.linalg.norm(abc(j.data)[:20]-cage[:20],axis=1))*1000.)
    }for j in k.key_blocks]if k else []
    nom[o.name]=dict(hosts=[x.name for x in h],base=cage[:20].tolist(),has_shape_keys=bool(k),sweeps=p,
                    tag=o['Site'],visibility_clock=[float(x.co.x)for x in o.animation_data.action.fcurves.find('hide_render').keyframe_points],seen=[])
for o in list(keep):
    p=o.parent
    while p:keep.add(p);p=p.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def matrix(o):return np.array(o.matrix_world)
for f in (625,637,649,660,670,680,695,706,720,733,749,765,1009,1023,1037,1052,1061,1068,1078,1092):
    s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();cache={};active=0
    for o,hosts in targets:
        a=o.evaluated_get(d)
        if a.hide_render or not a.data or a.scale[0]<.12:continue
        M=matrix(a); P=M[:3,:3];I=np.linalg.inv(P); T=M[:3,3]
        B=abc(a.data.vertices)[:20]
        C=B.reshape(-1,5,3).mean(1);ws=C@P.T+T
        entry=dict(frame=f,scale=float(np.linalg.norm(P[:,0])),basal_mm=[float(np.linalg.norm(B[z:z+5]-C[z//5],axis=1).mean()*1000)for z in (0,5,10,15)],hosts={})
        for h in hosts:
            w=h.evaluated_get(d)
            if w.hide_render:continue
            if h.name not in cache:
                V0=abc(w.data.vertices);Q=matrix(w)
                V0=V0@Q[:3,:3].T+Q[:3,3]
                valid=[list(p.vertices)for p in w.data.polygons if not(w.data.materials and w.data.materials[p.material_index] and 'Bud scales' in w.data.materials[p.material_index].name)]
                assert len(valid)>0,h.name
                # Tubular source hull, used only for a local size hint.
                home=h.data
                is_a=h.name.startswith('A · ')
                o0=w.data if is_a else home
                raw=abc(o0.vertices)
                if not is_a and 'Fushi · seated offset' in home.attributes:
                    x=np.empty(len(raw)*3,dtype='f');home.attributes['Fushi · seated offset'].data.foreach_get('vector',x)
                    raw+=x.reshape(-1,3)
                n=len(o0.polygons[0].vertices) if is_a else (5 if h.name.startswith('Axil') else 6)
                length=len(raw) if is_a else (15 if n==5 else 132)
                tube=None
                if n>=5 and length%n==0 and length>n:
                    rings=(raw[:length]@Q[:3,:3].T+Q[:3,3]).reshape(-1,n,3)
                    centers=rings.mean(1);rs=np.linalg.norm(rings-centers[:,None,:],axis=2).mean(1)
                    tube=(centers,rs)
                cache[h.name]=(BVHTree.FromPolygons(V0.tolist(),valid),tube)
            bv,tube=cache[h.name]
            info=[]
            for diag in (0,1,2):
                tip=ws[diag]
                loc,N,idx,dis=bv.find_nearest(V(tip))
                if not loc:info.append(None);continue
                diff=np.asarray(loc)-tip
                radius=None
                if tube is not None:
                    line,radius0=tube; axis=line[1:]-line[:-1]
                    q=np.clip(np.einsum('ij,ij->i',tip-line[:-1],axis)/np.maximum(1.e-14,np.einsum('ij,ij->i',axis,axis)),0,1)
                    fp=line[:-1]+q[:,None]*axis
                    v=int(np.linalg.norm(fp-tip,axis=1).argmin())
                    radius=float((radius0[v]*(1-q[v])+radius0[v+1]*q[v])*1e3)
                # displacement and plane normal expressed in the flower's frame.
                # The dot product retains world metre units under animated scale.
                norm=P.T@np.asarray(N)
                pts=[bv.find_nearest(V(v))for v in B[diag*5:diag*5+5]@P.T+T]
                rads=[float((V(v)-q[0]).dot(q[1])*1000)for v,q in zip(B[diag*5:diag*5+5]@P.T+T,pts)]
                info.append(dict(out_mm=float(-diff@np.asarray(N)*1000),nearest_dist_mm=float(dis*1e3),change=(I@diff).tolist(),
                    normal_times_scale=norm.tolist(),rim_mm=rads,center_world_m=tip.tolist(),estimated_tube_radius_mm=radius))
            entry['hosts'][h.name]=info
        if entry['hosts']:
            nom[o.name]['seen'].append(entry);active+=1
    print('SAMPLE',f,active,flush=True)
hero='A · arm2.side2.shoot1__n6__raceme__9'
print('HERO',hero,[(n['frame'],n['scale'], {k:[None if x is None else round(x['out_mm'],4)for x in v]for k,v in n['hosts'].items()})for n in nom[hero]['seen']],flush=True)
print('RACEMES',len(nom),sum(len(a['seen'])for a in nom.values()),flush=True)
Path('flower-probe.json').write_text(json.dumps(nom,indent=2,ensure_ascii=False))
