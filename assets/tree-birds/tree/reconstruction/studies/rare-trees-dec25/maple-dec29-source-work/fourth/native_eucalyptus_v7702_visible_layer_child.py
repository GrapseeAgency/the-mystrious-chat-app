"""Root-only exact V769 visible longitudinal outer lamination on V7661 stock.
Reopen actual master, full prior geometry/material/clock custody, two exact
new source-mapped meshes/fields/thickness and stock contact results. No new
physical solving, quality/cap reduction, native acceptance or source mutation."""
import argparse,hashlib,importlib.util,json,struct,sys
from pathlib import Path
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
p=HERE/'native_eucalyptus_v7661_visible_front_ribbon_paired_f32.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='cc4e8f90cacb766c650bc2e32fe5e30bfe5d6072bea3cf3a738a7af84bb05aec';spec=importlib.util.spec_from_file_location('exact_v7661_native_stock',p);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);old=v.old;H=v.H;raw=v.raw;sha=v.sha;exact=v.exact;read=v.read
MH='57841b82c19636740ed5c4361b2b13790b08fe34fd3ee0ecfb0b6bfba49e7055';AH='a9b05478045258a627d690aba9ec8f6a729299a4caf7e71d57cf00162ae87320';SH='7233f6d846651b9176c33f024a66a8a5e6849f40ee22380fb979af856bebdea5'
from types import SimpleNamespace
qp=HERE/'eucalyptus_actual_layer_exact_sphere_lattice_v287.py';assert H(qp.read_bytes())=='ab5f7798915d57b03d24043627c5dba10a7204a8cd986fc77cb123253f10b775';spec=importlib.util.spec_from_file_location('exact_v770_quant',qp);qm=importlib.util.module_from_spec(spec);spec.loader.exec_module(qm)
PAPER='V7702 true wide older visible outer bark lamina';IDS=(4004000,4004001);NAMES=tuple(PAPER+' '+str(i)for i in IDS)
def source():
 rows=read(HERE/'v769-proof/eucalyptus-actual-visible-long-outer-lamination-v769-source.json','b7db196af813b162489f95b2bdc4d9244664544014b2408af92dfe4849ff824a');assert tuple(r['id']for r in rows)==IDS;return rows
def actual_old72(st,prior7642,prior10receipt,prior7receipt):
 par=json.loads(prior7642.read_bytes());pr=json.loads(prior10receipt.read_bytes());p7=json.loads(prior7receipt.read_bytes());old.prev.gate();x=old.old_physical();ns=v.v.source_substrates(x['ns']);before=v.snapshot(set(v.NAMES)|set(NAMES));cust=v.old70(x,ns,par,pr,p7);mat=old.material_check();assert before==st['actual_prior_snapshot'] and cust==st['actual_old70_custody'];D=bpy.data;proof={r['actual_paper_id']:r for r in st['actual_new_paper_stock']};new=[]
 for r in v.source():
  id=r['id'];q=proof[id];name=v.PAPER+' '+str(id);ob=D.objects[name];me=ob.data;assert ob.type=='MESH'and me.name==name and tuple(ob.location)==(0,0,0)and tuple(ob.scale)==(1,1,1)and not ob.modifiers and not ob.hide_render and not ob.hide_viewport
  W,transport=v.paired_map(r,x['ns']['bole'],x['host']);F=[tuple(f)for f in r['faces']];actual,af=old.readmesh(bpy,ob);assert af==F and np.array_equal(actual.astype('<f4'),W.astype('<f4')) and transport==q['actual_source_to_native_host_chart_transport'] and tuple(z.name for z in me.materials)==old.MATERIALS
  role=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',role);assert np.array_equal(role,np.asarray([1 if j%4 in(0,1)else 0 for j in range(24*10*4)]+[2]*(len(F)-24*10*4),'i4'))
  d=old.drivers(ob);assert len(d)==2 and {z[0]for z in d}=={'hide_render','hide_viewport'} and all(f.driver.is_valid and f.driver.is_simple_expression for f in ob.animation_data.drivers) and H(raw(d))==q['new_paper_driver_hash'];thick=np.linalg.norm(actual[275:]-actual[:275],axis=1);assert np.max(np.abs(thick-.00038))<1e-7 and [float(thick.min()),float(thick.max())]==q['actual_paired_thickness_minmax_m'];fields={}
  for name,field,N in [('peel_lip','value',550),('peel_phase','value',550),('bark_rest_position','vector',1650)]:
   z=np.empty(N,'f4');me.attributes[name].data.foreach_get(field,z);fields[name]=H(z.tobytes())
   if name=='peel_phase':assert np.array_equal(z,v.p756.phase_field(r)) and fields[name]==q['actual_exact_source_phase_field_sha256']
  assert len(actual)==q['actual_native_vertex_count'] and len(F)==q['actual_native_face_count'] and H(actual.astype('<f4').tobytes()+raw(F))==q['new_paper_geometry_sha256'] and fields==q['paper_material_fields']
  assert q['actual_nonincident_self_contacts']==0 and all(y['actual_host_hits']==0 and y['actual_min_signed_host_clearance_m']>0 and y['actual_peer_count']==71 and all(w[2]==0 for w in y['actual_adjacent'])for y in q['actual_native_contact_rows']);new.append(q);x['paper'][id]=(actual,F)
 assert len(new)==2 and v.snapshot(set(v.NAMES)|set(NAMES))==before and old.material_check()==mat and not bpy.utils.blend_paths(absolute=False,packed=False)
 assert len(x["paper"])==72;return x,dict(actual_old70=cust,actual_prior2=new),mat
def geometry(r,x,rows):
 id=r['actual_old_physical_substrate_id'];src=np.asarray(rows[id]['actual_vertices'],'f8');dst=x['paper'][id][0];F=[tuple(f)for f in r['actual_faces']];q=dict(r,actual_retained_substrate_outer_indices=list(range(275)));W,report=v.v.torn.transport(q,src,dst);roots=np.asarray(r['actual_root_shared_vertex_indices'],'i4');W,quant=qm.quant(W,F,roots);proof=read(HERE/'eucalyptus-v288-actual-native-recipient-lattice-proof.json','1f35a22813212633096076a3dfea81f30870b6153739cff6cb95a4dc11f1f8ad');q0=next(z for z in proof['actual_new_native_recipient_quantization_rows']if z['actual_paper_id']==r['id']);assert report==q0['actual_mapped_substrate_transport'] and quant==q0['actual_native_recipient_f32_quantization'];return W,F,dict(actual_outer_substrate_transport=report,actual_paired_f32_fixed_root=quant)
def fields(r,x,rows):
 id=r['actual_old_physical_substrate_id'];src=x['paper'][id][0][275:];orig=np.asarray(rows[id]['actual_vertices'],'f8')[275:];W=np.asarray(r['actual_vertices'],'f8')[:275];lip=np.linalg.norm(W-orig,axis=1);lip/=max(1e-12,float(lip.max()));p=np.asarray(r['actual_original_substrate_source_phase_field'],'f4');return np.r_[lip,lip].astype('f4'),np.r_[p,p].astype('f4'),np.concatenate((src,src)).astype('f4').ravel()
def roles(r,F):return np.asarray([0 if max(f)<275 else 1 if min(f)>=275 else 2 for f in F],'i4')
def install(r,x,rows):
 D=bpy.data;S=bpy.context.scene;name=PAPER+' '+str(r['id']);W,F,_=geometry(r,x,rows);me=D.meshes.new(name);me.from_pydata(W.tolist(),[],F);me.update();ob=D.objects.new(name,me);S.collection.objects.link(ob)
 for n in old.MATERIALS:me.materials.append(D.materials[n])
 me.polygons.foreach_set('material_index',roles(r,F));me.polygons.foreach_set('use_smooth',np.ones(len(F),'?'));a,b,c=fields(r,x,rows)
 for n,t,field,data in [('peel_lip','FLOAT','value',a),('peel_phase','FLOAT','value',b),('bark_rest_position','FLOAT_VECTOR','vector',c)]:at=me.attributes.new(n,t,'POINT');at.data.foreach_set(field,data)
 for key in ('hide_render','hide_viewport'):
  fc=ob.driver_add(key);d=fc.driver;d.type='SCRIPTED';d.expression='abs(frame-423)+abs(a-27.5)+abs(y-203)+abs(w-0.58)>0.00001'
  for name,obj,path in [('a',x['clock'],'["Years"]'),('y',x['clock'],'["Day"]'),('w',x['clock'],'["Wind"]')]:z=d.variables.new();z.name=name;z.type='SINGLE_PROP';z.targets[0].id=obj;z.targets[0].data_path=path
  assert d.is_simple_expression
 bpy.context.view_layer.update()
def verify(r,x,rows,new):
 id=r['actual_old_physical_substrate_id'];ob=bpy.data.objects[PAPER+' '+str(r['id'])];me=ob.data;W,F,report=geometry(r,x,rows);actual,af=old.readmesh(bpy,ob);assert af==F and np.array_equal(actual,W) and tuple(z.name for z in me.materials)==old.MATERIALS and tuple(ob.location)==(0,0,0)and tuple(ob.scale)==(1,1,1)and not ob.modifiers and not ob.hide_render and not ob.hide_viewport;d=old.drivers(ob);assert len(d)==2 and all(f.driver.is_valid and f.driver.is_simple_expression for f in ob.animation_data.drivers);role=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',role);assert np.array_equal(role,roles(r,F));a,b,c=fields(r,x,rows);fieldhash={}
 for name,field,p in [('peel_lip','value',a),('peel_phase','value',b),('bark_rest_position','vector',c)]:z=np.empty(len(p),'f4');me.attributes[name].data.foreach_get(field,z);assert np.array_equal(z,p);fieldhash[name]=H(z.tobytes())
 roots=np.asarray(r['actual_root_shared_vertex_indices'],'i4');parent=x['paper'][id][0];rootpoints=parent[275:][roots];assert np.array_equal(actual[roots],rootpoints);th=np.linalg.norm(actual[275:]-actual[:275],axis=1);assert np.max(np.abs(th-.00018))<1e-7
 kernel=x['ns'];tri=kernel['triang'];T=tri(F,0);A=actual[T];lo=A.min((0,1));hi=A.max((0,1));fast=v.v.fast;self0,h0=fast.selfcontacts_spatial(actual,T,np.ones(len(actual),bool),kernel['sat']);assert h0==0
 source_row=rows[id];I=np.asarray(source_row['actual_host_vertex_indices'],'i4');wt=np.asarray(source_row['actual_host_vertex_weights'],'f8');cent=x['host'][:336*64].reshape(336,64,3).mean(1);c0=np.einsum('ijk,ij->ik',cent[I//64],wt);rad=actual-np.concatenate((c0,c0));rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-15);rr=[]
 for diag in (0,1):
  B=x['host'][tri(x['host_faces'],diag)];B=B[np.all(B.max(1)>=lo-.05,axis=1)&np.all(B.min(1)<=hi+.05,axis=1)];n,hits=kernel['contacts'](A,B);assert hits==0,(r['id'],diag,hits);Q,N,k=fast.closest_spatial(actual,B,kernel['closest']);N*=np.where(np.einsum('ij,ij->i',N,rad)<0,-1,1)[:,None];signed=np.einsum('ij,ij->i',actual-Q,N);assert signed.min()>0,(r['id'],diag,float(signed.min()));peers=[];skipped=0
  for i,(p,f)in sorted({**x['paper'],**{i:z for i,z in new.items()if i!=r['id']}}.items()):
   if np.any(p.max(0)<lo)or np.any(hi<p.min(0)):skipped+=1;continue
   B=p[tri(f,diag)];k,z=v.v.root_contacts(A,B,rootpoints,kernel['sat'])if i==id else kernel['contacts'](A,B);assert z==0,(r['id'],i,diag,z);peers.append([i,k,z])
  assert len(peers)+skipped==73;rr.append(dict(fan=diag,actual_living_host_candidate_pairs=n,actual_living_host_hits=hits,actual_min_signed_host_clearance_m=float(signed.min()),actual_paper_peer_count=73,actual_adjacent=peers,actual_separated=skipped))
 return dict(id=r['id'],actual_substrate_transport=report,actual_geometry_sha256=H(actual.astype('<f4').tobytes()+raw(F)),actual_exact_shared_root_vertices=len(roots),actual_self_narrow=self0,actual_self_hits=h0,actual_contact_rows=rr,actual_material_fields=fieldhash,actual_driver_sha256=H(raw(d)),actual_paired_thickness_minmax_m=[float(th.min()),float(th.max())])
def main(mode,parent,parent_stock,parent_receipt,prior7642,prior10,prior7,master,receipt,author=None):
 exact(parent,MH);s=read(parent_stock,SH);assert s['actual_independent_stock_pass'] and s['actual_master_sha256']==MH and s['author_seal_sha256']==AH;st=read(parent_receipt,s['stock_receipt_sha256']);assert st['mode']=='stock'and st['actual_master_sha256']==MH;assert Path(bpy.data.filepath).resolve()==(parent if mode=='author'else master).resolve()
 x,cust,mat=actual_old72(st,prior7642,prior10,prior7);before=v.snapshot(set(NAMES));rows={r['id']:r for r in v.source()};newrows=source()
 if mode=='author':
  assert not master.exists()
  for r in newrows:install(r,x,rows)
  bpy.context.scene.frame_set(423);bpy.context.view_layer.update();assert v.snapshot(set(NAMES))==before
 else:
  assert author;prior=json.loads(author.read_bytes());assert prior['actual_master_sha256']==sha(master)and prior['actual_prior_snapshot']==before and prior['actual_old72_custody']==cust
 new={r['id']:old.readmesh(bpy,bpy.data.objects[PAPER+' '+str(r['id'])])for r in newrows};rep=[verify(r,x,rows,new)for r in newrows];assert v.snapshot(set(NAMES))==before and old.material_check()==mat and not bpy.utils.blend_paths(absolute=False,packed=False)
 if mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
 else:assert rep==prior['actual_new_overlay_stock']
 q=dict(mode=mode,actual_master_sha256=sha(master),actual_parent_master_sha256=MH,actual_parent_stock_seal_sha256=SH,actual_prior_snapshot=before,actual_old72_custody=cust,actual_new_overlay_stock=rep,actual_new_overlay_count=2,same_date_only=True,art_accepted=False);receipt.write_bytes(raw(q));print(q,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock'));[p.add_argument(x,type=Path)for x in ('parent','parent_stock','parent_receipt','prior7642','prior10','prior7','master','receipt')];p.add_argument('--author',type=Path);p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V7702_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.parent,a.parent_stock,a.parent_receipt,a.prior7642,a.prior10,a.prior7,a.master,a.receipt,a.author)
