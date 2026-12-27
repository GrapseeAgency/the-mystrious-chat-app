"""Independent actual native source verification for six early twig bodies
and own 36 opposing palmate leaf nodes. Source geometry and native actual
positions only, no photographic art or final flight/terrain acceptance."""
import hashlib,json
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v16 import pose,smooth,grade
def H(b):return hashlib.sha256(b).hexdigest()
def values(m,n):
    a=m.attributes[n];v=np.empty(len(a.data),'i4');a.data.foreach_get('value',v);return v
def coords(m):
    a=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def load(p):
    b=(p/'new-juvenile-axillary-shoots.json').read_bytes();q=json.loads((p/'source-proof.json').read_bytes());assert H(b)==q['actual_new_shoot_source_sha256']=='7fddbca2ba73e561de418b3e0a98f389f705c1db8aa9cd8d4d76bafb8f18d808' and q['actual_candidate_ready'];return {x['id']:x for x in json.loads(b)}
def leaf_map(rows):
    result={}
    for i,r in rows.items():
        stem=np.asarray(r['actual_mature_local_vertices']);local=0
        for leaf in r['actual_local_own_leaf_rows']:
            st=stem[leaf['actual_twig_host_vertex_index']];tip=np.asarray(leaf['actual_petiole_tip']);blade=np.asarray(leaf['actual_palmate_blade']);verts=[None]*4+list(blade);n=len(verts)
            for j,p in enumerate(verts):
                if p is not None:result[i,local+j]=(p,st,leaf)
            local+=n
    return result
def static(bpy,S,D,source):
    rows=load(source);assert len(rows)==6 and S['actual_v151_axillary_source_sha256']=='7fddbca2ba73e561de418b3e0a98f389f705c1db8aa9cd8d4d76bafb8f18d808';w=D.objects['V151 actual juvenile opposite short axillary wood'].data;l=D.objects['V151 actual opposite own twig palmate leaves'].data
    idx=values(w,'v15_id');local=values(w,'v15_local');host=values(w,'v15_host');assert set(idx)==set(rows)
    for i,j,h,p in zip(idx,local,host,coords(w)):assert h==rows[int(i)]['actual_host_vertex'] and np.array_equal(p,np.asarray(rows[int(i)]['actual_mature_local_vertices'][int(j)],'f4'))
    expected=leaf_map(rows);n=0
    for i,j,h,p in zip(values(l,'v15_id'),values(l,'v15_local'),values(l,'v15_host'),coords(l)):
        assert h==rows[int(i)]['actual_host_vertex']
        if (i,j)in expected:assert np.array_equal(p,np.asarray(expected[i,j][0],'f4'));n+=1
    assert n==len(expected);return dict(actual_six_juvenile_twig_source_local_geometry_exact=True,actual_36_own_opposed_palmate_source_blade_vertices_exact_count=n)
def date(bpy,S,D,source,Q,age,day):
    rows=load(source);V,_,_=pose(Q,age);dg=bpy.context.evaluated_depsgraph_get();w=D.objects['V151 actual juvenile opposite short axillary wood'].evaluated_get(dg).data;l=D.objects['V151 actual opposite own twig palmate leaves'].evaluated_get(dg).data
    active={i:r for i,r in rows.items()if r['actual_birth']<age<r['actual_woody_retirement']};idx=values(w,'v15_id')if len(w.vertices)else [];local=values(w,'v15_local')if len(w.vertices)else [];assert set(idx)==set(active)
    err=[]
    for i,j,p in zip(idx,local,coords(w)):
        r=active[int(i)];g=float(smooth((age-r['actual_birth'])/r['actual_extension_duration']));expected=V[r['actual_host_vertex']]+g*np.asarray(r['actual_mature_local_vertices'][int(j)]);err.append(float(np.linalg.norm(p-expected)))
    maxwood=max(err,default=0);assert maxwood<.00059
    leaf0=leaf_map(rows);expected={}
    for (i,j),(p,pivot,r)in leaf0.items():
        if i not in active:continue
        leafgain=float(smooth((age-r['actual_birth_year'])/.13))*float(smooth((day-78)/36));life=(1-float(smooth((day-343)/17)))*(1-float(smooth((age-r['actual_retire_year']+.25)/.25)))
        if leafgain<=.035 or life<=.015:continue
        tree=active[i];grow=float(smooth((age-tree['actual_birth'])/tree['actual_extension_duration']));host=V[tree['actual_host_vertex']];seat=host+grow*pivot;land=seat+np.array([.08,-.045,0.]);land[2]=grade(land[:2])+.012;fall=float(smooth((day-298)/6));expected[i,j]=host+grow*(pivot+(p-pivot)*leafgain)+(land-seat)*fall
    actual=set();err=[]
    for i,j,p in zip(values(l,'v15_id')if len(l.vertices)else [],values(l,'v15_local')if len(l.vertices)else [],coords(l)):
        k=(int(i),int(j))
        if k not in leaf0:continue
        assert k in expected;actual.add(k);err.append(float(np.linalg.norm(p-expected[k])))
    assert actual==set(expected);maxleaf=max(err,default=0.);assert maxleaf<.00060
    return dict(actual_visible_juvenile_wood_ids=sorted(active),actual_native_source_juvenile_wood_max_error_m=maxwood,actual_native_source_own_palmate_blade_count=len(expected),actual_native_source_own_palmate_blade_max_error_m=maxleaf)
