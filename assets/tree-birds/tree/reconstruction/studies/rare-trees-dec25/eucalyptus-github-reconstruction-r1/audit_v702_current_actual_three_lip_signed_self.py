from pathlib import Path
p=Path(__file__).with_name('audit_v702_current_actual_three_lip_host_adjacent.py')
exec(compile(p.read_text().split('for id in chosen:')[0],str(p),'exec'))
def closest(P,T):
 a,b,c=T[:,0],T[:,1],T[:,2];e=b-a;f=c-a;normal=unit(np.cross(e,f));D=P[:,None,:]-a;dist=np.einsum('pti,ti->pt',D,normal);pr=P[:,None,:]-dist[:,:,None]*normal
 q=pr-a;ee=np.sum(e*e,axis=1);ef=np.sum(e*f,axis=1);ff=np.sum(f*f,axis=1);qe=np.einsum('pti,ti->pt',q,e);qf=np.einsum('pti,ti->pt',q,f);den=ee*ff-ef*ef;assert np.all(den>1e-20)
 u=(qe*ff-qf*ef)/den;v=(qf*ee-qe*ef)/den;inside=(u>=0)&(v>=0)&(u+v<=1)
 candidates=[pr];squared=[np.where(inside,dist**2,np.inf)]
 for x,y in [(a,b),(b,c),(c,a)]:
  z=y-x;g=np.clip(np.einsum('pti,ti->pt',P[:,None,:]-x,z)/np.sum(z*z,axis=1),0,1);q=x+g[:,:,None]*z;candidates.append(q);squared.append(np.sum((P[:,None,:]-q)**2,axis=2))
 ss=np.stack(squared);k,i=np.unravel_index(np.argmin(ss.transpose(1,0,2).reshape(len(P),-1),axis=1),(4,len(T)));ii=np.arange(len(P));X=np.stack(candidates)[k,ii,i]
 return X,normal[i],i
def selfcontacts(V,I,moved):
 T=V[I];lo=T.min(1);hi=T.max(1);touched=np.any(moved[I],axis=1);total=hit=0
 for a in np.flatnonzero(touched):
  k=np.flatnonzero(np.all(hi>=lo[a]-1e-10,axis=1)&np.all(lo<=hi[a]+1e-10,axis=1))
  k=k[(k>a)|~touched[k]]
  k=k[~np.any(I[k,:,None]==I[a,None,:],axis=(1,2))]
  total+=len(k);assert total<=150000
  if len(k):hit+=int(sat(np.broadcast_to(T[a],(len(k),3,3)),T[k]).sum())
 return total,hit
def audit(r):
 id=r['patch_id'];old,new,F=active[id];moved=np.any(new!=old,axis=1);bb=basis(r,refs[id]);h=len(old)//2;I0,W0=bb[4],bb[5]
 radial=unit(np.einsum('ijk,ij->ik',bb[1].reshape(M,3)[I0[:h]],W0[:h]));radial=np.concatenate((radial,radial),axis=0)[moved]
 selected=np.concatenate((old[moved],new[moved]));lo=selected.min(0)-.05;hi=selected.max(0)+.05;row={}
 for d in (0,1):
  I=triang(F,d);J=triang(B['faces'],d);T=bole[J];T=T[np.all(T.max(1)>=lo,axis=1)&np.all(T.min(1)<=hi,axis=1)];rr={}
  for label,V in [('old',old),('new',new)]:
   P=V[moved];X,normal,j=closest(P,T);dot=np.einsum('ij,ij->i',normal,radial);normal=normal*np.where(dot<0,-1,1)[:,None];signed=np.einsum('ij,ij->i',P-X,normal)
   rr[label]={'min_signed_m':float(signed.min()),'negatives':int((signed<=0).sum()),'min_unsigned_m':float(np.linalg.norm(P-X,axis=1).min()),'minimum_outward_normal_agreement':float(np.min(np.abs(dot))),'self_nonincident_pair_candidates_and_contacts':selfcontacts(V,I,moved)}
  row[str(d)]=rr
 print('RESULT',id,json.dumps(row,sort_keys=True),flush=True)
for r in olds:
 if r['patch_id'] in chosen:audit(r)
