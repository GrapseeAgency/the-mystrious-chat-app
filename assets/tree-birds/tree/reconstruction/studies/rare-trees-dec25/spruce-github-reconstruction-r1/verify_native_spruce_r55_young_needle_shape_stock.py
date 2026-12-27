"""Independent actual juvenile physical shape and surface wax readback.
Old R54 geometry stock remains mandatory; all native donor IDs, actual
root/wood seats and mature linked sprays retained. No native launch here."""
import hashlib,json,math,collections
from pathlib import Path
import numpy as np
from derive_d6_r551_actual_juvenile_needle_variant_and_wax_source import opening,sm,wax
def H(b):return hashlib.sha256(b).hexdigest()
def load(p):
 q=(p/'source-proof.json').read_bytes();r=json.loads(q);b=(p/'actual-juvenile-needle-shape-wax-source.json').read_bytes();assert r['actual_candidate_ready']and H(b)==r['actual_source_geometry_sha256'];return q,json.loads(b)
def attr(m,k,t='f4',d=1):
 a=m.attributes[k];v=np.empty(len(a.data)*d,t);a.data.foreach_get('vector'if d==3 else'value',v);return v.reshape(-1,d)if d>1 else v
def xyz(m):
 v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def static(S,D,source):
 q,P=load(source);old=D.objects['D6 locally realized genuine needle prototype'].data;assert np.array_equal(xyz(old),np.asarray(P['actual_original_needle_prototype_vertices'],'f4')) and all(tuple(p.vertices)==tuple(f)for p,f in zip(old.polygons,P['actual_original_prototype_faces']))
 delta=D.objects['R55 literal physical young needle shape offsets'].data;expected=np.asarray([v for r in P['actual_physical_variants']for v in r['actual_exact_old_local_delta']],'f4');assert np.array_equal(xyz(delta),expected)
 receipt=json.loads(D.texts['R55 actual living needle shape and wax source receipt'].as_string());assert receipt['actual_r55_source_proof_sha256']==H(q)and receipt['actual_all_1570_original_young_station_fields_unchanged']and receipt['actual_original_5488_mature_linked_sprays_unchanged'];table=collections.defaultdict(dict)
 for r in P['actual_literal_station_variant_records']:table[r['actual_axis']][r['actual_persistent_station']]=r
 count=0;actual_mature=[o for o in S.objects if 'shared_distal_site_owner'in o];assert len(actual_mature)==5488;adult_data={o.data for o in actual_mature};assert len(adult_data)==2 and all(old!=d for d in adult_data);assert all(d.materials[1]!=old.materials[0]for d in adult_data)
 for o in [x for x in S.objects if 'd6_actual_juvenile_surface_owner'in x]:
  i=int(o['d6_actual_juvenile_surface_owner']);m=o.data;rows=table[i];assert len(m.vertices)==len(rows);assert np.array_equal(attr(m,'R55 fixed physical needle family','i4'),[rows[j]['actual_shape_variant_id']for j in range(len(rows))]);assert np.array_equal(attr(m,'R55 fixed individual wax potential'),np.asarray([rows[j]['actual_wax_seed']for j in range(len(rows))],'f4'))
  g=o.modifiers[0].node_group;ob=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs['Object'].default_value==D.objects['R55 literal physical young needle shape offsets']];assert len(ob)==1
  sample=[n for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex' and n.inputs['Geometry'].links and n.inputs['Geometry'].links[0].from_node==ob[0]];assert len(sample)==1 and sample[0].data_type=='FLOAT_VECTOR' and sample[0].domain=='POINT'
  assert len([n for n in g.nodes if n.bl_idname=='ShaderNodeVectorRotate' and n.rotation_type=='EULER_XYZ'])==1
  stored={n.inputs['Name'].default_value for n in g.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute'};assert {'R55 physical needle wax','R55 true newest tissue','R55 actual old local needle rotation','R55 actual original opening metric scale','R55 actual elapsed needle age','d6_needle_station_id'}<=stored
  count+=len(rows)
 assert count==1570;G=old.materials[0].node_tree;matattrs={n.attribute_name for n in G.nodes if n.bl_idname=='ShaderNodeAttribute'};assert {'crown_tone','R55 physical needle wax','R55 true newest tissue'}<=matattrs
 return dict(actual_r55_all_source_literal_needle_variants_and_fixed_station_fields_exact=True,actual_r55_original_young_24_vertex_prototype_unchanged=True,actual_r55_source_delta_vertex_count=len(expected),actual_r55_all_1570_persistent_station_shapes_and_wax_fields_bound=count,actual_r55_original_mature_linked_sprays_untouched=len(actual_mature))
def date(bpy,S,D,source,rows):
 from mathutils import Vector,Euler
 q,P=load(source);table={(r['actual_axis'],r['actual_persistent_station']):r for r in P['actual_literal_station_variant_records']};old=np.asarray(P['actual_original_needle_prototype_vertices']);V=[np.asarray(r['actual_exact_old_local_delta'])for r in P['actual_physical_variants']]
 dg=bpy.context.evaluated_depsgraph_get();C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));age=float(C.evaluated_get(dg)['Years']);day=float(C.evaluated_get(dg)['Day']);trunk=D.objects['Wood continuous bole · shared annual rings'].evaluated_get(dg);wm=trunk.to_mesh();total=0;err=0.;waxerr=0.;seats=0
 try:
  for obj in [x for x in S.objects if 'd6_actual_juvenile_surface_owner'in x]:
   i=int(obj['d6_actual_juvenile_surface_owner']);o=obj.evaluated_get(dg);m=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
   try:
    rs=rows[i];active={j for j,r in enumerate(rs)if float(np.float32(r['birth']))<age<float(np.float32(r['retire']))};assert len(m.vertices)==24*len(active)
    if not active:continue
    ids=attr(m,'d6_needle_station_id','i4');idx=attr(m,'d6_prototype_vertex_index','i4');p=xyz(m);w0=attr(m,'R55 physical needle wax');assert set(ids)==active;rot=attr(obj.data,'organ_rotation','f4',3);wood=trunk if i<7 else D.objects[f'Wood seamless proximal support {i:04d}'].evaluated_get(dg);mm=wm if i<7 else wood.to_mesh()
    try:
     for j in active:
      r=rs[j];a=mm.vertices[r['wood_index0']].co;b=mm.vertices[r['wood_index1']].co;seat=wood.matrix_world@a.lerp(b,r['edge_fraction']);local=o.matrix_world.inverted()@seat;rr=rows[i][j];z=table[i,j];variant=z['actual_shape_variant_id'];elapsed=age-float(np.float32(rr['birth']));length=float(np.float32(rr['length']))*opening(age,float(np.float32(rr['birth'])));gain=sm((elapsed-.06)/.62);target=(old+V[variant]*gain)*length;Q=np.asarray(Euler(rot[j],'XYZ').to_matrix(),'f8');expected=target@Q.T+np.asarray(local);k=np.flatnonzero(ids==j);assert np.array_equal(np.sort(idx[k]),np.arange(24));e=float(np.max(np.linalg.norm(p[k]-expected[idx[k]],axis=1)));err=max(err,e);base=[x for x in k if idx[x]<4];seats=max(seats,float(np.linalg.norm(p[base].mean(0)-np.asarray(local))))
      for j0 in k:waxerr=max(waxerr,abs(float(w0[j0])-wax(elapsed,day,float(np.float32(z['actual_wax_seed'])),int(idx[j0])//4/5.)))
      total+=1
    finally:
     if i>=7:wood.to_mesh_clear()
   finally:o.to_mesh_clear()
 finally:trunk.to_mesh_clear()
 assert err<4e-5 and seats<4e-5 and waxerr<1e-5
 return dict(actual_r55_realized_young_needle_count=total,actual_r55_young_needles_physical_source_shape_max_error_m=err,actual_r55_actual_local_original_seat_error_m=seats,actual_r55_native_true_per_needle_age_day_wax_max_error=waxerr)
