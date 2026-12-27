"""Actual reconstructed Silk five adult shared donor correction; five source
relative pose samples passed. Native author/reopen stock distinct modes;
all pre-existing native actor actions and other meshes retained. No between-
sample/whole crown optical guarantee; no actor motion or new topology."""
from pathlib import Path
import hashlib,json,sys
import numpy as np,bpy
D=Path(__file__).resolve().parent
HFILE=D.parent/'actual-temporal-periderm-source-study/author_temporal_periderm_material_only.py'
P=D/'actual-silk-rigid-pinna-safe-subset-plan-v3.json';R=D/'ACTUAL-SILK-RIGID-PINNA-SAFE-SUBSET-SAMPLED-FINAL-v3.json'
E=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def co(c,k,n,dtype='f4'):
 a=np.empty(len(c)*n,dtype=dtype);c.foreach_get(k,a);return a.reshape(-1,n)
def load():
 assert sha(P)=='ca6618092ace566ab9f7ce12e8022b4a174bea060a146dff262b6362a4afa2a2'and sha(R)=='d9b0782bb607b1a4abd28a755a832bb16a68600137ff1e16f82b7694709be76d'and sha(E)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'
 p=json.loads(P.read_bytes());r=json.loads(R.read_bytes());e=json.loads(E.read_bytes())
 assert r['actual_source_plan_sha256']==sha(P)and r['actual_all_sampled_source_donor_contact_pass']and r['actual_new_physically_seated_roots']==66 and r['actual_remaining_held_original_pinna_roots']==1
 assert sha(HFILE)=='0ded996358274b0720dcab44dc5b305d96f6def0b8e195635abc8c811f6de665'
 H={'__name__':'actual_exact_native_snapshot'};exec(compile(HFILE.read_bytes(),HFILE.name,'exec'),H)
 return p,r,e,H
def static(m):
 k=m.shape_keys;assert k and k.use_relative and len(k.key_blocks)==2
 return dict(edges=hd(co(m.edges,'vertices',2,'i4')),corners=hd(co(m.loops,'vertex_index',1,'i4').reshape(-1)),offsets=hd(np.r_[co(m.polygons,'loop_start',1,'i4').reshape(-1),len(m.loops)].astype('i4')),materials=hd(co(m.polygons,'material_index',1,'i4').reshape(-1)),smooth=hd(co(m.polygons,'use_smooth',1,'?')),material_names=[x.name for x in m.materials],keys=[(b.name,float(b.frame),b.interpolation,b.relative_key.name if b.relative_key else None)for b in k.key_blocks])
def snapshot(H,names):
 s=bpy.context.scene
 def nm(x):return x.name if x else None
 rows={}
 for o in s.objects:
  rows[o.name]=(o.type,nm(o.data),nm(o.parent),o.parent_type,tuple(tuple(x)for x in o.matrix_parent_inverse),o.rotation_mode,H['native_actions'](o),tuple((m.name,m.type)for m in o.modifiers),tuple((c.name,c.type)for c in o.constraints),tuple(sorted(c.name for c in o.users_collection)),tuple((v.link,nm(v.material))for v in o.material_slots))
 meshes={o.data.name:o.data for o in s.objects if o.type=='MESH'and o.data.name not in names}
 cams={o.name:(o.data.lens,o.data.type,o.data.ortho_scale,o.data.clip_start,o.data.clip_end,H['native_actions'](o.data))for o in s.objects if o.type=='CAMERA'}
 return dict(actor_count=len(rows),actor_stock_sha256=hs(rows),other_mesh_count=len(meshes),other_mesh_stock_sha256=hs({n:H['skin'](m)for n,m in meshes.items()}),camera_stock_sha256=hs(cams),original_camera=s.camera.name,original_world=s.world.name,clock=[s.frame_start,s.frame_end,s.render.fps,s.frame_current])
def main(mode,master,ms,rs,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_ACTUAL_ADULT_PINNA_'+mode.upper()+'_ONLY'
 assert Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p,r,e,H=load();names={x['donor']for x in p['actual_source_donor_root_seat_rows']};assert len(names)==5
 before=snapshot(H,names);rows=[]
 if mode=='author':
  s=D/'actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json';assert sha(s)==rs
  q=json.loads(s.read_bytes());assert q['master_sha256']==ms and q['actual_root_upper_diagnostic_stock_pass']
 else:
  s=master.parent/'actual-native-adult-pinna-author-receipt.json';assert sha(s)==rs
  q=json.loads(s.read_bytes());assert q['actual_saved_master_sha256']==ms and q['actual_native_adult_shared_pinna_author_pass']and q['before']==before
 for row in p['actual_source_donor_root_seat_rows']:
  name=row['donor'];m=bpy.data.meshes[name];k=m.shape_keys;assert m.users>1
  ka=H['native_actions'](k)
  src=next(z for z in e['rows']if z['donor']==name);a=static(m)
  assert a['edges']==src['actual_actual_native_edge_vertices_sha256']and a['corners']==src['actual_original_topology_corner_sha256']and a['offsets']==src['actual_original_topology_offsets_sha256']and a['materials']==src['actual_native_face_material_sha256']and a['material_names']==src['actual_native_material_names']
  assert [b.name for b in k.key_blocks]==src['actual_relative_key_names']and len(m.vertices)==row['actual_native_vertex_count']and len(m.polygons)==row['actual_native_face_count']
  res=[];oldkeys=[]
  for j,(b,kr)in enumerate(zip(k.key_blocks,row['actual_existing_native_shape_key_target_payloads'])):
   v=co(b.data,'co',3);assert b.name==kr['name']
   if mode=='author':
    assert hd(v)==kr['original_position_float32_sha256']==src['actual_relative_key_sha256'][j];oldkeys.append(v.copy());x=v.copy()
    for rr in row['actual_root_seat_rows']:
     i=rr['actual_source_pinna_vertex_start'];n=rr['actual_source_pinna_subtree_vertex_count'];d=np.asarray(rr['actual_exact_candidate_rigid_subtree_xyz_shift_m'],dtype='f8')
     x[i:i+n]=(v[i:i+n].astype('f8')+d).astype('f4')
    assert np.array_equal(x[:20],v[:20])and hd(x)==kr['candidate_position_float32_sha256']
    if j==0:
     assert hd(co(m.vertices,'co',3))==row['actual_original_position_float32_sha256'];m.vertices.foreach_set('co',x.reshape(-1))
    b.data.foreach_set('co',x.reshape(-1));assert np.array_equal(co(b.data,'co',3),x)
   else:assert hd(v)==kr['candidate_position_float32_sha256']
   res.append(dict(key=b.name,actual_candidate_sha256=hd(co(b.data,'co',3))))
  m.update();assert hd(co(m.vertices,'co',3))==row['actual_exact_candidate_position_float32_sha256']and static(m)==a and H['native_actions'](k)==ka
  rows.append(dict(donor=name,actual_native_shared_mesh_users=m.users,actual_native_unchanged_topology_sha256=hs(a),actual_native_original_shape_key_action_sha256=ka,actual_new_basis_sha256=hd(co(m.vertices,'co',3)),actual_key_rows=res))
 after=snapshot(H,names);assert after==before
 if mode=='stock':
  assert rows==q['rows'];out.write_text(json.dumps(dict(scope='Independent actual native five adult shared donor exact geometry reopening; old actor and unrelated mesh stock preserved. Source sample limitation retained; no optics or continuous collision guarantee.',actual_native_adult_pinna_stock_pass=True,actual_native_master_sha256=ms,actual_author_receipt_sha256=rs,actual_source_plan_sha256=sha(P),rows=rows,old_actors_and_other_meshes=after),indent=2)+'\n');return
 a=json.loads(master.with_suffix('.author.json').read_bytes());bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 assert sha(master)==ms;a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 rec=dict(scope='Actual additive native shared adult donor author. Only five original shared donor point/relative keys reseated; one pinna held. No native optics or continuous inter-organ proof.',actual_native_adult_shared_pinna_author_pass=True,actual_native_parent_sha256=ms,actual_native_parent_stock_sha256=rs,actual_source_plan_sha256=sha(P),actual_source_five_sampled_poses_receipt_sha256=sha(R),actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),before=before,rows=rows)
 (out.parent/'actual-native-adult-pinna-author-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,s,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,s,Path(o).resolve(),p)
