"""Find a physically compatible branch for one original Avifauna bird.

Does not spawn a bird, save a blend, or invent a mounting location. A zero-
candidate report must be respected. Run on the source-verified R9 native scene.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SOURCE_KEYS={
    'art.json':'f722a07e560954a1f63dba0e29c2d4145a1507cff75997b63a57ff2f8c4c614a',
    'contacts.json':'109ead3be30f50604eec2fa9ca070573c7a9f41afc376c1f2d84d545480267ab',
    'canopy.glb':'4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08',
}
GROUP='Yoshino R9 | A Crown Open to the Sky'
COLLECTION='01 Woody organs'
LIVING='Yoshino R9 | Living outer lateral'
LIVING_MOD='Yoshino R9 | Native bark attachment'
WINDOWS=((1374,1397),(1430,1453),(1625,1648))

def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def get_coords(mesh):
    p=np.empty(len(mesh.vertices)*3,'f')
    mesh.vertices.foreach_get('co',p)
    return p.reshape(-1,3).astype('d')

def norm(v):
    d=np.linalg.norm(v)
    if d<=1e-12: raise ValueError('degenerate axis')
    return v/d

def ring_sections(o):
    """Recover uniform ring-width strips from actual sequential edge connectivity."""
    m=o.data
    edges={tuple(sorted(e.vertices)) for e in m.edges}
    n=len(m.vertices)
    for k in (6,8,10,12,5,7,9,11,13,14,16):
        # Some tubes have one or two sequential cap center vertices.
        for lo,hi in ((0,n),(0,n-1),(1,n),(1,n-1)):
            d=hi-lo
            if d<k*5 or d%k: continue
            rings=np.arange(lo,hi,dtype='i').reshape(-1,k)
            adjacency=sum(tuple(sorted((int(q),int(r)))) in edges
                          for ring in rings for q,r in zip(ring,np.roll(ring,1),strict=True))
            axial=sum(tuple(sorted((int(q),int(r)))) in edges
                      for a,b in zip(rings[:-1],rings[1:]) for q,r in zip(a,b,strict=True))
            if adjacency>=d*.97 and axial>=(d-k)*.96:
                return rings
    return None

def y_at(p,c):
    return np.asarray(p)[c]

def fit(section,ring_ids,center_index,art,support=2):
    """Candidates must have two measured bark contacts on the same near-level twig."""
    win=ring_ids[center_index-support:center_index+support+1]
    rings=section[win]
    c=rings.mean(axis=1)
    tang=norm(c[support+1]-c[support-1])
    delta=np.diff(c,axis=0)
    lens=np.linalg.norm(delta,axis=1)
    if min(lens)<1.e-4: return None
    inner=art['footSpacingM']*.5
    if np.linalg.norm(c[support]-c[0])<inner+.006 or np.linalg.norm(c[-1]-c[support])<inner+.006: return None
    axes=delta/lens[:,None]
    if np.min(axes@tang)<math.cos(math.radians(8)): return None
    up=np.array([0.,0.,1.])
    if abs(tang[2])>math.sin(math.radians(art['artEnvelope']['maxAbsBranchInclinationDeg'])): return None
    nor=norm(up-tang*tang[2]);side=np.cross(nor,tang)
    axis=(c-c[support])@tang
    if not np.all(np.diff(axis)>0.): return None
    chord_error=float(np.max(np.linalg.norm(c-(c[support]+axis[:,None]*tang),axis=1)))
    if chord_error>.002: return None
    u=rings-c[:,None,:]
    rad=np.linalg.norm(u-(u@tang)[...,None]*tang,axis=2)
    med=np.median(rad,axis=1)
    if np.any(med<=0.) or np.max(np.abs(rad-med[:,None]))>.0012: return None
    a,b=np.interp((-inner,inner),axis,med)
    lo=art['gripRadiusM']['min']; hi=art['gripRadiusM']['max']
    if not (lo<a<hi and lo<b<hi and abs(a-b)<=.00020): return None
    # Surface ray-test later determines actual bark radius, not only vertex ring estimates.
    return c[support],tang,nor,side,float(a),float(b),float(chord_error)

def section_cast(bvh,fit_row,art):
    c,t,n,s,a,b,curve=fit_row
    half=art['footSpacingM']*.5
    radii=[]
    for sign, predicted in ((-1.,a),(1.,b)):
        center=c+sign*half*t
        origin=Vector(center+.016*n)
        hit,normal,_,distance=bvh.ray_cast(origin,Vector(-n),.022)
        if hit is None or normal is None or normal.dot(Vector(n))<math.cos(math.radians(22)): return None
        rv=float(np.dot(np.asarray(hit)-center,n))
        if abs(rv-predicted)>.00075: return None
        radii.append(rv)
    lo,hi=art['gripRadiusM']['min'],art['gripRadiusM']['max']
    if not all(lo<r<hi for r in radii) or abs(radii[0]-radii[1])>.00022: return None
    r=sum(radii)*.5
    # Local Blender axis basis: glTF +X→X, +Y→Z, +Z→-Y.
    return dict(center=c.tolist(),location=(c+r*n).tolist(),basis_columns=[t.tolist(),s.tolist(),n.tolist()],
                foot_radii_m=radii,bark_r_m=r,local_curvature_deviation_m=curve,
                orientation_inclination_deg=math.degrees(math.asin(abs(t[2]))))

def read_frame(scene,f):
    scene.frame_set(f);bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()

def clear_air(tree,owner,row):
    """Reject neighboring woody geometry entering the body or the foot corridor."""
    c=np.asarray(row['location'])
    t,s,n=map(np.asarray,row['basis_columns'])
    for p in (c+.037*n+.024*s,c+.047*n-.036*s):
        # Canopy art length is 145 mm; the body is smaller than its unobstructed tail length.
        if any(label!=owner for loc,label,d in tree.find_range(Vector(p),.048)): return False
    return True

def find(args):
    artroot=args.art_dir.resolve()
    for name,dig in SOURCE_KEYS.items():
        assert sha(artroot/name)==dig,name
    art=json.loads((artroot/'art.json').read_text())
    assert art['assetId']=='anuxeve.avifauna.ordinary.v1'
    contacts=json.loads((artroot/'contacts.json').read_text())
    assert contacts['units']=='m' and len(contacts['digits'])==8
    scene=bpy.context.scene
    assert GROUP in bpy.data.node_groups
    if not args.report.exists():
        receipt=json.loads(args.crown_receipt.read_text())
        habitat=json.loads(args.habitat_receipt.read_text()) if args.habitat_receipt else None
        if args.live_native_audit:
            # No fabricated output hash: the authorized in-memory author provides
            # the matched before/after receipt for this exact still-loaded scene.
            assert not receipt.get('generated_sha256')
            assert receipt['parent_sha256']==sha(bpy.data.filepath)
            assert receipt['original_wood_mesh_objects']==1503 and len(receipt['native_geometry_readback'])==9
            assert receipt['original_corymb_template_group_preserved']
            assert sum(o.modifiers.get(GROUP) is not None for o in scene.objects)==receipt['architecture_participants']
        else:
            if habitat:
                assert habitat['generated_sha256']==sha(bpy.data.filepath)
                assert habitat['yoshino_crown_source_sha256']==receipt['generated_sha256']
            else:
                assert receipt['generated_sha256']==sha(bpy.data.filepath)
    else: raise FileExistsError(args.report)
    trees={o.name:o for o in bpy.data.collections[COLLECTION].objects if o.type=='MESH'}
    if habitat:
        assert habitat['new_woody_mesh']==LIVING
        if args.live_native_audit:
            assert habitat['live_native_audit'] and habitat['yoshino_crown_source_sha256']==sha(bpy.data.filepath)
        assert all(r['distance_to_native_calculated_root_m']<3.e-6 and r['measured_inset_below_parent_bark_m']>.001
                   for r in habitat['root_and_growth'] if r['visible'])
        twig=bpy.data.objects[LIVING]
        assert twig.modifiers.get(LIVING_MOD) and twig['native_parent']==habitat['original_wood_host']
        assert twig['native_parent'] in trees
        trees[LIVING]=twig
    rings={n:rr for n,o in trees.items() if (n==LIVING or re.match(r'^B\d\d\.',n)) and len(o.data.vertices)>=24
           and (rr:=ring_sections(o)) is not None}
    if habitat:
        assert LIVING in rings,'Actual living twig does not expose its verified support rings'
    assert rings,'No recognized sequential native woody rings'
    chosen=None
    for start,end in WINDOWS:
        g=read_frame(scene,start)
        cache={}
        pool=[]
        labels=list(sorted(trees))
        vertices=[get_coords(trees[n].evaluated_get(g).data) for n in labels]
        kt=KDTree(sum(len(p) for p in vertices))
        for i,pts in enumerate(vertices):
            for q in pts: kt.insert(Vector(q),i)
        kt.balance()
        for n,rr in rings.items():
            o=trees[n];p=get_coords(o.evaluated_get(g).data)
            if p.shape!=(len(o.data.vertices),3): continue
            n_support=4 if n==LIVING else 2
            for i in range(n_support,len(rr)-n_support):
                try: q=fit(p,rr,i,art,n_support)
                except ValueError: continue
                if q is None or not (3.2<=q[0][2]<=6.6 and 1.2<=np.linalg.norm(q[0][:2])<=3.8): continue
                bvh=cache.get(n)
                if bvh is None: bvh=cache[n]=BVHTree.FromObject(o,g,deform=True)
                row=section_cast(bvh,q,art)
                if not row or not clear_air(kt,labels.index(n),row): continue
                nom=art['gripRadiusM']['nominal']
                score=abs(row['bark_r_m']-nom)*400+row['orientation_inclination_deg']*.027
                pool.append((score,n,i))
        del kt,vertices,cache,g
        # Do not recompute the entire scene separately for each candidate and date.
        shortlist=sorted(pool)[:18]
        results={(n,i):[] for _,n,i in shortlist}
        print('YOSHINO_R9_PERCH_CANDIDATES',start,len(pool),len(shortlist),flush=True)
        for f in range(start,end+1):
            if not results: break
            g=read_frame(scene,f);per_mesh={}
            for n,i in list(results):
                o=trees[n];rr=rings[n]
                if n not in per_mesh:
                    per_mesh[n]=(get_coords(o.evaluated_get(g).data),BVHTree.FromObject(o,g,deform=True))
                p,bvh=per_mesh[n]
                try:q=fit(p,rr,i,art,4 if n==LIVING else 2)
                except ValueError:q=None
                row=section_cast(bvh,q,art) if q else None
                if row is None:
                    del results[n,i]; continue
                row['frame']=f; results[n,i].append(row)
        if results:
            for _,n,i in shortlist:
                if (n,i) not in results: continue
                rows=results[n,i]; rr=rings[n]
                drift=max(r['bark_r_m'] for r in rows)-min(r['bark_r_m'] for r in rows)
                if drift>.00023: continue
                rad=4 if n==LIVING else 2
                chosen=dict(wood_object=n,native_ring_vertex_ids=rr[i-rad:i+rad+1].tolist(),sampled_frames=rows,
                            verified_original_wood_host=habitat['original_wood_host'] if n==LIVING else n,
                            maximum_radius_drift_m=drift,window=[start,end])
                break
        if chosen:break
    with args.report.open('x') as f:
        json.dump(dict(art=art['assetId'],hashed_input=sha(bpy.data.filepath),adult_mount=chosen,
                       not_a_published_or_rendered_bird=True,live_native_audit=args.live_native_audit,
                       audit='Original radius and bark surface rechecked at both feet at each sampled adult frame; neighboring woody clearance checked at first frame. No claim of load capacity or climate suitability.'),f,indent=2)
        f.write('\n')
    print('YOSHINO_R9_PERCH_FIT',bool(chosen),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--report',required=True,type=Path)
    p.add_argument('--crown-receipt',required=True,type=Path)
    p.add_argument('--art-dir',required=True,type=Path)
    p.add_argument('--live-native-audit',action='store_true')
    p.add_argument('--habitat-receipt',type=Path)
    find(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
