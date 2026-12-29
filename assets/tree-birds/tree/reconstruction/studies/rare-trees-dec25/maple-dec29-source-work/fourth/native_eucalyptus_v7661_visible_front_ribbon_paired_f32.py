"""Root-only new actual V765 front visible older cortex laminae after exact
V7641 master and independent V7642 stock. Prior actual70 paper bodies and
geometry/materials/clocks preserved, strict current native host/self/71
peer checks required. No source worker native launch or art claim."""
import argparse,hashlib,inspect,importlib.util,json,sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
p=HERE/'native_eucalyptus_v7642_targeted_independent_stock.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='1b9ef35b79e443c22b49d2bc21e08c3f809372e75189ed9f5c44020ee29eee97';spec=importlib.util.spec_from_file_location('exact_v7642_native_prior',p);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);old=v.old;p756=v.p756;H=v.H;raw=v.raw;sha=v.sha;exact=v.exact;read=v.read
# Distinct actual native float32 representability; original source chart
# mapping retained in full, only nearest offending paired coordinates adjusted.
qp=HERE/'eucalyptus_actual_paired_f32_thickness_quantization_v7661.py';assert H(qp.read_bytes())=='77d842896d965e65747dde91fffd1627e0554d692698e2054d01c7aea47e01fe';spec=importlib.util.spec_from_file_location('exact_v7661_paired_quantization',qp);qm=importlib.util.module_from_spec(spec);spec.loader.exec_module(qm);base_map=old.map_paper
def paired_map(r,bole,actual):
 W,report=base_map(r,bole,actual);Q,quant=qm.paired_quantize(W,r['faces']);return Q,dict(actual_exact_original_f64_chart_transport=report,actual_strict_thickness_preserving_native_f32_quantization=quant)
old.map_paper=paired_map
MH='8786e06ffbc35524030846a9cd68518e4b7069f1f674ca6dbc2be6efd94f0f5f';SH='a6f8d096057d4d37d3c5dbcafde819a95833f5b61bc36e4136750feccfca2420';PAPER='V7661 actual visible-front broad older cortex ribbon';IDS=(3004000,3004001);NAMES=tuple(PAPER+' '+str(i)for i in IDS)
def source():
 p=HERE/'v765-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v765-source.json';b=read(p,'58160b5c0f7a7f1367a8c0bc09dfc0ac239aa3de337dedee8c3118e043e07580');assert tuple(r['id']for r in b)==IDS and all(r['actual_camera_source_visible_fraction']>=.90 and not r['current_host_hits'] and not r['current_self_hits'] and not r['current_old_or_new_sheet_hits'] for r in b);return b
def snapshot(exclude):
 S=bpy.context.scene;D=bpy.data;return old.fingerprint_geometry(bpy,SimpleNamespace(objects=[o for o in S.objects if o.name not in exclude]),SimpleNamespace(meshes=[m for m in D.meshes if m.name not in exclude],node_groups=D.node_groups))
def old70(x,ns,parent,prior10,prior7):
 D=bpy.data;cust=v.old_stock(x,prior10,prior7);assert cust==parent['actual_old_physical_custody'];pr={r['id']:r for r in parent['actual_new_overlay_stock']};out={}
 for r in v.source():
  id=r['id'];q=pr[id];ob=D.objects[v.PAPER+' '+str(id)];me=ob.data;W,F,report=v.geometry(r,x,ns);actual,af=old.readmesh(bpy,ob);assert af==F and np.array_equal(actual.astype('<f4'),W.astype('<f4')) and np.array_equal(actual,actual.astype('<f4').astype('f8')) and tuple(z.name for z in me.materials)==old.MATERIALS and tuple(ob.location)==(0,0,0)and tuple(ob.scale)==(1,1,1)and not ob.modifiers and not ob.hide_render and not ob.hide_viewport;d=old.drivers(ob);assert len(d)==2 and all(f.driver.is_valid and f.driver.is_simple_expression for f in ob.animation_data.drivers) and H(raw(d))==q['actual_driver_sha256'];role=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',role);assert np.array_equal(role,v.roles(r,F));a,b,c,ids=v.fields(r,x,ns);fields={}
  for name,field,p in [('peel_lip','value',a),('peel_phase','value',b),('bark_rest_position','vector',c)]:
   z=np.empty(len(p),'f4');me.attributes[name].data.foreach_get(field,z);assert np.array_equal(z,p);fields[name]=H(z.tobytes())
  root=np.asarray(r['actual_root_shared_vertex_indices'],'i4');src=x['paper'][r['actual_old_physical_substrate_id']][0];h=r['actual_original_outer_vertex_count'];assert np.array_equal(actual[root],src[h:][ids[root]]) and len(root)==q['actual_exact_shared_root_vertices'];assert report==q['actual_substrate_transport'] and H(actual.astype('<f4').tobytes()+raw(F))==q['actual_geometry_sha256'] and fields==q['actual_material_fields'];assert q['actual_self_hits']==0 and all(z['actual_living_host_hits']==0 and z['actual_min_signed_host_clearance_m']>0 and z['actual_paper_peer_count']==69 and all(p[2]==0 for p in z['actual_adjacent'])for z in q['actual_contact_rows']);x['paper'][id]=(actual,F);out[str(id)]=q['actual_geometry_sha256']
 assert len(x['paper'])==70;return dict(actual_prior67=cust,actual_prior3=out)
def install(r,x):
 name=p756.PAPER;p756.PAPER=PAPER
 try:p756.install(r,x)
 finally:p756.PAPER=name
def verify(r,x,new):
 s=inspect.getsource(old.verify_paper);a='len(peers)+skipped==56';b='actual_peer_count=56';assert s.count(a)==s.count(b)==1;s=s.replace(a,'len(peers)+skipped==71').replace(b,'actual_peer_count=71');ns=dict(old.__dict__);ns['PAPER']=PAPER;exec(compile(s,str(HERE/'native_eucalyptus_v7511_actual_host_mapped_seven_papers.py'),'exec'),ns);q=ns['verify_paper'](r,x,new);p=np.empty(550,'f4');bpy.data.objects[PAPER+' '+str(r['id'])].data.attributes['peel_phase'].data.foreach_get('value',p);assert np.array_equal(p,p756.phase_field(r));q['actual_exact_source_phase_field_sha256']=H(p.tobytes());return q
def main(mode,parent,parent_stock,parent_receipt,prior10,prior7,master,receipt,author=None,stock=None,out=None):
 exact(parent,MH);s=read(parent_stock,SH);assert s['actual_independent_stock_pass'] and s['actual_master_sha256']==MH;st=read(parent_receipt,s['stock_receipt_sha256']);assert st['mode']=='stock' and st['actual_master_sha256']==MH;pr=json.loads(prior10.read_bytes());p7=json.loads(prior7.read_bytes());old.prev.gate();x=old.old_physical();ns=v.source_substrates(x['ns']);assert snapshot(set(v.NAMES)|set(NAMES))==st['actual_prior_snapshot'];before=snapshot(set(NAMES));cust=old70(x,ns,st,pr,p7);mat=old.material_check();rows=source();D=bpy.data;S=bpy.context.scene
 if mode=='author':
  assert Path(bpy.data.filepath).resolve()==parent.resolve()and not master.exists()
  for r in rows:install(r,x)
  S.frame_set(423);bpy.context.view_layer.update();assert snapshot(set(NAMES))==before
 else:
  assert Path(bpy.data.filepath).resolve()==master.resolve()and author;prior=json.loads(author.read_bytes());assert prior['actual_master_sha256']==sha(master) and prior['actual_prior_snapshot']==before and prior['actual_old70_custody']==cust
 new={r['id']:old.readmesh(bpy,D.objects[PAPER+' '+str(r['id'])])for r in rows};rep=[verify(r,x,new)for r in rows];assert snapshot(set(NAMES))==before and old.material_check()==mat and not bpy.utils.blend_paths(absolute=False,packed=False)
 if mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
 else:assert rep==prior['actual_new_paper_stock']
 q=dict(mode=mode,actual_master_sha256=sha(master),actual_parent_master_sha256=MH,actual_parent_stock_seal_sha256=SH,actual_prior_snapshot=before,actual_old70_custody=cust,actual_new_paper_stock=rep,actual_new_paper_count=2,same_date_only=True,art_accepted=False)
 if mode=='render':
  assert stock and out and not(out/'actual.png').exists();ss=json.loads(stock.read_bytes());assert all(ss[k]==q[k]for k in q if k!='mode');cam=D.objects['Detail · trunk sheets and fine dry lips'];p=json.loads(old.prev.BASE.read_bytes())['actual_f423_report'];matrix=[list(x)for x in cam.matrix_world];assert max(abs(x-y)for a,b in zip(matrix,p['actual_camera_matrix'])for x,y in zip(a,b))<1e-7 and abs(float(cam.data.ortho_scale)-p['actual_camera_ortho'])<1e-7;S.camera=cam;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.data.dof.use_dof=False;dst=out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);b=dst.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n'and sha(master)==q['actual_master_sha256'];q.update(actual_native_render_completed=True,actual_denoising=False,actual_samples=8,actual_image_sha256=H(b),actual_image_bytes=len(b),actual_stock_receipt_sha256=sha(stock),actual_camera_matrix=matrix)
 receipt.write_bytes(raw(q));print(q,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock','render'));[p.add_argument(x,type=Path)for x in ('parent','parent_stock','parent_receipt','prior10','prior7','master','receipt')];[p.add_argument('--'+x,type=Path)for x in ('author','stock','out')];p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V7661_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.parent,a.parent_stock,a.parent_receipt,a.prior10,a.prior7,a.master,a.receipt,a.author,a.stock,a.out)
