from pathlib import Path
import ast,hashlib,json,sys,collections
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
from native_install_v61_temporally_separated_host_bound_cortex import att,mn,vec,attr
from verify_native_v611_actual_host_bound_cortex_cached import attr as readattr
CHOSEN={1001875:.55,1002483:.70,1001761:.55};NAME='V703 exact current native date specimen offset';GROUP='V706 three admitted current-date paper lips only';OLDGROUP='V63 convex original evaluated triangle real torn margin'
PINS={'derive_v701_current_actual_isometric_row_strip.py':'a717c09c38a96de7f51b039bc07ec88f8f41b17b36aadf90625a68e80ef9ce56','derive_v702_current_actual_midsurface_normal_transport.py':'82d4291e2b58ec3f073c9d824ac6a81f7b8fa07ad88c4513cd3aae363b26e716','compose_v703_current_date_three_admitted_lips.py':'ad086b7a2abcaf36a3a81b0257bd7c6e32af334307da92aa3f33fb8fc55f0d7d','audit_v702_current_actual_three_lip_host_adjacent.py':'41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6','audit_v702_current_actual_three_lip_signed_self.py':'816648ddce537890da5a34e7e5468576794b3a449857ee9bf1cb847b42412d87'}
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rawhash(v):return hashlib.sha256(np.asarray(v,'<f8').tobytes()).hexdigest()
def pins():
 for n,h in PINS.items():
  p=HERE/n;assert p.is_file()and not p.is_symlink()and H(p)==h,n
def kernel():
 pins();p=HERE/'derive_v702_current_actual_midsurface_normal_transport.py';s=p.read_text().split('exec(compile')[0];ns={'__file__':str(p)};exec(s,ns);s=ns['s'].replace("return {'amplitude':amplitude,","return v,mov,{'amplitude':amplitude,");exec(s,ns)
 for file,names in [('audit_v702_current_actual_three_lip_host_adjacent.py',{'sat','contacts'}),('audit_v702_current_actual_three_lip_signed_self.py',{'closest','selfcontacts'})]:
  p=HERE/file;t=ast.parse(p.read_text());m=ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name in names],type_ignores=[]);assert len(m.body)==len(names);exec(compile(m,str(p),'exec'),ns)
 return ns
def readmesh(bpy,o,attrs=False):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
 try:
  v=np.asarray([tuple(ev.matrix_world@x.co)for x in m.vertices],'f8');f=[tuple(x.vertices)for x in m.polygons]
  if attrs:return v,f,readattr(m,'V63 actual source shell patch','i4'),readattr(m,'V63 actual source shell local','i4')
  return v,f
 finally:ev.to_mesh_clear()
def clock_screen(bpy,S,D):
 assert bpy.app.version==(4,3,2)and not bpy.context.preferences.filepaths.use_scripts_auto_execute;S.frame_set(423);bpy.context.view_layer.update();clock=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));assert float(clock['Years'])==27.5 and float(clock['Day'])==203. and float(clock['Wind'])==.58;return clock
def actor_rows(bpy,paper):
 v,f,ids,loc=readmesh(bpy,paper,True);out={}
 for i in sorted(set(ids)):
  z=np.flatnonzero(ids==i);z=z[np.argsort(loc[z])];assert np.array_equal(loc[z],np.arange(len(z)));out[int(i)]=v[z]
 return out,f,ids,loc
def current_alpha(r,sm):
 ph=(float(np.float32(r['phase']))+203/365.)%1.;s=float(np.float32(r['actual_local_cohort_start_fraction']));e=float(np.float32(r['actual_local_cohort_end_fraction']));v=sm((ph-s)/.065)*sm((e-ph)/.045);gate=0.
 for aa,bb in r['actual_global_nonoverlap_visibility_intervals']:
  a,b=float(np.float32(aa)),float(np.float32(bb));d=203+365. if b>365. and 203<a else 203.;gate=max(gate,sm((d-a)/5.)*sm((b-d)/5.))
 return float(v*gate)
def context(bpy,S,D):
 clock=clock_screen(bpy,S,D);ns=kernel();unit=ns['unit'];rows={r['patch_id']:r for r in ns['olds']};refs=ns['refs'];B=json.loads(ns['get']('cache/source-expectations.json'))['blueprint'];trunk=D.objects['Wood continuous bole · shared annual rings'];V,woodfaces=readmesh(bpy,trunk);assert len(V)==22913 and woodfaces==[tuple(f)for f in B['faces']];ns['bole']=V
 paper=D.objects['V61 actual host bound cortical paper shells'];prototype=D.objects['V63 literal physical inset torn cortex source'];assert len(prototype.data.vertices)==67362 and len(prototype.data.polygons)==127828 and len(paper.modifiers)==2
 orig,faces,ids,loc=actor_rows(bpy,paper);visible={i for i,r in rows.items()if current_alpha(r,ns['sm'])>=.001};assert set(orig)==visible and len(visible)==11 and len(faces)==31268 and set(CHOSEN)<=visible
 new={i:x.copy()for i,x in orig.items()};radial={};moved={};proof={}
 for i in CHOSEN:
  bb=ns['basis'](rows[i],refs[i]);p,m,pr=ns['transform'](rows[i],refs[i],bb,CHOSEN[i]);assert pr['local_candidate_pass'] and np.max(np.linalg.norm(bb[3]-orig[i],axis=1))<.00004
  new[i]=orig[i]+(p-bb[3]);moved[i]=np.any(new[i]!=orig[i],axis=1);assert np.array_equal(moved[i],np.concatenate((m,m))) and np.array_equal(new[i][~moved[i]],orig[i][~moved[i]])
  h=len(orig[i])//2;I,W=bb[4],bb[5];n=unit(np.einsum('ijk,ij->ik',bb[1].reshape(119,3)[I[:h]],W[:h]));radial[i]=np.concatenate((n,n),axis=0);proof[i]=pr
 oldactors={r['patch_id']:D.objects[f'Actual loose bark ribbon E {i:03d}']for i,r in enumerate(B['ribbons'])}
 for prefix,path in [('V43 additional actual mature longitudinal dry peel','independent-peel-age-layer/new-accepted-peel-source.json'),('V44 actual secondary older dry peel flake','secondary-witness/new-accepted-secondary-flake-source.json'),('V45 actual broad primary old cortex lamina','broad-witness/new-accepted-broad-primary-lamina-source.json')]:
  for i,r in enumerate(json.loads(ns['get'](path))):assert r['patch_id']not in oldactors;oldactors[r['patch_id']]=D.objects[f'{prefix} {i:03d}']
 assert len(oldactors)==109
 for i in visible:
  for k in rows[i]['actual_geometric_conflicting_source_actor_ids']:
   if k in oldactors:assert oldactors[k].hide_render
   else:assert k not in visible
 return dict(ns=ns,clock=clock,rows=rows,refs=refs,V=V,woodfaces=woodfaces,paper=paper,prototype=prototype,orig=orig,new=new,radial=radial,moved=moved,proof=proof,oldactors=oldactors,ids=ids,loc=loc)
def legacy_visible(bpy,x):
 dg=bpy.context.evaluated_depsgraph_get();out={}
 for i,obj in x['oldactors'].items():
  ev=obj.evaluated_get(dg)
  if obj.hide_render and ev.hide_render:continue
  v,f=readmesh(bpy,obj);assert len(v)>0 and len(f)>0 and np.isfinite(v).all();out[i]=(v,f)
 return out
def local_physical(old,new,F,m,ns,d):
 h=len(old)//2;tri=ns['triang'];unit=ns['unit'];edge=[];dots=[];areas=[];flips=0
 for t in tri(F,d):
  if not(np.all(t<h)or np.all(t>=h))or not np.any(m[t]):continue
  a,b,c=t;u=np.cross(old[b]-old[a],old[c]-old[a]);w=np.cross(new[b]-new[a],new[c]-new[a]);before=np.mean(old[t%h+h]-old[t%h],axis=0);after=np.mean(new[t%h+h]-new[t%h],axis=0)
  if min(np.linalg.norm(u),np.linalg.norm(w),np.linalg.norm(after))<1e-14:flips+=1;continue
  xdot=float(np.dot(unit(u),unit(before)));ydot=float(np.dot(unit(w),unit(after)));ratio=float(np.linalg.norm(w)/np.linalg.norm(u));dots.append(abs(ydot));areas.append(ratio)
  if xdot*ydot<=0 or abs(ydot)<.12 or ratio<.15:flips+=1
  for a,b in zip(t,np.roll(t,-1)):
   if not m[a]and not m[b]:continue
   l=np.linalg.norm(old[a]-old[b])
   if l>1e-8:edge.append(float(np.linalg.norm(new[a]-new[b])/l))
 assert dots and edge and flips==0 and all(.65<=q<=1.35 for q in edge)
 err=float(np.max(np.abs(np.linalg.norm(old[h:]-old[:h],axis=1)-np.linalg.norm(new[h:]-new[:h],axis=1))));assert err<.00004
 return {'edge_min':min(edge),'edge_max':max(edge),'minimum_pair_dot':min(dots),'minimum_area_ratio':min(areas),'paired_orientation_failures':flips,'native_pair_thickness_error_m':err}
def screen(x,candidate,legacy):
 ns=x['ns'];tri=ns['triang'];contacts=ns['contacts'];closest=ns['closest'];selfcontacts=ns['selfcontacts'];orig=x['orig'];refs=x['refs'];V=x['V'];woodfaces=x['woodfaces'];report={}
 assert set(candidate)==set(orig)
 for i in CHOSEN:
  P=orig[i];Q=candidate[i];m=x['moved'][i];assert np.array_equal(Q[~m],P[~m]);F=refs[i]['actual_refined_closed_faces'];J=[]
  for d in (0,1):
   z=tri(F,d);J.extend(z[np.any(m[z],axis=1)])
  J=np.asarray(J,'i4');bounds=np.concatenate((P[J].reshape(-1,3),Q[J].reshape(-1,3)));lo=bounds.min(0);hi=bounds.max(0);local=[]
  peers=[(j,U,candidate[j],refs[j]['actual_refined_closed_faces'])for j,U in orig.items()if j!=i]+[(j,v,v,f)for j,(v,f)in legacy.items()]
  for a in (0,1):
   phy=local_physical(P,Q,F,m,ns,a);I=tri(F,a);I=I[np.any(m[I],axis=1)];A=Q[I]
   selfn,selfhit=selfcontacts(Q,tri(F,a),m);assert selfhit==0
   for b in (0,1):
    J=tri(woodfaces,b);H=V[J];H=H[np.all(H.max(1)>=lo-.05,axis=1)&np.all(H.min(1)<=hi+.05,axis=1)];nc,hit=contacts(A,H);assert hit==0
    X,N,j=closest(Q[m],H);dot=np.einsum('ij,ij->i',N,x['radial'][i][m]);N=N*np.where(dot<0,-1,1)[:,None];signed=np.einsum('ij,ij->i',Q[m]-X,N);assert np.min(signed)>0
    adjacent=[];skipped=0
    for name,X,Y,G in peers:
     if np.any(np.maximum(X.max(0),Y.max(0))<lo-1e-10)or np.any(np.minimum(X.min(0),Y.min(0))>hi+1e-10):skipped+=1;continue
     K=tri(G,b);n,h=contacts(A,Y[K]);assert h==0,(i,name,h);adjacent.append((int(name),n,h))
    local.append({'diags':[a,b],'physical':phy,'host_pairs':nc,'host_contact_count':hit,'min_signed_m':float(np.min(signed)),'self_pairs':selfn,'self_contact_count':selfhit,'adjacent':adjacent,'separated_peer_bounds':skipped,'peer_count':len(peers)})
  report[i]=local
 return {'native_visible_legacy_actor_ids':sorted(legacy),'native_visible_refined_actor_ids':sorted(orig),'three_current_date_checks':report}
def source_delta(x):
 proto=x['prototype'];paper=x['paper'];pids=readattr(proto.data,'V63 actual source shell patch','i4');ploc=readattr(proto.data,'V63 actual source shell local','i4');delta=np.zeros((len(pids),3),'f8');M=np.asarray(paper.matrix_world.to_3x3().inverted(),'f8');assert set(pids)==set(x['rows'])
 for i in CHOSEN:
  z=np.flatnonzero(pids==i);assert np.array_equal(ploc[z],np.arange(len(z)));delta[z]=(x['new'][i]-x['orig'][i])@M.T
 assert np.count_nonzero(np.any(delta!=0,axis=1))<=1342 and np.all(delta[~np.isin(pids,list(CHOSEN))]==0)
 return delta
def install(bpy,x):
 paper=x['paper'];proto=x['prototype'];clock=x['clock'];delta=source_delta(x);assert proto.data.attributes.get(NAME)is None;att(proto.data,NAME,'FLOAT_VECTOR',delta)
 oldgroup=paper.modifiers[1].node_group;assert oldgroup.name==OLDGROUP;oldgroup.use_fake_user=True;g=oldgroup.copy();g.name=GROUP;assert g.name==GROUP;nodes=[n for n in g.nodes if n.bl_idname=='GeometryNodeSetPosition'];assert len(nodes)==1;setpos=nodes[0];assert not setpos.inputs['Offset'].is_linked
 scene=g.nodes.new('GeometryNodeInputSceneTime');gate=mn(g,'LESS_THAN',mn(g,'ABSOLUTE',mn(g,'SUBTRACT',scene.outputs['Frame'],423.)),1e-5)
 for key,value in [('Years',27.5),('Day',203.),('Wind',.58)]:
  n=g.nodes.new('ShaderNodeValue');n.label='V706 exact date guard '+key;f=n.outputs[0].driver_add('default_value');d=f.driver;d.type='SCRIPTED';d.expression='v';z=d.variables.new();z.name='v';z.type='SINGLE_PROP';z.targets[0].id=clock;z.targets[0].data_path='["'+key+'"]';assert d.is_simple_expression;gate=mn(g,'MULTIPLY',gate,mn(g,'LESS_THAN',mn(g,'ABSOLUTE',mn(g,'SUBTRACT',n.outputs[0],value)),1e-5))
 g.links.new(vec(g,'SCALE',attr(g,NAME,'FLOAT_VECTOR'),gate),setpos.inputs['Offset']);paper.modifiers[1].node_group=g;bpy.context.view_layer.update();return delta
def readback(bpy,x,delta):
 paper=x['paper'];proto=x['prototype'];g=paper.modifiers[1].node_group;assert g.name==GROUP and bpy.data.node_groups[OLDGROUP].use_fake_user
 assert np.array_equal(readattr(proto.data,NAME,'f4',3),delta.astype('f4'))
 live=[n for n in g.nodes if n.bl_idname=='ShaderNodeValue'and n.label.startswith('V706 exact date guard ')];assert {n.label for n in live}=={'V706 exact date guard Years','V706 exact date guard Day','V706 exact date guard Wind'} and len(live)==3
 for n in live:
  key=n.label.rsplit(' ',1)[-1];f=next(f for f in g.animation_data.drivers if f.data_path==n.outputs[0].path_from_id('default_value'));assert f.driver.is_simple_expression and f.driver.is_valid and f.driver.expression=='v'and f.driver.variables[0].targets[0].id==x['clock'] and f.driver.variables[0].targets[0].data_path=='["'+key+'"]'
 actual,faces,ids,loc=actor_rows(bpy,paper);assert np.array_equal(ids,x['ids'])and np.array_equal(loc,x['loc'])and set(actual)==set(x['orig'])and len(faces)==31268;edge=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(n==2 for n in edge.values())
 errors={}
 for i in actual:
  if i in CHOSEN:
   z=float(np.max(np.linalg.norm(actual[i]-x['new'][i],axis=1)));assert z<.00004;errors[i]=z;assert np.array_equal(actual[i][~x['moved'][i]],x['orig'][i][~x['moved'][i]])
  else:assert np.array_equal(actual[i],x['orig'][i])
 return actual,errors
def author(bpy,S,D):
 x=context(bpy,S,D);legacy=legacy_visible(bpy,x);before=screen(x,x['new'],legacy);delta=install(bpy,x);actual,errors=readback(bpy,x,delta);after=screen(x,actual,legacy)
 return {'scope':'Actual installed native future candidate isolated to f423/day203/age27.5/wind.58; no continuous or artistic acceptance','actual_three_lips':list(CHOSEN),'actual_other_42_source_rows_exact':True,'actual_delta_vertices':int(np.count_nonzero(np.any(delta!=0,axis=1))),'actual_delta_source_float32_sha256':hashlib.sha256(delta.astype('<f4').tobytes()).hexdigest(),'actual_native_readback_max_error_m':errors,'actual_native_three_kernel':x['proof'],'actual_native_pre_install_screen':before,'actual_native_post_install_screen':after,'baseline_host_sha256':rawhash(x['V']),'actual_native_candidate_ready':True,'historical_native_recovered':False,'art_accepted':False}
def reopen(bpy,S,D,auth):
 clock_screen(bpy,S,D);paper=D.objects['V61 actual host bound cortical paper shells'];g=paper.modifiers[1].node_group;assert g.name==GROUP;old=D.node_groups[OLDGROUP];assert old.use_fake_user
 paper.modifiers[1].node_group=old;bpy.context.view_layer.update()
 try:x=context(bpy,S,D);delta=source_delta(x);assert rawhash(x['V'])==auth['baseline_host_sha256'] and hashlib.sha256(delta.astype('<f4').tobytes()).hexdigest()==auth['actual_delta_source_float32_sha256']
 finally:paper.modifiers[1].node_group=g;bpy.context.view_layer.update()
 actual,errors=readback(bpy,x,delta);legacy=legacy_visible(bpy,x);screened=screen(x,actual,legacy)
 return {'scope':'Independent read-only reopened actual same-date f423 native specimen, all original live clocks and other actors intact; no continuous or artistic acceptance','actual_native_candidate_ready':True,'actual_same_delta_source_float32_sha256':auth['actual_delta_source_float32_sha256'],'actual_readback_max_error_m':errors,'actual_native_reopened_contact_screen':screened,'historical_native_recovered':False,'art_accepted':False}
