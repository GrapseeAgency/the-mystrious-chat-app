"""Root-only bounded actual native Silk one-actor filament opening feasibility.
Original mesh/actor, exact old local field, exact actual source phase. No save,
no render, no cohort, no whole-tree geometry/optical acceptance."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import bpy
D=Path(__file__).resolve().parent
F=D.parent/'actual-shared-flower-anthesis-study'
sys.path.insert(0,str(F))
import native_shared_anthesis_node_group_v1 as gn
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def co(items,field,n,dtype='f4'):
 a=np.empty(len(items)*n,dtype=dtype);items.foreach_get(field,a);return a.reshape(-1,n)
def action_inventory(o):
 return {(f.data_path,f.array_index):(hd(co(f.keyframe_points,'co',2)),tuple(k.interpolation for k in f.keyframe_points),f.extrapolation) for f in o.animation_data.action.fcurves}
def mesh_geometry(m):
 return co(m.vertices,'co',3),[tuple(p.vertices)for p in m.polygons],np.array([p.material_index for p in m.polygons],dtype='i4')
def main(master,ms,ss,out,permit):
 assert permit=='ROOT_COORDINATED_SILK_ACTUAL_NATIVE_LOCAL_ANTHESIS_PILOT_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 sp=D/'actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json'
 assert sha(sp)==ss;stock=json.loads(sp.read_bytes());assert stock['master_sha256']==ms and stock['actual_supported_emergence_stock_pass']
 fp=D/'actual-silk-reconstructed-anthesis-fields-v6.json';pp=D/'actual-silk-reconstructed-anthesis-phase-v3.json'
 assert sha(fp)=='9b58adbdf555916c035e043025a4c8e62d3fed54d78488c3169ceadaae24438b'and sha(pp)=='c69302239414bb612b8b551e461230dc597dae4ba38b274f47ccc1c1952cfcf7'
 fields=json.loads(fp.read_bytes());phase=json.loads(pp.read_bytes());row=phase['actual_per_existing_flower_actor_opening_scalar_rows'][0];assert row['actor_ordinal']==0 and int(row['variant'])==1
 r=fields['actual_original_six_donor_fields_replayed'][1];assert r['variant']==1
 kp=F/r['actual_source_shared_field_path'];assert sha(kp)==r['actual_source_shared_field_sha256'];k=json.loads(kp.read_bytes())
 o=bpy.data.objects[row['actor']];m=o.data;assert m.name==row['actual_native_donor']and m.users>1 and not o.modifiers and not o.constraints
 v,faces,materials=mesh_geometry(m);assert hd(v)==k['exact_native_source_position_sha256']and len(v)==r['actual_native_original_donor_vertex_count']and hd(materials)==k['exact_native_face_material_sha256']
 assert [x.name for x in m.materials]==k['actual_original_native_material_slots']
 idx=np.asarray(k['actual_shared_sparse_compact_offset_indices'],dtype='i4');delta=np.zeros_like(v);grp=np.zeros(len(v),dtype='i4');delta[idx]=k['actual_shared_sparse_compact_delta_xyz_float32_m'];grp[idx]=k['actual_shared_sparse_group_id']
 b=np.asarray(k['actual_shared_group_begin'],dtype='f4')[grp];e=np.asarray(k['actual_shared_group_end'],dtype='f4')[grp]
 assert hd(delta)==k['exact_full_point_compact_delta_sha256']and hd(b)==k['exact_full_point_open_begin_float32_sha256']and hd(e)==k['exact_full_point_open_end_float32_sha256']and not np.any(delta[:6])
 for key,typ,q in zip(gn.FIELD_NAME,('FLOAT_VECTOR','FLOAT','FLOAT'),(delta,b,e)):
  assert key not in m.attributes;attr=m.attributes.new(key,typ,'POINT');attr.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',q.reshape(-1))
 group,sid=gn.deform_group();assert gn.validate_deform_group(group)==sid
 old=action_inventory(o);n=o.modifiers.new('Actual original native local flower opening pilot','NODES');n.node_group=group;n[sid]=0.
 path=n.path_from_id()+'["'+sid+'"]'
 knots=row['actual_native_candidate_one_scalar_linear_phase_knots'];fc=gn.write_curve(o,path,knots,'LINEAR','Actual existing source filament opening phase')
 assert all(action_inventory(o)[k]==x for k,x in old.items())and len(action_inventory(o))==len(old)+1
 dates=(507.,514.5,522.,530.,534.,824.,831.5,839.,840.);scene=bpy.context.scene;rows=[]
 for f in dates:
  scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg)
  assert not o.hide_render and not o.hide_viewport,(f,o.hide_render,o.hide_viewport)
  ph=float(np.interp(f,np.asarray(knots)[:,0],np.asarray(knots)[:,1]));assert abs(fc.evaluate(f)-ph)<2.e-6 and abs(float(ev.modifiers[n.name][sid])-ph)<2.e-6
  t=np.clip((ph-b)/(e-b),0.,1.);w=1.-t*t*(3.-2.*t);want=(v+delta*w[:,None]).astype('f4')
  em=ev.to_mesh()
  try:
   got,ff,mm=mesh_geometry(em);assert got.shape==want.shape and ff==faces and np.array_equal(mm,materials)
   err=float(np.max(np.abs(got.astype('f8')-want)));assert err<2.e-7,(f,err)
   assert np.array_equal(got[:6],v[:6])and np.array_equal(got[np.all(delta==0,axis=1)],v[np.all(delta==0,axis=1)])
   if ph==1.:assert np.array_equal(got,v)
   rows.append(dict(frame=f,actual_native_phase=ph,actual_source_evaluated_max_coordinate_residual_m=err,actual_original_immutable_points_exact=True,actual_native_donor_mature_exact=bool(ph==1.),changed_points=int(np.count_nonzero(np.any(got!=v,axis=1)))))
  finally:ev.to_mesh_clear()
 assert any(r['changed_points']>0 for r in rows)and all(r['actual_native_donor_mature_exact']for r in rows if r['frame']in(534.,840.))
 assert np.array_equal(mesh_geometry(m)[0],v)and action_inventory(o).keys()==old.keys()|{(path,0)} and all(action_inventory(o)[k]==x for k,x in old.items())
 out.write_text(json.dumps(dict(scope='No-save actual original Silk one-actor local Geonodes anthesis runtime pilot. Does not authorize full cohort or optics.',actual_native_master_sha256=ms,actual_native_stock_sha256=ss,actual_fields_sha256=sha(fp),actual_phase_sha256=sha(pp),actor=o.name,actual_original_shared_donor_mesh=m.name,actual_original_actor_action_channels_preserved=len(old),actual_one_new_local_phase_curve=True,actual_original_mesh_positions_kept=True,actual_actual_visible_dates=len(rows),rows=rows,actual_native_local_anthesis_runtime_pilot_pass=True),indent=2)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];main(Path(a[0]).resolve(),a[1],a[2],Path(a[3]).resolve(),a[4])
