"""ROOT-only actual V7561 independently stocked child: three qualified
V757/V7621 actual outer paper delaminations rooted to literal previously
existing old source substrate vertices. Exact old 67 physical papers and raw
geometry/material/clock custody. No worker native launch or artist claim."""
import argparse,hashlib,importlib.util,json,math,struct,sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True

def mod(name,file,digest):
 p=HERE/file;assert p.is_file()and not p.is_symlink()and hashlib.sha256(p.read_bytes()).hexdigest()==digest;s=importlib.util.spec_from_file_location(name,str(p));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
p756=mod('exact_v7561_native','native_eucalyptus_v7561_broad_multiphase_paper.py','106a4ebd6c8e9a13ed2d08668df823b6ae3777edac6ce2e4137370bbeb6cdadb');old=p756.old;fast=p756.fast;full=mod('exact_outer_transport','eucalyptus_actual_outer_rind_substrate_transport_v7601.py','e1b23d6d51678a449b062019bafb4cb4b054ccc459b2feddbd6b04928db9bd02');torn=mod('exact_torn_transport','eucalyptus_actual_torn_rind_substrate_transport_v763.py','dfe549b521492ba08e0cd4915b32bf6c969768e692fb21f35c08bcbf64894d15');H=old.H;raw=old.raw;sha=old.sha;exact=old.exact;read=old.read
PAPER='V7641 true layered outer weathered cortex';IDS=(4000000,4000001,4002000);NAMES=tuple(PAPER+' '+str(i)for i in IDS);MH='d01d08b8ccdcff44f5f72d622ad30dbc4d94b86e2cbbc22c86356bc6b3bd7aa0';AH='3787eabe177f8eb5b5d0f195f2ed93f7ec30f8d9fe9ed610d1c7d58efe6054fa'
def source():
 a=read(HERE/'v757-proof/eucalyptus-actual-layered-outer-rind-v757-source.json','2dbdc8498109917556051ea9fdfa2a7e77673984df741d935329b8ca6acbac1d');b=read(HERE/'v7621-proof/eucalyptus-actual-torn-outer-rind-v7621-source.json','d0270a2ff353851638e06c3dc3224a0d8fcd67388e08e7f646658aa9e21b0e75');rows=a+b;assert tuple(x['id']for x in rows)==IDS;return rows

def source_substrates(ns):
 # Same pinned original native kernel is already loaded by old_physical().
 # Exact source equivalence proved against entire active50 prelude separately.
 proof=read(HERE/'eucalyptus-v7642-exact-targeted-substrate-source-proof.json','cb2a4849ab1d3437b6d18b9c86c07cfc71d70e2ff0dd5f8b595aed47d28733eb');assert proof['actual_full_original_source_active_count']==50;active={}
 for q in proof['actual_targeted_rows']:
  i=q['id'];r=next(x for x in ns['olds']if x['patch_id']==i);ref=ns['refs'][i];bb=ns['basis'](r,ref);v=bb[3]
  if i==1001875:v,mov,res=ns['transform'](r,ref,bb,.55);assert res['local_candidate_pass']
  assert H(v.astype('<f8').tobytes())==q['source_sha256'] and len(v)==q['vertices'] and q['actual_exact_source_bytes'];active[i]=(None,v,ref['actual_refined_closed_faces'])
 assert len(active)==3;return dict(ns,active=active)

def snapshot():
 S=bpy.context.scene;D=bpy.data;return old.fingerprint_geometry(bpy,SimpleNamespace(objects=[o for o in S.objects if o.name not in NAMES]),SimpleNamespace(meshes=[m for m in D.meshes if m.name not in NAMES],node_groups=D.node_groups))

def old_stock(x,receipt,prior7receipt):
 assert x['custody']==receipt['actual_prior_original_paper_custody'];cust7=p756.prior_paper_readback(x,prior7receipt);assert cust7==receipt['actual_prior_seven_paper_hashes'];D=bpy.data;stock={r['actual_paper_id']:r for r in receipt['actual_new_paper_stock']};assert tuple(stock)==p756.IDS;cust10={}
 for i,r in stock.items():
  ob=D.objects[p756.PAPER+' '+str(i)];v,F=old.readmesh(bpy,ob);m=ob.data;assert H(v.astype('<f4').tobytes()+raw(F))==r['new_paper_geometry_sha256']and H(raw(old.drivers(ob)))==r['new_paper_driver_hash']and len(v)==r['actual_native_vertex_count']and len(F)==r['actual_native_face_count'];assert tuple(z.name for z in m.materials)==old.MATERIALS and not ob.hide_render and not ob.hide_viewport
  for name,field,N in [('peel_lip','value',550),('peel_phase','value',550),('bark_rest_position','vector',1650)]:
   a=np.empty(N,'f4');m.attributes[name].data.foreach_get(field,a);assert H(a.tobytes())==r['paper_material_fields'][name]
  roles=np.empty(len(F),'i4');m.polygons.foreach_get('material_index',roles);assert np.array_equal(roles,np.asarray([1 if j%4 in(0,1)else 0 for j in range(24*10*4)]+[2]*(len(F)-24*10*4),'i4'));x['paper'][i]=(v,F);cust10[str(i)]=H(v.astype('<f8').tobytes()+raw(F))
 assert len(x['paper'])==67;return dict(old_original50=x['custody'],old_prior7=cust7,old_prior10=cust10)

def geometry(r,x,ns):
 id=r['actual_old_physical_substrate_id'];v=ns['active'][id][1];native=x['paper'][id][0];fn=torn.transport if 'actual_retained_substrate_outer_indices'in r else full.transport;W,report=fn(r,v,native);F=[tuple(f)for f in r['actual_faces']];return W,F,report

def fields(r,x,ns):
 id=r['actual_old_physical_substrate_id'];v=x['paper'][id][0];h=r['actual_original_outer_vertex_count'];ids=np.asarray(r.get('actual_retained_substrate_outer_indices',list(range(h))),'i4');p=v[h:][ids];phase=next(z['phase']for z in ns['olds']if z['patch_id']==id);lip=np.asarray(r['actual_outer_normal_offset_m'],'f8');lip=np.maximum(0,lip)/max(1e-12,float(np.max(lip)));return np.r_[lip,lip].astype('f4'),np.full(2*len(ids),phase,'f4'),np.concatenate((p,p)).astype('f4').ravel(),ids

def roles(r,F):
 n=len(r.get('actual_retained_substrate_outer_indices',range(r['actual_original_outer_vertex_count'])));q=[]
 for f in F:
  if max(f)<n:q.append(0)
  elif min(f)>=n:q.append(1) # true exposed peeled older interior pale rind
  else:q.append(2)
 return np.asarray(q,'i4')

def install(r,x,ns):
 D=bpy.data;S=bpy.context.scene;name=PAPER+' '+str(r['id']);W,F,report=geometry(r,x,ns);me=D.meshes.new(name);me.from_pydata(W.tolist(),[],F);me.update();ob=D.objects.new(name,me);S.collection.objects.link(ob)
 for n in old.MATERIALS:me.materials.append(D.materials[n])
 me.polygons.foreach_set('material_index',roles(r,F));me.polygons.foreach_set('use_smooth',np.ones(len(F),'?'));a,b,c,ids=fields(r,x,ns)
 for n,t,field,v in [('peel_lip','FLOAT','value',a),('peel_phase','FLOAT','value',b),('bark_rest_position','FLOAT_VECTOR','vector',c)]:at=me.attributes.new(n,t,'POINT');at.data.foreach_set(field,v)
 for key in ('hide_render','hide_viewport'):
  fc=ob.driver_add(key);d=fc.driver;d.type='SCRIPTED';d.expression='abs(frame-423)+abs(a-27.5)+abs(y-203)+abs(w-0.58)>0.00001'
  for name,obj,path in [('a',x['clock'],'["Years"]'),('y',x['clock'],'["Day"]'),('w',x['clock'],'["Wind"]')]:v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=obj;v.targets[0].data_path=path
  assert d.is_simple_expression
 bpy.context.view_layer.update()

def root_contacts(A,B,roots,sat):
 # Same literal original V702 contact broad phase/SAT; only exact intended
 # common root vertex contact is exempt for the one actual old substrate.
 al,ah=A.min(1),A.max(1);bl,bh=B.min(1),B.max(1);total=hits=0;rootmask=np.any(np.all(A[:,:,None,:]==roots[None,None,:,:],axis=-1),axis=2)
 for start in range(0,len(A),32):
  k=np.flatnonzero(np.all(bh>=al[start:start+32].min(0)-1e-10,axis=1)&np.all(bl<=ah[start:start+32].max(0)+1e-10,axis=1));
  if not len(k):continue
  a,b=np.where(np.all(ah[start:start+32,None]>=bl[k]-1e-10,axis=2)&np.all(al[start:start+32,None]<=bh[k]+1e-10,axis=2));a=a+start;b=k[b];aa=A[a];bb=B[b];shared=np.all(aa[:,:,None,:]==bb[:,None,:,:],axis=-1);rootA=rootmask[a];keep=~np.any(shared&rootA[:,:,None],axis=(1,2));total+=len(a);assert total<=150000;a=a[keep];b=b[keep]
  if len(a):hits+=int(sat(A[a],B[b]).sum())
 return total,hits

def verify(r,x,ns,new):
 D=bpy.data;ob=D.objects[PAPER+' '+str(r['id'])];me=ob.data;W,F,report=geometry(r,x,ns);actual,af=old.readmesh(bpy,ob);assert af==F and np.array_equal(actual.astype('<f4'),W.astype('<f4')) and tuple(z.name for z in me.materials)==old.MATERIALS and tuple(ob.location)==(0,0,0)and tuple(ob.scale)==(1,1,1)and not ob.modifiers and not ob.hide_render and not ob.hide_viewport;d=old.drivers(ob);assert len(d)==2 and all(x.driver.is_valid and x.driver.is_simple_expression for x in ob.animation_data.drivers);role=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',role);assert np.array_equal(role,roles(r,F));a,b,c,ids=fields(r,x,ns);fieldhash={}
 for name,field,p in [('peel_lip','value',a),('peel_phase','value',b),('bark_rest_position','vector',c)]:v=np.empty(len(p),'f4');me.attributes[name].data.foreach_get(field,v);assert np.array_equal(v,p);fieldhash[name]=H(v.tobytes())
 root=np.asarray(r['actual_root_shared_vertex_indices'],'i4');source=x['paper'][r['actual_old_physical_substrate_id']][0];h=r['actual_original_outer_vertex_count'];roots=source[h:][ids[root]];assert np.array_equal(actual[root],roots);T=ns['triang'](F,0);A=actual[T];lo=A.min((0,1));hi=A.max((0,1));kernel=x['ns'];tri=kernel['triang'];self0,h0=fast.selfcontacts_spatial(actual,T,np.ones(len(actual),bool),kernel['sat']);assert h0==0;rows=[]
 # Literal original host chart radial for underlying old source refined
 # vertices, from original source 119-point convex chart. True living host.
 ref=ns['refs'][r['actual_old_physical_substrate_id']];sr=next(z for z in ns['olds']if z['patch_id']==r['actual_old_physical_substrate_id']);I=np.asarray(sr['actual_host_four_vertex_indices'],'i4');wt=np.asarray(sr['actual_host_bilinear_weights'],'f8');cent=x['host'][:336*64].reshape(336,64,3).mean(1);Z=np.einsum('ijk,ij->ik',cent[I//64],wt);J=np.asarray(ref['actual_original_source_indices'],'i4')[:h];ww=np.asarray(ref['actual_convex_source_weights'],'f8')[:h];c0=np.einsum('ijk,ij->ik',Z[J],ww)[ids];rad=actual-np.concatenate((c0,c0));rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-15)
 for diag in (0,1):
  B=x['host'][tri(x['host_faces'],diag)];B=B[np.all(B.max(1)>=lo-.05,axis=1)&np.all(B.min(1)<=hi+.05,axis=1)];n,hits=kernel['contacts'](A,B);assert hits==0,(r['id'],diag,hits);Q,N,k=fast.closest_spatial(actual,B,kernel['closest']);N*=np.where(np.einsum('ij,ij->i',N,rad)<0,-1,1)[:,None];signed=np.einsum('ij,ij->i',actual-Q,N);assert signed.min()>0,(r['id'],diag,float(signed.min()));peers=[];skipped=0
  for i,(p,f)in sorted({**x['paper'],**{i:z for i,z in new.items()if i!=r['id']}}.items()):
   if np.any(p.max(0)<lo)or np.any(hi<p.min(0)):skipped+=1;continue
   B=p[tri(f,diag)];k,z=root_contacts(A,B,roots,kernel['sat'])if i==r['actual_old_physical_substrate_id']else kernel['contacts'](A,B);assert z==0,(r['id'],i,diag,z);peers.append([i,k,z])
  assert len(peers)+skipped==69;rows.append(dict(fan=diag,actual_living_host_candidate_pairs=n,actual_living_host_hits=hits,actual_min_signed_host_clearance_m=float(signed.min()),actual_paper_peer_count=69,actual_adjacent=peers,actual_separated=skipped))
 return dict(id=r['id'],actual_substrate_transport=report,actual_geometry_sha256=H(actual.astype('<f4').tobytes()+raw(F)),actual_exact_shared_root_vertices=len(root),actual_self_narrow=self0,actual_self_hits=h0,actual_contact_rows=rows,actual_material_fields=fieldhash,actual_driver_sha256=H(raw(d)))

def main(mode,parent,parent_stock,parent_receipt,prior7receipt,master,receipt,stock_sha,author=None,stock=None,out=None):
 exact(parent,MH);s=read(parent_stock,stock_sha);assert s['actual_independent_stock_pass']and s['actual_master_sha256']==MH and s['author_seal_sha256']==AH;pr=read(parent_receipt,s['stock_receipt_sha256']);assert pr['mode']=='stock'and pr['actual_master_sha256']==MH;prior7=json.loads(prior7receipt.read_bytes());assert prior7['actual_master_sha256']==p756.MH and prior7['mode']=='stock';old.prev.gate();rows=source();x=old.old_physical();print('V7642 old native physical geometry independently read',flush=True);ns=source_substrates(x['ns']);print('V7642 literal three source substrates exact',flush=True);before=snapshot();cust=old_stock(x,pr,prior7);mat=old.material_check();print('V7642 exact old raw custody and materials',flush=True)
 if mode=='author':
  assert Path(bpy.data.filepath).resolve()==parent.resolve()and not master.exists()
  for r in rows:install(r,x,ns)
  bpy.context.scene.frame_set(423);bpy.context.view_layer.update();assert snapshot()==before
 else:
  assert Path(bpy.data.filepath).resolve()==master.resolve()and author;prior=json.loads(author.read_bytes());assert prior['actual_master_sha256']==sha(master)and prior['actual_prior_snapshot']==before and prior['actual_old_physical_custody']==cust
 new={r['id']:old.readmesh(bpy,bpy.data.objects[PAPER+' '+str(r['id'])])for r in rows};rep=[]
 for r in rows:
  rep.append(verify(r,x,ns,new));print('V7642 independently checked actual overlay',r['id'],flush=True)
 assert snapshot()==before and old.material_check()==mat and not bpy.utils.blend_paths(absolute=False,packed=False)
 if mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
 else:assert rep==prior['actual_new_overlay_stock']
 q=dict(mode=mode,actual_master_sha256=sha(master),actual_parent_master_sha256=MH,actual_parent_stock_seal_sha256=stock_sha,actual_prior_snapshot=before,actual_old_physical_custody=cust,actual_new_overlay_stock=rep,actual_new_overlay_count=3,same_date_only=True,art_accepted=False)
 if mode=='render':
  assert stock and out and not(out/'actual.png').exists();ss=json.loads(stock.read_bytes());assert all(ss[k]==q[k]for k in q if k!='mode');S=bpy.context.scene;cam=bpy.data.objects['Detail · trunk sheets and fine dry lips'];p=json.loads(old.prev.BASE.read_bytes())['actual_f423_report'];matrix=[list(x)for x in cam.matrix_world];assert max(abs(x-y)for a,b in zip(matrix,p['actual_camera_matrix'])for x,y in zip(a,b))<1e-7 and abs(float(cam.data.ortho_scale)-p['actual_camera_ortho'])<1e-7;S.camera=cam;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.data.dof.use_dof=False;dst=out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);b=dst.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(432,832)and sha(master)==q['actual_master_sha256'];q.update(actual_native_render_completed=True,actual_denoising=False,actual_samples=8,actual_image_sha256=H(b),actual_image_bytes=len(b),actual_stock_receipt_sha256=sha(stock),actual_camera_matrix=matrix)
 with receipt.open('xb')as f:f.write(raw(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock','render'));[p.add_argument(x,type=Path)for x in ('parent','parent_stock','parent_receipt','prior7receipt','master','receipt')];p.add_argument('stock_sha');[p.add_argument('--'+x,type=Path)for x in ('author','stock','out')];p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V7642_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.parent,a.parent_stock,a.parent_receipt,a.prior7receipt,a.master,a.receipt,a.stock_sha,a.author,a.stock,a.out)
