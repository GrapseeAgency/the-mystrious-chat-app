# Japanese maple actual miniature cambial aperture and early growth source handoff

Source fragments supplied from bounded numerical development. They depend on the pinned existing V14/V17 source arrays and helper functions; they are not a standalone complete Blender file. Preserve original source and rejected V1841 degenerate case. V1842 actual age 2.8 48 changed intermediate vertices, all 14 local donors clear; raw a265f4d0012c8945e8d738b59f2f2c627e33207e29dfb6e2a79b77630e420134, receipt 913a706f772251dfb687fe0cfa64fa3324d64cbd814e5f6ca904d91f42271154. V1843 eight actual sampled wood poses, both diagonals zero strict nonincident; aggregate 2fffb75c2745f6d38d6349cb479f4abef0684bc42f7dbe1d37b128ba9775e1eb. V1844 five early living foliage ages local qualification aggregate 5593870e49dff026292dbf4d323f1094c3042c9b2909e57169167abd7a2a47b9. No native or continuous proof.

Actual age2.8 source body (owner5/6, X=V.copy(), original parent boundary and first produced ring fixed):

```python
a=D['axis_records'][owner];pa=a['parent'];n=D['axis_records'][pa]['sides'];q=L[pa];cells=[{q[j,k],q[j,(k+1)%n],q[j+1,k],q[j+1,(k+1)%n]}for j,k in a['seat']['removed_parent_cells']];inner=set.intersection(*cells);assert len(inner)==1
C=V[next(iter(inner))];B=np.array(a['collar_rows'][0]);P=V[B];R4=V[np.array(a['collar_rows'][-1])];radius=float(np.max(np.linalg.norm(R4-R4.mean(0),axis=1)));desired=1.30*radius
U=P-C;zz=unit(P[1]-P[5]);ss=unit((P[3]-P[7])-zz*((P[3]-P[7])@zz));UV=np.stack((U@zz,U@ss),axis=1);A=np.unwrap(np.arctan2(UV[:,1],UV[:,0]));sign=np.sign(A[-1]-A[0]);assert np.min(sign*np.diff(A))>0
def segdist(a,b):
 e=b-a;return np.linalg.norm(a-e*np.clip(-(a@e)/max(e@e,1e-30),0,1))
room=min(segdist(a,b)for a,b in zip(UV,np.roll(UV,-1,axis=0)));assert room>0
desired=min(desired,.70*room);angles=A[1]+sign*(np.arange(len(B))-1)*math.tau/len(B);O=[];f=[]
for theta in angles:
 pt=desired*np.array([math.cos(theta),math.sin(theta)]);matches=[]
 for j in range(len(B)):
  k=(j+1)%len(B);M=np.stack((UV[j],UV[k]),axis=1);rr=np.linalg.solve(M,pt)
  if min(rr)>=-1e-9 and rr.sum()<=1+1e-9:matches.append((rr[0]*U[j]+rr[1]*U[k],float(rr.sum())))
 assert len(matches) and max(np.linalg.norm(x[0]-matches[0][0])for x in matches)<1e-8
 O.append(C+matches[0][0]);f.append(matches[0][1])
O=np.array(O);f=np.array(f);assert f.max()<.8
for j,R in enumerate(a['collar_rows'][1:-1]):
 k=j/3.;ii=np.array(R);X[ii]=O*(1-k)+R4*k;changed.update(ii.tolist())
```

V1843 target setup from exact first-ring production source:
```python
target_rad={};target_ages={}
for owner in (5,6):
 a=D['axis_records'][owner];st=float(a['source_station_fraction'][1]);at0=a['birth']+a['extension']*float(life['inverse_smooth'](np.array(st+1e-10)));VV,ex0,act0=life['pose'](D,at0);Q=VV[np.array(a['collar_rows'][-1])];target_rad[owner]=Q-Q.mean(0);target_ages[owner]=at0
```

Replace R4 setup before physical aperture with:
```python
rids=np.array(a['collar_rows'][-1]);R4=V[rids].copy();st=np.array(a['source_station_fraction']);u=ex[owner]
if 0<u<st[1]:
 f0=float(u/st[1]);sourceC=np.asarray(a['source_centerline']);physical=C+(sourceC[1]-sourceC[0])*f0;center=physical*(1-float(life['smooth'](f0)))+R4.mean(0)*float(life['smooth'](f0))
 R4=center+target_rad[owner]*math.sqrt(f0);X[rids]=R4;changed.update(rids.tolist())
```

Recompute physical aperture from R4 above, then replace intermediate row assignments with:
```python
blend=float(life['smooth']((u-st[2])/(1-st[2]))*life['smooth']((age-a['birth'])/7.5))
for j,R in enumerate(a['collar_rows'][1:-1]):
 k=j/3.;ii=np.array(R);X[ii]=(O*(1-k)+R4*k)*(1-blend)+V[ii]*blend;changed.update(ii.tolist())
```
Only active u>0; original dormant parent fill unchanged. Age2.8 matches V1842; ages 9.89364 and 27.5 original exact. Actual measured budding radius at 2.40364 33.5/27.9µm, protrusion 55.9/53.6µm instead of original oversized premature ring.
