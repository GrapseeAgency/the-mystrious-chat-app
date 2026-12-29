"""Distinct actual f188 two-qualified-legacy-branch foliage source. For
changed original donations all new wood and nine true local donor peers
are checked with exact triangle broadphase and unchanged 1e-10 threshold.
Existing four parent11 donors test only newly integrated branch wood; all
other original 158 donors/legacy curves and full native lifecycle held."""
import ast,sys,json,hashlib,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
from floral_ap3_rhodo_two_legacy_living_foliage_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
C,H,old,new,mounts,host,n0,prior=source();assert len(old)==len(new)==9
print('exact original actors',len(new),'combined wood byte-exact',phash(C),flush=True)
def indexed(P,F,d,start=0):
 ids=[];faces=[]
 for j,f in enumerate(F):
  ts=triangles(f,d);ids.extend(ts);faces.extend([j+start]*len(ts))
 ids=np.asarray(ids,int);T=np.asarray(P)[ids]
 # Immutable triangle AABBs computed once per source mesh/diagonal, NOT
 # recomputed for each query or pair. Original SAT predicate untouched.
 return ids,T,np.asarray(faces,int),T.min(1),T.max(1)
# Distinct certified fast rejection in batch. A robust separating axis
# beyond original tolerance AND conservative floating-point margin can
# reject. Near-zero axes never certify a separation; all unseparated or
# ambiguous pairs still use byte-identical scalar tri_contact.
COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0}
def conservative_survivors(X,Y):
 u=np.roll(X,-1,axis=1)-X;v=np.roll(Y,-1,axis=1)-Y;m=np.cross(u[:,0],u[:,1]);n=np.cross(v[:,0],v[:,1]);basis=np.concatenate((m[:,None,:],n[:,None,:],np.cross(u[:,:,None,:],v[:,None,:,:]).reshape((-1,9,3)),np.cross(m[:,None,:],u),np.cross(n[:,None,:],v)),axis=1)
 ln=np.linalg.norm(basis,axis=2);active=ln>1e-15;B=np.divide(basis,ln[:,:,None],out=np.zeros_like(basis),where=active[:,:,None]);xx=np.einsum('bik,bjk->bij',X,B);yy=np.einsum('bik,bjk->bij',Y,B);gap=np.minimum(xx.max(1),yy.max(1))-np.maximum(xx.min(1),yy.min(1));margin=1024*np.finfo(np.float64).eps*np.maximum(1.,np.maximum(np.abs(X).max((1,2)),np.abs(Y).max((1,2))))
 reject=np.any(active&(gap<-1e-10-margin[:,None]),axis=1);COUNTERS['vector_pairs']+=len(X);COUNTERS['conservatively_separated']+=int(sum(reject));COUNTERS['scalar_pairs']+=int(sum(~reject));return np.flatnonzero(~reject)
def contact(X,Y,limit=False):
 ii,x,iiF,xlo,xhi=X;jj,y,jjF,ylo,yhi=Y
 # Symmetric global bound rejection, then exact vectorized AABB pairing
 # on original float64 coordinates. Bounded 96×candidate slabs avoid
 # materializing whole-scene NxM arrays. No radius approximation/cap.
 xl=xlo.min(0);xh=xhi.max(0);yl=ylo.min(0);yh=yhi.max(0)
 ix=np.flatnonzero(np.all(xhi>=yl-1e-10,axis=1)&np.all(xlo<=yh+1e-10,axis=1));iy=np.flatnonzero(np.all(yhi>=xl-1e-10,axis=1)&np.all(ylo<=xh+1e-10,axis=1));hits=[];tests=0
 if not len(ix) or not len(iy):return hits,tests
 yl=ylo[iy];yh=yhi[iy]
 for start in range(0,len(ix),96):
  a=ix[start:start+96];mask=np.all(yh[None,:,:]>=xlo[a,None,:]-1e-10,axis=2)&np.all(yl[None,:,:]<=xhi[a,None,:]+1e-10,axis=2);u,v=np.nonzero(mask);tests+=len(u)
  # Every broad candidate counted at original predicate. Batch
  # conservative separating-axis certificate first; scalar SAT retained
  # on all possible hits and near-boundary pairs, bounded 256-pair slabs.
  xx=a[u];yy=iy[v]
  for start2 in range(0,len(xx),256):
   X0=xx[start2:start2+256];Y0=yy[start2:start2+256];survive=conservative_survivors(x[X0],y[Y0]);
   for k,z in zip(X0[survive],Y0[survive]):
    if tri_contact(x[k],y[z]):hits.append((int(k),int(jjF[z]),tuple(map(int,ii[k]))))
 return hits,tests
rows=[]
for d in(0,1):
 wood=indexed(C,H,d);newwood=indexed(C,H[n0:],d,n0);actors={n:indexed(x['points'],x['faces'],d)for n,x in new.items()}
 for name,z in new.items():
  m=mounts[name];a=actors[name];changed=bool(z['neck_roles']);hits,tests=contact(a,wood if changed else newwood);intended=collections.Counter();bad=[];roles=[set(r)for r in z['neck_roles']]
  for k,f,vs in hits:
   r=next((j for j,q in enumerate(roles)if set(vs)<=q),None)
   if changed and host.get(f)==m['host_axis']and r is not None:intended[r]+=1
   else:bad.append((k,f,vs))
  peers={}
  if changed:
   for nm,b in actors.items():
    if nm==name:continue
    hh,tt=contact(a,b)
    if hh:peers[nm]=dict(count=len(hh),tests=tt,first=hh[:4])
  ok=not bad and not peers and (not changed or len(intended)==len(roles));rows.append(dict(name=name,diagonal=d,actual_source_changed=changed,actual_wood_tests=tests,intended_contacts=dict(intended),forbidden_wood_contact_count=len(bad),forbidden_wood_contact_sample=bad[:8],peer_contacts=peers,pass_local=bool(ok)));print(d,name,'pass',ok,'bad',len(bad),'peers',list(peers),'seat',dict(intended),flush=True)
p=dict(method='Distinct conservative batched SAT separation prefilter, same exact AABB pairs and original scalar SAT for every geometrically possible hit or uncertain near-boundary pair; 96-row/256-pair slabs, 1024ulp conservative reject-only margin; no tolerance/cap/runtime change',actual_predicate_counts=COUNTERS,scope='Actual f188 original two qualified legacy branch surfaces and 9 original specified nearby foliage donors; 4 unchanged parent11, 4 axis13 original pioneer triples and 1 terminal12 donor corrected; all other actors/legacy surfaces/native/continuous held',actual_wood_sha256=phash(C),actual_wood_faces_sha256=fhash(H),mounts=mounts,actual_actor_rows=[dict(name=n,original=phash(old[n]['points']),candidate=phash(z['points']),faces=fhash(z['faces']))for n,z in new.items()],checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-rhodo-two-legacy-living-foliage-v3-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
