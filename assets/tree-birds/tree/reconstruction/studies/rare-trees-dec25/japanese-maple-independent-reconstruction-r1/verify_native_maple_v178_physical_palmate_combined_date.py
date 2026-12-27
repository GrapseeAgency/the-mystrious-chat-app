"""Independent literal native physical Maple lamina/petiole source stock;
actual live evaluated source donor geometry and exact old actor clocks.
No optical or terrain-landing authority."""
import json,hashlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def load(source):
    p=Path(source);q=json.loads((p/'source-proof.json').read_bytes());r=(p/'leaf-actor-records.json').read_bytes();assert q['actual_candidate_ready'] and H(r)==q['actual_records_sha256'];v=[]
    for n,t,d in [('leaf-vertices.f32','<f4',3),('leaf-faces.u32','<u4',3),('leaf-face-roles.u8','u1',1),('leaf-vein-mask.f32','<f4',1)]:
        b=(p/n).read_bytes();assert H(b)==q['actual_'+n+'_sha256'];v.append(np.frombuffer(b,t).reshape(-1,d))
    return q,json.loads(r),v
def attrs(m,n,t='i4',d=1):
    a=m.attributes[n];r=np.empty(len(a.data)*d,t);a.data.foreach_get('vector'if d==3 else'value',r);return r.reshape(-1,d)if d>1 else r
def coords(m):
    r=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',r);return r.reshape(-1,3)
def date(bpy,S,D,source,rows,V,age,day,organ,smooth,attachment,leaf):
    q,rec,data=load(source);a0=json.loads(Path(attachment).read_bytes());corr={x['id']:x for x in a0['actual_two_first_opposite_source_attachment_rows']};localpos=data[0];dg=bpy.context.evaluated_depsgraph_get();old=D.objects['Independent maple actual serrated physical palmate leaf cohorts'].evaluated_get(dg).data;new=D.objects['V176 first two true physically veined maple leaves'].evaluated_get(dg).data;meshes=(old,new);ids=np.concatenate([attrs(m,'leaf_id')if len(m.vertices)else np.empty(0,'i4')for m in meshes]);idx=np.concatenate([attrs(m,'leaf_local')if len(m.vertices)else np.empty(0,'i4')for m in meshes]);hosts=np.concatenate([attrs(m,'leaf_host')if len(m.vertices)else np.empty(0,'i4')for m in meshes]);p=np.vstack([coords(m)for m in meshes]);assert not(set(attrs(old,'leaf_id'))&{1920,1921}if len(old.vertices)else set());lp=json.load(open(leaf/'source-proof.json'));lr=(leaf/'actual-first-two-physical-palmate-venation-source.json').read_bytes();assert lp['actual_candidate_ready']and H(lr)==lp['actual_new_source_sha256'];newlocal={r['id']:np.asarray(r['vertices'],'f4').astype('f8')for r in json.loads(lr)};assert set(newlocal)=={1920,1921};expected={};err=0.;count=0
    for x,r in zip(rows,rec):
        v={**x,'source_birth_age':age-(age-x['source_birth_age'])*4}if x.get('juvenile_cohort')else x;Q=V;z=corr.get(x['id'])
        if z:
            u=float(smooth((age-z['actual_leader_birth'])/z['actual_leader_extension']));t=np.clip((z['actual_source_axial_station']-z['actual_source_edge_start_fraction'])/max(1e-8,min(u,z['actual_source_edge_end_fraction'])-z['actual_source_edge_start_fraction']),0,1);Q=V.copy();Q[z['actual_old_original_host_index']]=V[z['actual_old_original_host_index']]*(1-t)+V[z['actual_same_side_living_edge_end_index']]*t
        w=organ(v,age,day,Q);ret=1-float(smooth((age-x.get('source_retirement_age',100.))/.4));alive=w['visible']*ret>=.015 and w['open_fraction']>=.05
        if not alive:continue
        a,b=r['actual_vertex_offset'],r['actual_vertex_count'];seat=Q[x['host_mesh_index']];o=w['open_fraction'];rel=np.asarray(x['petiole_tip'])-np.asarray(x['original_persistent_source_seat']);shift=w['petiole']-(seat+rel*o);E=seat+(newlocal[x['id']]if x['id']in newlocal else localpos[a:a+b].astype('f8'))*o+shift;expected[x['id']]=E
    assert set(ids)==set(expected),(set(ids)-set(expected),set(expected)-set(ids))
    for i,a in expected.items():
        k=np.flatnonzero(ids==i);assert len(k)==len(a) and set(idx[k])==set(range(len(a)))and np.all(hosts[k]==rows[i]['host_mesh_index']);e=float(np.max(np.linalg.norm(p[k]-a[idx[k]],axis=1)));err=max(err,e);count+=len(k)
    assert err<.00059
    return dict(actual_all_visible_physical_leaf_source_ids_exact=True,actual_visible_physical_leaf_widget_vertex_count=count,actual_visible_leaf_count=len(expected),actual_palmate_blade_source_vertex_max_error_m=err)
