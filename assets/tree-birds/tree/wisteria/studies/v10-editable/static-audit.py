"""Static broad/narrow phase audit for the exact exported Wisteria mesh."""
import collections
import hashlib
import itertools
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy

def run(obj_path, index_path):
    with open(index_path, encoding="utf-8") as f:
        index=json.load(f)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.ops.wm.obj_import(filepath=obj_path, forward_axis='Y', up_axis='Z',
                          use_split_objects=True, use_split_groups=False)
    info={g["name"]:g for g in index["groups"]}
    items=[]
    for o in bpy.context.scene.objects:
        it=info.get(o.name)
        if not it or it["kind"] not in {"wood","flower","compoundLeaf"}:
            continue
        mesh=o.data
        mesh.calc_loop_triangles()
        coords=[o.matrix_world@v.co for v in mesh.vertices]
        tris=[tuple(t.vertices) for t in mesh.loop_triangles]
        role_by_poly={}
        for span in it.get("surfaces",[]):
            for j in range(span["firstFace"],span["firstFace"]+span["faces"]):
                if j in role_by_poly:
                    raise ValueError("Invalid overlapping roles "+it["id"])
                role_by_poly[j]=span["role"]
        if it.get("surfaces") and len(role_by_poly)!=len(mesh.polygons):
            raise ValueError("Surface-role count differs "+it["id"])
        tri_role=[role_by_poly.get(t.polygon_index,"unclassified") for t in mesh.loop_triangles]
        if not coords or not tris:
            continue
        mins=tuple(min(v[i] for v in coords) for i in range(3))
        maxs=tuple(max(v[i] for v in coords) for i in range(3))
        items.append((it,coords,tris,mins,maxs,BVHTree.FromPolygons(coords,tris,all_triangles=True,epsilon=0.0),tri_role))
    cell=.095
    bins=collections.defaultdict(list)
    for i,a in enumerate(items):
        ranges=[range(math.floor(lo/cell),math.floor(hi/cell)+1) for lo,hi in zip(a[3],a[4])]
        for key in itertools.product(*ranges):
            bins[key].append(i)
    pairs=set()
    for slot in bins.values():
        pairs.update(itertools.combinations(slot,2))
    targets={("compoundLeaf","compoundLeaf"),("compoundLeaf","wood"),("flower","flower"),("flower","wood"),("wood","wood"),("compoundLeaf","flower")}
    hist=collections.Counter()
    role_hist=collections.Counter()
    examples=collections.defaultdict(list)
    pair_ids=collections.defaultdict(list)
    for i,j in sorted(pairs):
        a,b=items[i],items[j]
        if any(a[3][k]>b[4][k] or b[3][k]>a[4][k] for k in range(3)):
            continue
        ak,bk=a[0]["kind"],b[0]["kind"]
        category=tuple(sorted((ak,bk)))
        if category not in targets:
            continue
        hits=a[5].overlap(b[5])
        if not hits:
            continue
        key="/".join(category)
        if category==("wood","wood"):
            if a[0]["owner"]==b[0]["id"] or b[0]["owner"]==a[0]["id"]: key+="/directParent"
            elif a[0]["owner"] and a[0]["owner"]==b[0]["owner"]: key+="/siblings"
            else: key+="/unrelated"
        elif "wood" in category:
            leaf,wood=(a,b) if bk=="wood" else (b,a)
            underlying=leaf[0]["owner"]
            parent=info.get(underlying.replace("/","__"),{}) if underlying else {}
            if leaf[0]["kind"]=="flower":
                underlying=parent.get("owner")
            key+= "/owner" if wood[0]["id"]==underlying else "/unrelated"
        hist[key]+=1
        roles={tuple(sorted((a[6][ai],b[6][bi]))) for ai,bi in hits}
        for roles_pair in roles:
            role_hist[key+": "+" + ".join(roles_pair)]+=1
        pair_ids[key].append([a[0]["id"],b[0]["id"]])
        if len(examples[key])<5:
            examples[key].append([a[0]["id"],b[0]["id"],len(hits)])
    dominant=collections.Counter()
    for left,right in pair_ids["flower/flower"]:
        l,r=sorted((left.split("/fl")[0],right.split("/fl")[0]))
        dominant[(l,r)]+=1
    floralOwners=collections.Counter()
    for (l,r),cnt in dominant.items():
        if l!=r: floralOwners[l]+=cnt; floralOwners[r]+=cnt
    listed_parents={frozenset(x) for x in pair_ids["wood/wood/directParent"]}
    absent_expected=[(x["id"],x["owner"]) for x in info.values() if x["kind"]=="wood" and x["owner"] and frozenset((x["id"],x["owner"])) not in listed_parents]
    all_count=len(bpy.context.scene.objects)
    digest=hashlib.sha256(json.dumps(pair_ids,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    print("WISTERIA_CONTACT_RECEIPT",json.dumps({"age":index["age"],"day":index["day"],
          "indexedObjects":len(info),"importedObjects":all_count,"classifiedMeshes":len(items),"kindCounts":collections.Counter(o["kind"] for o in info.values()),
          "broadBinCandidates":len(pairs),"rawDetectedPairs":hist,
          "rawPairListHash":digest,"missingParentSurfaceIntersections":absent_expected,"highestCrossRacemePairs":[[l,r,n] for (l,r),n in dominant.most_common(15) if l!=r],"highestRacemeNodes":floralOwners.most_common(10),"surfaceRoleCountsNonExclusive":role_hist,"examples":examples,
          "limits":"Static exported triangle BVH sample only. No pair exempted; owner does not imply intentional. Does not prove coplanar contact, containment, or swept/temporal clearance."},sort_keys=True))
    by_id={x[0]["id"]:x for x in items}
    for child,parent in absent_expected:
        c,p=by_id[child],by_id[parent]
        counts=[]
        for direction in [Vector((2.1,1.3,.9)),Vector((-.6,1.38,2.1)),Vector((1.6,-2.1,.83))]:
            direction.normalize()
            yes=0
            for vertex in c[1]:
                ray=vertex.copy();crossings=0
                for _ in range(80):
                    hit=p[5].ray_cast(ray,direction,4.0)
                    if hit[0] is None:break
                    crossings+=1
                    ray=hit[0]+direction*.000002
                yes+=crossings%2
            counts.append(yes)
        print("WISTERIA_CONTAINMENT",json.dumps({"child":child,"parent":parent,"meshVertices":len(c[1]),"insideByRayDirection":counts,"note":"Ray parity tests containment of vertex samples, not welded geometry."}))
    if all_count!=len(info):
        raise ValueError("Object import count differs")
if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    if len(args)!=2:
        raise SystemExit("Provide OBJ path and exact organ-index JSON path after --")
    run(*args)
