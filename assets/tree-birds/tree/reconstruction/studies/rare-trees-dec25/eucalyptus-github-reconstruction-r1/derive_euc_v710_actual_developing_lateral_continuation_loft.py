from pathlib import Path
import json,numpy as np,hashlib,collections
IDS=(40,58,76,94)
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def sm(x):q=np.clip(x,0,1);return q*q*(3-2*q)
def shape(A,B,i,a):
 b=A[i];q=B[str(i)];F=np.asarray(q['full']);T=np.asarray(q['thin']);o=np.asarray(q['world'][0])-F[0];r=.26+.74*np.clip((a-b['birth'])/8,0,1);X=T+(F-T)*r
 if str(b['parent'])in B:
  parent=A[b['parent']];g=.26+.74*np.clip((a-parent['birth'])/8,0,1);X[:q['sides']]=T[:q['sides']]+(F[:q['sides']]-T[:q['sides']])*g
 u=max(.000035,sm((a-b['birth'])/b['extension']));return o+u*X,u
def loft(P,Q):
 S=16;p=P[-S:];q=Q[:S];centers=Q.reshape(-1,S,3).mean(1);r=float(np.max(np.linalg.norm(p-p.mean(0),axis=1)));a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))];L=a[-1];span=min(.8*L,max(3*r,.23*L));assert span>0
 delta=p-q;U=Q.reshape(-1,S,3).copy();U+=(1-sm(a/span))[:,None,None]*delta[None,:,:];R=U.reshape(-1,3);assert np.max(abs(R[:S]-p))<1e-12 and np.array_equal(R[-S:],Q[-S:])and np.max(abs(U.mean(1)-centers))<1e-10
 if np.max(abs(delta))<1e-12:R=Q.copy();R[:S]=p
 return R,span,L
def combine(A,B,i,P,Q):
 j=A[i]['parent'];fp=B[str(j)]['faces'];fc=B[str(i)]['faces'];S=16;V=np.vstack((P,Q[S:]));mapid=lambda z:len(P)-S+z;F=[tuple(x)for x in fp[:-1]]+[tuple(mapid(z)for z in x)for x in fc[:-2]]+[tuple(mapid(z)for z in fc[-1])];E=collections.defaultdict(list)
 for f in F:
  for x,y in zip(f,f[1:]+f[:1]):E[tuple(sorted((x,y)))].append((x,y))
 assert all(len(z)==2 and z[0]==z[1][::-1]for z in E.values())and len(V)-len(E)+len(F)==2;return V,F,len(fp)-1
def tri(F,d):
 I=[];owners=[]
 for k,f in enumerate(F):
  q=[(f[1],f[2],f[3]),(f[1],f[3],f[0])]if d and len(f)==4 else [(f[0],f[j],f[j+1])for j in range(1,len(f)-1)];I.extend(q);owners.extend([k]*len(q))
 return np.asarray(I),np.asarray(owners)
def self_contact(V,I,sat):
 T=V[I];lo=T.min(1);hi=T.max(1);pairs=hits=0
 for start in range(0,len(T),32):
  i,j=np.where(np.all(hi[start:start+32,None]>=lo[None]-1e-10,axis=2)&np.all(lo[start:start+32,None]<=hi[None]+1e-10,axis=2));i+=start;m=j>i;i=i[m];j=j[m];m=~np.any(I[i,:,None]==I[j,None,:],axis=(1,2));i=i[m];j=j[m];pairs+=len(i);assert pairs<=50000
  if len(i):hits+=int(sat(T[i],T[j]).sum())
 return pairs,hits
def derive(cache,sat_source):
 P=Path(cache);assert H(P.read_bytes())=='89cab99c9e275e21aa06fce865107c757fd8229bc1d36f28fc801c52808e7d2a';D=json.load(open(P));A=D['source_ledger']['genome_axes'];B=D['branches'];p=Path(sat_source);assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();ns={'np':np};exec(s[s.index('def sat('):s.index('for id in chosen:')],ns);sat=ns['sat'];out=[]
 for i in IDS:
  b=A[i];j=b['parent'];assert np.array_equal(np.asarray(B[str(i)]['world'])[:16],np.asarray(B[str(j)]['world'])[-16:])
  for dt in (.02,.08,.15,.25,.4,.5):
   a=b['birth']+dt;P,pu=shape(A,B,j,a);Q,u=shape(A,B,i,a);assert pu==1.;R,span,length=loft(P,Q);V,F,fp=combine(A,B,i,P,R);data=[]
   for d in (0,1):
    I,O=tri(F,d);T=V[I];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);area=np.linalg.norm(N,axis=1);assert np.all(area>1e-14)
    c=R.reshape(-1,16,3).mean(1);rows=(O-fp)//16;k=(O>=fp)&(O<fp+16*(len(c)-1));rad=T[k].mean(1)-.5*(c[rows[k]]+c[rows[k]+1]);rad/=np.linalg.norm(rad,axis=1)[:,None];dot=np.sum(N[k]*rad,axis=1)/area[k];p,h=self_contact(V,I,sat);data.append({'d':d,'strict_pairs':p,'strict_hits':h,'child_min_radial_dot':float(dot.min()),'min_triangle_cross':float(area.min())})
   row={'id':i,'parent':j,'age':a,'source_scale':float(u),'span_m':float(span),'length_m':float(length),'old_ring_mismatch_m':float(np.max(np.linalg.norm(P[-16:]-Q[:16],axis=1))),'new_ring_mismatch_m':float(np.max(np.linalg.norm(P[-16:]-R[:16],axis=1))),'source_tip_centroid_exact':bool(np.array_equal(R[-16:],Q[-16:])),'new_closed_euler':2,'diagonals':data,'raw_f32_sha':H(V.astype('<f4').tobytes())};out.append(row)
 assert H(J(out))=='be919400cea71c4c520b1427f850a4040fd7943e73125d39bdcfec3b07de1ff8'and len(out)==24 and all(z['strict_hits']==0 and z['child_min_radial_dot']>0 for r in out for z in r['diagonals']);return out
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('sat_source',type=Path);a=p.parse_args();r=derive(a.cache,a.sat_source);print(json.dumps({'actual_24_source_rows_sha256':H(J(r)),'actual_24_rows':r,'continuous_or_native_accepted':False},sort_keys=True))
