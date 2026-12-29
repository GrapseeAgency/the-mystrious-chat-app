"""Root-only actual V7511 stock child: ten additional physically qualified
V7531/V754 broader same-date rind sources. Exact existing original50 + actual
prior7 source bodies/material/geometry/clock retained. Actual V754 source
phase per vertex, no artistic/annual claim. No native launch here."""
import argparse,hashlib,inspect,importlib.util,json,sys,struct
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True

def mod(name,file,digest):
 p=HERE/file;assert p.is_file()and not p.is_symlink()and hashlib.sha256(p.read_bytes()).hexdigest()==digest;s=importlib.util.spec_from_file_location(name,str(p));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
old=mod('exact_v7511_native','native_eucalyptus_v7511_actual_host_mapped_seven_papers.py','52586d4189eb37a8f9070e1e1d912a123c530ba07bd279ce8780f812e6e683da');fast=mod('exact_v7512_kernel','eucalyptus_actual_exact_spatial_kernel_v7512.py','3783d011095693fe3990e947a18a3a2266cd57dfce38fc63b7c2534cbc047935');orig_kernel=old.kernel

def kernel():
 n=orig_kernel();c=n['closest'];sat=n['sat'];n['closest']=lambda P,T:fast.closest_spatial(P,T,c);n['selfcontacts']=lambda V,I,m:fast.selfcontacts_spatial(V,I,m,sat);return n
old.kernel=kernel
H=old.H;raw=old.raw;sha=old.sha;exact=old.exact;read=old.read
MH='007cdf6c354df9249c8c218e9b1574dfe1a89690adfd88bf9e9b0715ef1e2099';SH='a6dfb70b02fae9101ae02c380ca800f6652438afb448bdf71a5a2533c46da08c';PAPER='V756 actual wider aged cortex lamina';IDS=(3002000,3002001,*range(3003000,3003008));NAMES=tuple(PAPER+' '+str(i)for i in IDS)

def source():
 p=read(HERE/'v7531-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v7531-proof.json','cef93522f8faece9836ea1aecfe8d327945f94a92aa5e78fbadb31a8645fb82d');q=read(HERE/'v754-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v754-proof.json','84007294b7d93192603102a26584fd450d93e7274afa46533ff0ed23bd7d7f5b');assert p['actual_broad_laminae_admitted']==2 and p['actual_old_and_prior_new_physical_papers']==57 and q['actual_broad_laminae_admitted']==8 and q['actual_old_and_prior_new_physical_papers']==59 and q['actual_local_age_field_is_continuous_eligible_older_tissue'];a=read(HERE/'v7531-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v7531-source.json','afff9868afd8bb017c38f98efc5a3fb77b9135d8f49a0f97c8eb73b3154d9ecd');b=read(HERE/'v754-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v754-source.json','443610c3da1fbeab3bca2fa53d8904ddd5365705486e0acd6655e1f720b16ffb');rows=a+b;assert tuple(r['id']for r in rows)==IDS and all(len(r['actual_source_phase_field'])==275 for r in b);return rows

def snapshot():
 S=bpy.context.scene;D=bpy.data;return old.fingerprint_geometry(bpy,SimpleNamespace(objects=[o for o in S.objects if o.name not in NAMES]),SimpleNamespace(meshes=[m for m in D.meshes if m.name not in NAMES],node_groups=D.node_groups))

def prior_paper_readback(x,parent_receipt):
 D=bpy.data;old_papers={};new0={r['actual_paper_id']:r for r in parent_receipt['actual_new_paper_stock']};assert tuple(new0)==old.PAPER_IDS
 for i,r in new0.items():
  ob=D.objects[old.PAPER+' '+str(i)];me=ob.data;v,F=old.readmesh(bpy,ob);assert H(v.astype('<f4').tobytes()+raw(F))==r['new_paper_geometry_sha256'];assert len(v)==r['actual_native_vertex_count']and len(F)==r['actual_native_face_count']and H(raw(old.drivers(ob)))==r['new_paper_driver_hash'];assert not ob.hide_render and not ob.hide_viewport and tuple(z.name for z in me.materials)==old.MATERIALS
  for name,field,N in [('peel_lip','value',550),('peel_phase','value',550),('bark_rest_position','vector',1650)]:
   arr=np.empty(N,'f4');me.attributes[name].data.foreach_get(field,arr);assert H(arr.tobytes())==r['paper_material_fields'][name]
  roles=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',roles);assert np.array_equal(roles,np.asarray([1 if j%4 in(0,1)else 0 for j in range(24*10*4)]+[2]*(len(F)-24*10*4),'i4'));old_papers[i]=(v,F)
 assert len(old_papers)==7 and x['custody']==parent_receipt['actual_original_evaluated_paper_custody'];x['paper'].update(old_papers);assert len(x['paper'])==57
 return {str(i):H(v.astype('<f8').tobytes()+raw(f))for i,(v,f)in old_papers.items()}

def phase_field(r):
 a=np.asarray(r.get('actual_source_phase_field',[r['source_phase']]*275),'f4');assert a.shape==(275,)and np.all(np.isfinite(a));return np.r_[a,a]

def install(r,x):
 old_name=old.PAPER;old.PAPER=PAPER
 try:old.paper_install(r,x)
 finally:old.PAPER=old_name
 me=bpy.data.objects[PAPER+' '+str(r['id'])].data;me.attributes['peel_phase'].data.foreach_set('value',phase_field(r))

def verify(r,x,new):
 # Exact original predicate, only total peer count now increases 56→66
 # because all actual preceding physical sheets are included.
 code=inspect.getsource(old.verify_paper);a='len(peers)+skipped==56';b='actual_peer_count=56';assert code.count(a)==1 and code.count(b)==1;code=code.replace(a,'len(peers)+skipped==66').replace(b,'actual_peer_count=66');ns=dict(old.__dict__);ns['PAPER']=PAPER;exec(compile(code,str(HERE/'native_eucalyptus_v7511_actual_host_mapped_seven_papers.py'),'exec'),ns);q=ns['verify_paper'](r,x,new);p=np.empty(550,'f4');bpy.data.objects[PAPER+' '+str(r['id'])].data.attributes['peel_phase'].data.foreach_get('value',p);assert np.array_equal(p,phase_field(r));q['actual_exact_source_phase_field_sha256']=H(p.tobytes());return q

def main(mode,parent,parent_stock,parent_stock_receipt,master,receipt,author=None,stock=None,out=None):
 exact(parent,MH);s=read(parent_stock,SH);assert s['actual_independent_stock_pass']and s['actual_master_sha256']==MH;pr=read(parent_stock_receipt,s['stock_receipt_sha256']);assert pr['mode']=='stock' and pr['actual_master_sha256']==MH;old.prev.gate();rows=source();S=bpy.context.scene;D=bpy.data;x=old.old_physical();before=snapshot();oldcust=prior_paper_readback(x,pr);mat=old.material_check();assert mat==pr['actual_parent_material_graph']
 if mode=='author':
  assert Path(bpy.data.filepath).resolve()==parent.resolve() and not master.exists();
  for r in rows:install(r,x)
  S.frame_set(423);bpy.context.view_layer.update();assert snapshot()==before
 else:
  assert Path(bpy.data.filepath).resolve()==master.resolve()and author is not None;prior=json.loads(author.read_bytes());assert prior['actual_master_sha256']==sha(master)and before==prior['actual_prior_snapshot'] and oldcust==prior['actual_prior_seven_paper_hashes']
 new={r['id']:old.readmesh(bpy,D.objects[PAPER+' '+str(r['id'])])for r in rows};v=[verify(r,x,new)for r in rows];assert snapshot()==before and old.material_check()==mat and not bpy.utils.blend_paths(absolute=False,packed=False)
 if mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
 else:assert v==prior['actual_new_paper_stock']
 q=dict(mode=mode,actual_master_sha256=sha(master),actual_parent_master_sha256=MH,actual_parent_stock_seal_sha256=SH,actual_prior_snapshot=before,actual_prior_original_paper_custody=x['custody'],actual_prior_seven_paper_hashes=oldcust,actual_new_paper_stock=v,actual_new_paper_count=10,same_date_only=True,art_accepted=False)
 if mode=='render':
  assert stock and out and not(out/'actual.png').exists();ss=json.loads(stock.read_bytes());assert all(ss[k]==q[k]for k in q if k!='mode');cam=D.objects['Detail · trunk sheets and fine dry lips'];p=json.loads(old.prev.BASE.read_bytes())['actual_f423_report'];matrix=[list(x)for x in cam.matrix_world];assert max(abs(x-y)for a,b in zip(matrix,p['actual_camera_matrix'])for x,y in zip(a,b))<1e-7 and abs(float(cam.data.ortho_scale)-p['actual_camera_ortho'])<1e-7;S.camera=cam;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.data.dof.use_dof=False;dst=out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);b=dst.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',b[16:24])==(432,832)and sha(master)==q['actual_master_sha256'];q.update(actual_native_render_completed=True,actual_denoising=False,actual_samples=8,actual_image_sha256=H(b),actual_image_bytes=len(b),actual_stock_receipt_sha256=sha(stock),actual_camera_matrix=matrix)
 with receipt.open('xb')as f:f.write(raw(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock','render'));[p.add_argument(x,type=Path)for x in ('parent','parent_stock','parent_stock_receipt','master','receipt')];[p.add_argument('--'+x,type=Path)for x in ('author','stock','out')];p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V7561_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.parent,a.parent_stock,a.parent_stock_receipt,a.master,a.receipt,a.author,a.stock,a.out)
