"""Independent actual native V178 new two physical leaves and coherent
existing habitat colour/field source. Old raw actor geometry and original
clock stock checked by original V17522 independent stock path."""
import json,hashlib
from pathlib import Path
import numpy as np
from verify_native_maple_v173_physical_palmate_fields import attrs,coords
def H(x):return hashlib.sha256(x).hexdigest()
def static(S,D,leaf,habitat,loam):
    p=json.load(open(leaf/'source-proof.json'));r=(leaf/'actual-first-two-physical-palmate-venation-source.json').read_bytes();a=json.loads(r);assert p['actual_candidate_ready']and H(r)==p['actual_new_source_sha256']
    original=D.objects['Independent maple actual serrated physical palmate leaf cohorts'];o=D.objects['V176 first two true physically veined maple leaves'];m=o.data
    assert len(original.data.vertices)==525548 and len(original.data.polygons)==868852 and len(m.vertices)==4840 and len(m.polygons)==9664
    old=original.data;oldids=attrs(old,'leaf_id');ids=attrs(m,'leaf_id');loc=attrs(m,'leaf_local');V=coords(m);pr=attrs(m,'V176 actual primary radial vein','f4');sec=attrs(m,'V176 actual lateral branch vein','f4');under=attrs(m,'V176 actual paired underside','f4');F=[];M=[];i=0
    oldfields={}
    newfields={}
    for k in ('host','id','birth','duration','retire','offset','fallstart','host_alt','attach_station','edge_start','edge_end','leader_birth','leader_extension','corrected','drift'):
        t='i4'if k in ('host','id','host_alt')else'f4';d=3 if k=='drift'else 1;oldfields[k]=attrs(old,'leaf_'+k,t,d);newfields[k]=attrs(m,'leaf_'+k,t,d)
    for q in a:
        actor=q['id'];v=np.asarray(q['vertices'],'f4');n=len(v);sl=slice(i,i+n);oldidx=np.flatnonzero(oldids==actor)
        assert np.array_equal(V[sl],v)and np.all(ids[sl]==actor)and np.array_equal(loc[sl],np.arange(n))and np.array_equal(pr[sl],np.asarray(q['primary_vein'],'f4')) and np.array_equal(sec[sl],np.asarray(q['secondary_vein'],'f4'))
        assert np.array_equal(under[sl],np.r_[np.zeros(24+(n-24)//2),np.ones((n-24)//2)].astype('f4'))
        for k,a0 in oldfields.items():assert np.all(a0[oldidx]==a0[oldidx[0]])and np.all(newfields[k][sl]==a0[oldidx[0]])
        F.extend(tuple(i+k for k in x)for x in q['faces']);M.extend(q['roles']);i+=n
    assert i==len(V)and all(tuple(f.vertices)==x for f,x in zip(m.polygons,F))and [f.material_index for f in m.polygons]==M
    base=o.modifiers[0].node_group;g=original.modifiers[0].node_group;assert base.use_fake_user and g.name=='V176 old actual source leaves with first pair excluded'
    # Exact original source GN active on new actors. Old original group
    # copy has all old graph nodes with only leaf_id selective deletion
    # added; original output remains source-authoritative on new actor.
    assert set((n.name,n.bl_idname)for n in base.nodes)<=set((n.name,n.bl_idname)for n in g.nodes)
    assert len([n for n in g.nodes if n.bl_idname=='GeometryNodeDeleteGeometry'])==len([n for n in base.nodes if n.bl_idname=='GeometryNodeDeleteGeometry'])+1
    for ob in (base,g):assert all(f.driver.is_simple_expression and f.driver.is_valid for f in ob.animation_data.drivers)
    hp=json.load(open(loam/'source-proof.json'));hr=(habitat/'actual-seedling-microhabitat-source.json').read_bytes();raw=(loam/'actual-existing-actor-coherent-loam-material-source.json').read_bytes();field=(loam/'actual-source-local-coherent-loam-field.raw').read_bytes();assert hp['actual_candidate_ready']and H(hr)==hp['actual_parent_microhabitat_geometry_sha256']and H(raw)==hp['actual_particle_material_source_sha256']and H(field)==hp['actual_packed_local_field_source_sha256'];oldrows=json.loads(hr);newrows=json.loads(raw)
    m=D.objects['V175 actual physical seeded loam grain litter moss microhabitat'].data;ids=attrs(m,'v175_loam_id');C=attrs(m,'V177 actual coherent source grain RGB','f4',3);R=attrs(m,'V177 actual coherent source grain roughness','f4');K=attrs(m,'V177 actual source substrate context','f4',3);i=0
    for a0,b in zip(oldrows,newrows):
        assert a0['id']==b['id'];n=len(a0['actual_vertices']);sl=slice(i,i+n);assert np.all(ids[sl]==a0['id'])and np.array_equal(C[sl],np.tile(np.asarray(b['actual_new_coherent_rgb'],'f4'),(n,1))) and np.all(R[sl]==np.float32(b['actual_roughness']))and np.array_equal(K[sl],np.tile(np.asarray([b['actual_local_damp'],b['actual_local_organic'],b['actual_local_mineral']],'f4'),(n,1)));i+=n
    assert i==len(m.vertices)
    im=D.images['V177 actual local coherent source loam field'];assert tuple(im.size)==(256,256)and im.packed_file and im.colorspace_settings.name=='Non-Color';x=np.empty(len(im.pixels),'f4');im.pixels.foreach_get(x);assert H(np.rint(np.clip(x,0,1)*255).astype('u1').tobytes())==H(field)
    soil=D.objects['Triangulated actual independent source grade'].data.materials[0];assert soil.name=='V177 actual coherent damp shaded loam substrate'and any(n.bl_idname=='ShaderNodeTexImage'and n.image==im for n in soil.node_tree.nodes)
    return {'actual_v178_two_new_physical_leaf_source_vertices':4840,'actual_v178_two_new_physical_leaf_source_faces':9664,'actual_v178_original_actor_fields_exact':True,'actual_v178_old_original_leaf_raw_source_preserved':True,'actual_v178_original_leaf_clock_group_retained':True,'actual_v178_all920_existing_habitat_source_material_fields_exact':True,'actual_v178_packed_actual_coherent_loam_field_exact':True}
