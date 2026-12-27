"""Closed visible source topology throughout distinct R6 Maple growth.
New child aperture is sealed by actual parent quad cells until birth. Then
true shared collar is introduced and the physical growth front is capped.
Only produced ring rows and child collar are visible. No inactive future
canopy. Pure source age topology/shape proof, no native collision or art claim.
"""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v14 import pose,smooth,grade

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def lookup(D):
    P=np.asarray(D['wood_vertices'],'f8');res={}
    for a in D['axis_records']:
        d={};rr=np.asarray(a['source_rings'],'f8');start=0 if a['id']==0 else 1
        for j,row in enumerate(a['mesh_rings'],start):
            actual=P[row]
            for k,pt in enumerate(rr[j]):
                ix=np.nonzero(np.all(actual==pt,axis=1))[0];assert len(ix)==1;d[j,k]=row[int(ix[0])]
        res[a['id']]=d
    return res

def visible(D,L,age):
    A=D['axis_records'];active=set();front={};verts=set();progress={}
    for a in A:
        i=a['id'];s=np.asarray(a['source_station_fraction'],'f8');u=float(smooth((age-a['birth'])/a['extension']));progress[i]=u
        if u<=0:continue
        if i>0:assert a['parent']in active and progress[a['parent']]>=a['seat']['parent_station_fraction']-1e-10
        active.add(i);j=max(0,min(len(s)-1,int(np.searchsorted(s,u,'left'))));j=max(1,j);front[i]=j;start=0 if i==0 else 1
        for k in range(start,j+1):verts.update(a['mesh_rings'][k-start])
        if i>0:
            for row in a['collar_rows']:verts.update(row)
    faces=[];owner=[]
    for f,i in zip(D['wood_faces'],D['wood_face_owner']):
        if i in active and all(x in verts for x in f):faces.append(tuple(f));owner.append(i)
    caps=0;fills=0
    for a in A:
        i=a['id'];pa=a['parent']
        if i not in active and pa in active:
            # Exact original four parent cells, restored while child dormant.
            p=A[pa];ns=p['sides'];q=L[pa]
            for j,k in a['seat']['removed_parent_cells']:
                t=(q[j,k],q[j,(k+1)%ns],q[j+1,(k+1)%ns],q[j+1,k])
                if all(x in verts for x in t):faces.append(t);owner.append(pa);fills+=1
        if i in active:
            j=front[i];N=len(a['source_station_fraction']);start=0 if i==0 else 1
            if j<N-1:faces.append(tuple(a['mesh_rings'][j-start]));owner.append(i);caps+=1
    C=collections.Counter();orient=collections.Counter();actual=set()
    for f in faces:
        actual.update(f)
        for x,y in zip(f,f[1:]+f[:1]):C[tuple(sorted((x,y)))]+=1;orient[x,y]+=1
    closed=all(n==2 for n in C.values())and all(orient[x,y]==orient[y,x]==1 for x,y in C)
    return dict(age=age,active=active,front=front,source_faces=faces,source_face_owners=owner,verts=actual,actual_boundary_edge_count=sum(v==1 for v in C.values()),actual_nonmanifold_edge_count=sum(v>2 for v in C.values()),actual_closed_oriented=closed,actual_temporary_parent_aperture_cells=fills,actual_temporary_growth_front_caps=caps)

def main(cache,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();prior=json.loads((cache/'source-proof.json').read_bytes());assert H(raw)==prior['actual_local_source_geometry_sha256'];D=json.loads(raw);L=lookup(D);A=D['axis_records'];obs=[];fails=[]
    # Every actual born axis just before/after, exact parent arclength
    # witness already locked from R6 source. Full geometry separately sampled
    # densely enough to include real developmental anchors (not all native).
    t=sorted(set([.3,.85,1.4,2.8,4.7,6.2,8.,12.,17.,21.,27.5]+[round(a['birth']+off,7)for a in A for off in (-.0001,.0001)if a['birth']+off>.04]));
    for age in t:
        z=visible(D,L,age);x=dict(age=age,actual_active_axis_count=len(z['active']),actual_visible_faces=len(z['source_faces']),actual_visible_vertices=len(z['verts']),actual_boundary_edge_count=z['actual_boundary_edge_count'],actual_nonmanifold_edge_count=z['actual_nonmanifold_edge_count'],actual_closed_oriented=z['actual_closed_oriented'],actual_temporary_parent_aperture_cells=z['actual_temporary_parent_aperture_cells'],actual_temporary_growth_front_caps=z['actual_temporary_growth_front_caps']);obs.append(x)
        if not z['actual_closed_oriented']:fails.append(x)
    pose_rows=[]
    for age in (.3,.85,1.4,2.8,4.7,6.2,8.,12.,17.,21.,27.5):
        z=visible(D,L,age);V,ex,act=pose(D,age);F=z['source_faces'];areas=[]
        for f in F:
            p=V[list(f)];areas.append(float(np.linalg.norm(np.sum(np.cross(p,np.roll(p,-1,axis=0)),axis=0))*.5))
        verts=sorted(z['verts']);root=[]
        for a in A:
            if a['role']!='root'or a['id']not in z['active']:continue
            j=z['front'][a['id']];p=V[a['mesh_rings'][j-1]];g=float(np.max(p[:,2]-grade(p[:,:2])));base=V[np.asarray(a['shared_parent_boundary'])].mean(0);reach=float(np.max(np.linalg.norm(p[:,:2]-base[:2],axis=1)));root.append(dict(source_axis=a['id'],actual_front_station=j,actual_tip_above_source_grade_m=g,actual_front_radius_from_shared_root_socket_m=reach));
            if reach>.020 and g>.006:fails.append(dict(age=age,root=a['id'],actual_unseated_distal_active_root_front=True,reach=reach,grade=g))
        p=dict(age=age,actual_only_visible_source_height_m=float(V[verts,2].max()),actual_min_visible_face_area_m2=min(areas),actual_finite_visible_vertices=bool(np.isfinite(V[verts]).all()),actual_closed_oriented=z['actual_closed_oriented'],actual_active_root_front_grade_rows=root);pose_rows.append(p)
        if min(areas)<=1e-14 or not p['actual_finite_visible_vertices']:fails.append(p)
    out.mkdir(mode=0o700);p=dict(scope='Actual produced-ring visible source topology closed over axis onset dates, shape-known source pose checks only at listed dates; no strict dynamic intersection/native/optical acceptance.',actual_source_geometry_sha256=H(raw),actual_source_topology_date_count=len(t),actual_source_pose_date_count=len(pose_rows),actual_source_topology_rows=obs,actual_source_visible_shape_rows=pose_rows,actual_held_count=len(fails),actual_held_rows=fails,actual_candidate_ready=not fails);(out/('source-proof.json'if not fails else 'held-proof.json')).write_bytes(js(p));print(json.dumps({k:v for k,v in p.items()if k not in ('actual_source_topology_rows','actual_held_rows')},indent=2),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cache',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.cache,a.out)
