"""Distinct same-optics render from exact V7703 independent physical stock.
Reopen actual master, full prior geometry/material/clock custody, two exact
new source-mapped meshes/fields/thickness and stock contact results. No new
physical solving, quality/cap reduction, native acceptance or source mutation."""
import argparse,hashlib,importlib.util,json,struct,sys
from pathlib import Path
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
p=HERE/'native_eucalyptus_v7703_visible_layer_child.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='18ce553ee32e63c141ce688ea38abc6b7707c39f1f2fb17f5671765a06017cf1';spec=importlib.util.spec_from_file_location('exact_v7703_native_stock',p);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);old=v.old;H=v.H;raw=v.raw;sha=v.sha;exact=v.exact;read=v.read
MH='5446cd8caff6fa56157216a68ea50082fbec9581878de8b8bea8831564a50f95';AH='980f3fe86bd2e2463f4ffb8374c800f610ef1bbdebeeb2b0e1be061b5c4d143e';SH='f1650e963a85f067333dbecc8a6f965eca45738e0c78560f057201e59e01bb22'
def verify_old74(st,parentreceipt,prior7642,prior10receipt,prior7receipt):
 parent=read(parentreceipt,json.loads((parentreceipt.parent/'stock-seal.json').read_bytes())['stock_receipt_sha256']);x,cust,mat=v.actual_old72(parent,prior7642,prior10receipt,prior7receipt);before=v.v.snapshot(set(v.NAMES));assert before==st['actual_prior_snapshot'] and cust==st['actual_old72_custody'];D=bpy.data;proof={r['id']:r for r in st['actual_new_overlay_stock']};new=[];rows={r['id']:r for r in v.v.source()}
 for r in v.source():
  id=r['id'];q=proof[id];name=v.PAPER+' '+str(id);ob=D.objects[name];me=ob.data;assert ob.type=='MESH' and me.name==name and tuple(ob.location)==(0,0,0)and tuple(ob.scale)==(1,1,1)and not ob.modifiers and not ob.hide_render and not ob.hide_viewport;actual,F=old.readmesh(bpy,ob);assert F==[tuple(f)for f in r['actual_faces']] and H(actual.astype('<f4').tobytes()+raw(F))==q['actual_geometry_sha256'] and tuple(z.name for z in me.materials)==old.MATERIALS
  root=np.asarray(r['actual_root_shared_vertex_indices'],'i4');substrate=x['paper'][r['actual_old_physical_substrate_id']][0];assert len(root)==25 and np.array_equal(actual[root],substrate[275:][root]);th=np.linalg.norm(actual[275:]-actual[:275],axis=1);assert np.max(np.abs(th-.00018))<1e-7 and [float(th.min()),float(th.max())]==q['actual_paired_thickness_minmax_m'];role=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',role);assert np.array_equal(role,v.roles(r,F));d=old.drivers(ob);assert len(d)==2 and all(f.driver.is_valid and f.driver.is_simple_expression for f in ob.animation_data.drivers) and H(raw(d))==q['actual_driver_sha256']
  a0,b0,c0=v.fields(r,x,rows);fields={}
  for n,field,expected in [('peel_lip','value',a0),('peel_phase','value',b0),('bark_rest_position','vector',c0)]:
   z=np.empty(len(expected),'f4');me.attributes[n].data.foreach_get(field,z);assert np.array_equal(z,expected);fields[n]=H(z.tobytes())
  assert fields==q['actual_material_fields'] and q['actual_exact_shared_root_vertices']==25 and q['actual_self_hits']==0 and all(y['actual_living_host_hits']==0 and y['actual_min_signed_host_clearance_m']>0 and y['actual_paper_peer_count']==73 and all(w[2]==0 for w in y['actual_adjacent'])for y in q['actual_contact_rows']);new.append(q)
 assert len(new)==2 and v.v.snapshot(set(v.NAMES))==before and old.material_check()==mat and not bpy.utils.blend_paths(absolute=False,packed=False) 
 return dict(actual_old72_custody=cust,actual_prior_snapshot=before,actual_exact_latest_two=new)
mp=HERE/'native_eucalyptus_v773_actual_edge_material.py';assert H(mp.read_bytes())=='04bdf9cc76e7fa36f87f7b85ff358d37ceb57cb7eb3dc1ffcb341b15bd04d9e0';spec=importlib.util.spec_from_file_location('exact_current_only_V773_material',mp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def main(mode,parent,parent_stock,parent_receipt,prior7661,prior7642,prior10,prior7,master,receipt,author=None,stock=None,out=None):
 exact(parent,MH);s=read(parent_stock,SH);assert s['actual_independent_stock_pass'] and s['actual_master_sha256']==MH and s['author_seal_sha256']==AH;st=read(parent_receipt,s['stock_receipt_sha256']);assert st['mode']=='stock'and st['actual_master_sha256']==MH and st['actual_new_overlay_count']==2;assert Path(bpy.data.filepath).resolve()==(parent if mode=='author'else master).resolve()
 if mode=='author':
  assert not master.exists();cust=verify_old74(st,prior7661,prior7642,prior10,prior7);fact=m.material_install(bpy);assert m.verify(bpy,fact);bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
 else:
  assert author;prior=json.loads(author.read_bytes());assert prior['actual_master_sha256']==sha(master);fact=prior['actual_new_material_report'];assert m.verify(bpy,fact)
  # Fresh in-memory verification against the old typed source receipt. Only
  # exact old bole material slot is restored momentarily for prior predicates,
  # no saved mutation. Both pre/post new material and full geometry verified.
  ob=bpy.data.objects[m.MESH];oldmat=bpy.data.materials[m.OLD];newmat=bpy.data.materials[m.NEW];assert ob.data.materials[0]==newmat
  try:
   ob.data.materials[0]=oldmat;cust=verify_old74(st,prior7661,prior7642,prior10,prior7)
  finally:ob.data.materials[0]=newmat
  assert prior['actual_same_physical_parent_custody']==cust and m.verify(bpy,fact)
 q=dict(mode=mode,actual_master_sha256=sha(master),actual_parent_master_sha256=MH,actual_parent_stock_seal_sha256=SH,actual_same_physical_parent_custody=cust,actual_new_material_report=fact,same_date_only=True,art_accepted=False)
 if mode=='render':
  assert stock and out and not(out/'actual.png').exists();ss=json.loads(stock.read_bytes());assert all(ss[k]==q[k]for k in q if k!='mode');S=bpy.context.scene;D=bpy.data;cam=D.objects['Detail · trunk sheets and fine dry lips'];p=json.loads(old.prev.BASE.read_bytes())['actual_f423_report'];matrix=[list(x)for x in cam.matrix_world];assert max(abs(x-y)for a,b in zip(matrix,p['actual_camera_matrix'])for x,y in zip(a,b))<1e-7 and abs(float(cam.data.ortho_scale)-p['actual_camera_ortho'])<1e-7;S.camera=cam;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.data.dof.use_dof=False;dst=out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);b=dst.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',b[16:24])==(432,832)and sha(master)==q['actual_master_sha256'];q.update(actual_native_render_completed=True,actual_denoising=False,actual_samples=8,actual_image_sha256=H(b),actual_image_bytes=len(b),actual_stock_receipt_sha256=sha(stock),actual_camera_matrix=matrix)
 receipt.write_bytes(raw(q));print(q,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock','render'));[p.add_argument(x,type=Path)for x in ('parent','parent_stock','parent_receipt','prior7661','prior7642','prior10','prior7','master','receipt')];[p.add_argument('--'+x,type=Path)for x in ('author','stock','out')];p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V775_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.parent,a.parent_stock,a.parent_receipt,a.prior7661,a.prior7642,a.prior10,a.prior7,a.master,a.receipt,a.author,a.stock,a.out)
