from pathlib import Path
p=Path(__file__).with_name('derive_v702_current_actual_midsurface_normal_transport.py')
s=p.read_text();s=s[:s.index('exec(compile')];exec(s.replace("Path(__file__).with_name('derive_v701_current_actual_isometric_row_strip.py')","Path("+repr(str(p.with_name('derive_v701_current_actual_isometric_row_strip.py')))+")"))
s=s.replace("return {'amplitude':amplitude,", "return v,mov,{'amplitude':amplitude,");exec(s)
B=json.loads(get('cache/source-expectations.json'))['blueprint']
P=np.frombuffer(get('peel/new-curl-pose.f32'),'<f4').reshape(48,902,3);Q=np.frombuffer(get('clearance/paired-host-normal-correction.f32'),'<f4').reshape(48,451,3);Q=np.concatenate((Q,Q),axis=1);active={}
for i,r in enumerate(B['ribbons']):
 d=(203+r['phase']*365)%365
 if d>=299:
  f=np.asarray(r['full'],'f8');v=f+np.clip((d-299)/66,0,1)*(P[i]-f)+Q[i];active[100+i]=(v,v,r['faces'])
for g,path in [(2,'additional-peels/new-actual-peel-source.json'),(3,'secondary-flakes/new-secondary-flake-source.json'),(4,'broad-primary/new-broad-primary-lamina-source.json')]:
 for i,r in enumerate(json.loads(get(path))):
  d=(203+r['phase']*365)%365
  a,b=(271,364.99) if g==2 else (r['actual_mature_paper_start_local_day'],r['actual_mature_paper_end_local_day'])
  if a<=d<b:
   f=np.asarray(r['full'],'f8');v=f+float(sm((d-272)/76 if g==2 else (d-a)/(b-a-13)))*(np.asarray(r['curl'])-f);active[g*100+i]=(v,v,r['faces'])
chosen={1001875:.55,1002483:.70,1001761:.55}
for r in olds:
 ph=(r['phase']+203/365)%1;a=r['actual_local_cohort_start_fraction'];b=r['actual_local_cohort_end_fraction'];alpha=float(sm((ph-a)/.065)*sm((b-ph)/.045));gate=0.
 for a,b in r['actual_global_nonoverlap_visibility_intervals']:
  d=203+365 if b>365 and 203<a else 203;gate=max(gate,float(sm((d-a)/5)*sm((b-d)/5)))
 if alpha*gate<.001:continue
 x=refs[r['patch_id']];bb=basis(r,x);old=bb[3];new=old
 if r['patch_id'] in chosen:
  new,mov,res=transform(r,x,bb,chosen[r['patch_id']]);assert res['local_candidate_pass']
 active[r['patch_id']]=(old,new,x['actual_refined_closed_faces'])
print('active',len(active),list(active),flush=True)
def sat(A,B):
 ea=np.roll(A,-1,axis=1)-A;eb=np.roll(B,-1,axis=1)-B
 na=np.cross(ea[:,0],ea[:,1]);nb=np.cross(eb[:,0],eb[:,1]);axes=[na,nb]
 axes += [np.cross(ea[:,i],eb[:,j]) for i in range(3) for j in range(3)]
 axes += [np.cross(na,ea[:,i]) for i in range(3)]+[np.cross(nb,eb[:,i])for i in range(3)]
 live=np.ones(len(A),bool)
 for z in axes:
  l=np.linalg.norm(z,axis=1);n=z/np.maximum(l,1e-30)[:,None]
  a=np.einsum('pij,pj->pi',A,n);b=np.einsum('pij,pj->pi',B,n)
  live &= (l<1e-15)|((a.max(1)>=b.min(1)-1e-10)&(b.max(1)>=a.min(1)-1e-10))
 return live
def contacts(A,B):
 if not len(A) or not len(B):return 0,0
 al,ah=A.min(1),A.max(1);bl,bh=B.min(1),B.max(1);total=hits=0
 for start in range(0,len(A),32):
  k=np.flatnonzero(np.all(bh>=al[start:start+32].min(0)-1e-10,axis=1)&np.all(bl<=ah[start:start+32].max(0)+1e-10,axis=1))
  if not len(k):continue
  a,b=np.where(np.all(ah[start:start+32,None]>=bl[k]-1e-10,axis=2)&np.all(al[start:start+32,None]<=bh[k]+1e-10,axis=2));total+=len(a);assert total<=150000
  if len(a):hits+=int(sat(A[a+start],B[k[b]]).sum())
 return total,hits
for id in chosen:
 old,new,F=active[id];moved=np.any(old!=new,axis=1);row={}
 for d in (0,1):
  I=triang(F,d);I=I[np.any(moved[I],axis=1)]
  A0,A1=old[I],new[I];lo=np.minimum(A0.min((0,1)),A1.min((0,1)));hi=np.maximum(A0.max((0,1)),A1.max((0,1)))
  for d2 in (0,1):
   J=triang(B['faces'],d2);T=bole[J];T=T[np.all(T.max(1)>=lo-1e-10,axis=1)&np.all(T.min(1)<=hi+1e-10,axis=1)]
   row[f'{d}:{d2}']={'host_triangles':len(T),'changed_triangles':len(I),'host_old':contacts(A0,T),'host_new':contacts(A1,T),'adjacent':{}}
   for peer,(p0,p1,G) in active.items():
    if peer==id:continue
    if np.any(np.maximum(p0.max(0),p1.max(0))<lo-1e-10) or np.any(np.minimum(p0.min(0),p1.min(0))>hi+1e-10):continue
    K=triang(G,d2);oldhit=contacts(A0,p0[K]);newhit=contacts(A1,p1[K])
    row[f'{d}:{d2}']['adjacent'][peer]=[oldhit,newhit]
 print('RESULT',id,json.dumps(row,sort_keys=True),flush=True)
