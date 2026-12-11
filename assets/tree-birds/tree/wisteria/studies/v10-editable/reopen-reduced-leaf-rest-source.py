"""Propose one common per-site Wisteria leaf rest policy on actual Blender captures.

Only compound leaf tissue is rotated; the explicit stemJoint mesh does not move.
Every accepted candidate must introduce no raw-object pair and no blade pair in
any active supplied pose, while strictly reducing the sum. Whole-scene reopen
validation of re-exported source remains required.
"""
import collections, hashlib, itertools, json, math
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

def bbox(v):
    return tuple(min(p[k] for p in v) for k in range(3)), tuple(max(p[k] for p in v) for k in range(3))
def near(a,b):
    return all(a[0][k]<=b[1][k] and b[0][k]<=a[1][k] for k in range(3))
def bvh(v,f):
    return BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.0)

def capture(obj_path, index, allowed=None):
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    result=bpy.ops.wm.obj_import(filepath=obj_path,forward_axis='Y',up_axis='Z',
                                 use_split_objects=True,use_split_groups=False)
    if result!={'FINISHED'}: raise RuntimeError("Cannot import candidate")
    byname={g["name"]:g for g in index["groups"]}
    if allowed is not None:
        bounds={}
        for ob in bpy.context.scene.objects:
            b=bbox([ob.matrix_world@Vector(p) for p in ob.bound_box]);bounds[ob.name]=b
        envelopes=[]
        for name,g in byname.items():
            if g.get('site') not in allowed:continue
            A=Vector(g["pivot"]); lo,hi=bounds[name]
            rad=(Vector([max(abs(A[k]-lo[k]),abs(A[k]-hi[k])) for k in range(3)])).length+.00003
            envelopes.append(band(A,rad))
        byname={name:g for name,g in byname.items() if any(near(bounds[name],x) for x in envelopes)}
    groups={}
    roots={}
    for ob in bpy.context.scene.objects:
        g=byname.get(ob.name)
        if g is None:continue
        me=ob.data;me.calc_loop_triangles()
        vs=[ob.matrix_world@v.co for v in me.vertices]
        ts=[tuple(t.vertices) for t in me.loop_triangles]
        if not vs or not ts: raise ValueError("Absent geometry "+g["id"])
        bits=[]
        joint=set()
        if g["kind"]=="compoundLeaf":
            lookup={}
            for s in g["surfaces"]:
                for poly in range(s["firstFace"],s["firstFace"]+s["faces"]):
                    lookup[poly]=s["role"]
            assert len(lookup)==len(me.polygons),(g["id"],len(lookup),len(me.polygons))
            for tri in me.loop_triangles:
                role=lookup[tri.polygon_index]
                if role=="stemJoint":joint.update(tuple(tri.vertices))
                bits.append(role=="blade")
            if not joint or not any(bits):raise ValueError("Missing plant organ semantics "+g["id"])
            A=Vector(g["pivot"])
            assert g["site"] not in roots,g["site"]
            if allowed is None or g["site"] in allowed:roots[g["site"]]=(g["id"],g["owner"],A,joint)
        groups[g["id"]]=(vs,ts,bbox(vs),bvh(vs,ts),bits)
    if len(groups)!=len(byname):
        raise ValueError("Object list changed")
    return groups,roots

def band(A,extent):
    return tuple(x-extent for x in A),tuple(x+extent for x in A)

def hits(groups,id,obj,near_names):
    raw=set(); blade=set(); other_blade=set()
    for n in near_names:
        if n==id:continue
        other=groups[n]
        if not near(obj[2],other[2]):continue
        actual=obj[3].overlap(other[3])
        if not actual:continue
        raw.add(n)
        if any(obj[4][i] for i,_ in actual):blade.add(n)
        if other[4] and any(other[4][j] for _,j in actual):other_blade.add(n)
    return raw,blade,other_blade

def rotated(obj,A,joint,axis,angle):
    R=Matrix.Rotation(angle,3,Vector(axis))
    after=[p if i in joint else A+R@(p-A) for i,p in enumerate(obj[0])]
    return after,obj[1],bbox(after),bvh(after,obj[1]),obj[4]

def contact_weight(hits):
    return sum(map(len,hits))

def scene_key(x):
    m=x["manifest"]
    return f"{m['age']:g}/{m['day']}"

def collect_rank(states):
    rank=collections.Counter()
    for key,(g,roots) in states.items():
        for site,(id,owner,A,joint) in roots.items():
            cur=g[id]
            names=[n for n,shape in g.items() if n!=id and near(cur[2],shape[2])]
            raw,blade,other_blade=hits(g,id,cur,names)
            rank[site]+=len(raw-{owner})+len(blade)+len(other_blade)
    return rank

def solve_states(states, max_sites=32):
    ranking=collect_rank(states)
    ordered=sorted((k for k,n in ranking.items() if n>0),key=lambda k:(-ranking[k],k))
    selected=ordered[:max_sites]
    angles=(.08,.13962634,.20943951,.27925268,.34906585)
    axis_options=[]
    for i in range(16):
        a=math.pi*i/8
        k=.55 if i%2 else 0.0
        g=math.sqrt(1-k*k)
        axis_options.append((math.cos(a)*g,math.sin(a)*g,k))
    moves={};summary=[]
    for i,site in enumerate(selected):
        if i%8==0:print('LEAF_FIT_SITE',i,site,flush=True)
        windows={}
        for sc,(groups,roots) in states.items():
            if site not in roots:continue
            id,owner,A,joint=roots[site]
            obj=groups[id]
            extent=max((p-A).length for p in obj[0])+.00003
            swept=band(A,extent)
            names=[n for n,x in groups.items() if n!=id and near(x[2],swept)]
            windows[sc]=(groups,id,owner,A,joint,obj,names,hits(groups,id,obj,names))
        before=sum(contact_weight(w[-1]) for w in windows.values())
        if before==0:continue
        best=None
        for angle in angles:
            for axis in axis_options:
                edits={};results={};score=0
                for sc,(g,id,owner,A,joint,obj,names,raw0) in windows.items():
                    candidate=rotated(obj,A,joint,axis,angle)
                    raw=hits(g,id,candidate,names)
                    if not all(a<=b for a,b in zip(raw,raw0)):break
                    edits[sc]=candidate;results[sc]=raw;score+=contact_weight(raw)
                if len(results)!=len(windows) or score>=before:continue
                if best is None or score<best[0]:best=(score,angle,axis,edits,results)
            if best and best[0]<=before-5:break
        if not best:continue
        score,angle,axis,edits,results=best
        moves[site]=[list(axis),angle]
        row={"site":site,"axis":axis,"angleRadians":angle,"sumBefore":before,"sumAfter":score,"perCapture":{}}
        for sc,(g,id,owner,A,joint,obj,names,base) in windows.items():
            raw=results[sc]
            row["perCapture"][sc]={"objectID":id,"rawRemoved":sorted(base[0]-raw[0]),"bladeRemoved":sorted(base[1]-raw[1]),"otherBladeRemoved":sorted(base[2]-raw[2]),"introducedRaw":[],"introducedBlade":[],"introducedOtherBlade":[]}
            assert all(obj[0][i]==edits[sc][0][i] for i in joint)
            g[id]=edits[sc]
        summary.append(row)
    report={"poses":list(states),"candidates":len(ordered),"pilotSites":len(selected),
            "accepted":len(summary),"sumWeightedExactContactReduction":sum(row["sumBefore"]-row["sumAfter"] for row in summary),
            "policy":moves,"adjustments":summary,
            "limits":"Actual imported triangle surfaces, rest-only rigid leaf tissue around fixed bark pivot; original joint vertices fixed. Holds actual site IDs across yearly cohorts. Independent source-export reopen required; no wind, interval or coplanar guarantee."}
    print("SHARED_REST",json.dumps(report,separators=(",",":")),flush=True)

def read_captures(allowed):
    import sys,os
    def put(text):
        f=os.memfd_create('wisteria-model')
        with os.fdopen(f,'wb',closefd=False) as h:h.write(text.encode())
        return f, '/proc/%s/fd/%s'%(os.getpid(),f)
    for line in sys.stdin:
        obj=json.loads(line)
        mf,material=put(obj.pop('mtl'))
        of,path=put(obj.pop('obj').replace('mtllib wisteria.mtl','mtllib '+material.rsplit('/',1)[1],1))
        try:
            index=obj["manifest"]; key=scene_key(obj)+(('#candidate' if obj['candidate'] else '#base') if 'candidate' in obj else '')
            groups,roots=capture(path,index,allowed)
        finally:
            os.close(mf);os.close(of)
        del obj,index
        print('LEAF_PREPARED',key,len(groups),flush=True)
        yield key,(groups,roots)
        del groups,roots

def all_leaf_pairs(groups,roots):
    result={"raw":set(),"blade":set(),"ownerBlade":set(),"jointGeometry":{}}
    for site,(id,owner,A,joint) in roots.items():
        this=groups[id]
        result["jointGeometry"][site]=(tuple(A),tuple(sorted(tuple(this[0][j]) for j in joint)))
        names=[n for n,shape in groups.items() if n!=id and near(this[2],shape[2])]
        raw,blade,other_blade=hits(groups,id,this,names)
        for n in raw:result["raw"].add(tuple(sorted((id,n))))
        for n in blade:result["blade"].add((id,n))
        for n in other_blade:result["blade"].add((n,id))
        if owner in blade:result["ownerBlade"].add(id)
    return result

def replay(stream):
    old={}
    for k,(groups,roots) in stream:
        key,choice=k.rsplit('#',1)
        now=all_leaf_pairs(groups,roots)
        del groups,roots
        if choice=='base':
            old[key]=now
            continue
        before=old.pop(key)
        joints={site for site in before["jointGeometry"] if now["jointGeometry"].get(site)!=before["jointGeometry"][site]}
        report={"scene":key,"siteIDSetIdentical":before["jointGeometry"].keys()==now["jointGeometry"].keys(),"changedJointDefinitions":sorted(joints)}
        for k in ("raw","blade","ownerBlade"):
            report[k]={"before":len(before[k]),"after":len(now[k]),"added":sorted(now[k]-before[k]),"removed":sorted(before[k]-now[k])}
        print("INDEPENDENT_WISTERIA_REPLAY",json.dumps(report,separators=(",",":")),flush=True)

replay(read_captures(set(["arm4.side0/n6","arm3.side0.shoot1/n0","arm1.side2/n5","arm0.side0/n4","arm5.side1/n6","arm5.side0/n4"])))