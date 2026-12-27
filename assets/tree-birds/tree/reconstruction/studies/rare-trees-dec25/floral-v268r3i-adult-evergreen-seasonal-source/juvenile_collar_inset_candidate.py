"""Additive sampled juvenile collar geometry. NOT integrated into AP3.
Retain every exact original wood vertex/descriptor/host station and actor
clock. Replace only 11 source mixed zipper patches with an annular parent
skin and smaller physical aperture. No phase change; 2 Rhodo holds omitted.
This source supports stand-alone compact geometry feasibility; only f105,
f115 and f129 sampled through independent strict raw contact proof. Full
lifecycle, Blender subdivision and all-date geometry are unapproved.
"""
from collections import Counter
import math
# Exact proven factors, not inferred from generic species/coarse geometry.
# axis: (longitudinal aperture factor, angular aperture factor, axial bias)
COLLARS={
'camellia-japonica':{2608:(.55,.60,.60),2614:(.55,.75,.60),2609:(.55,.60,.60),2610:(.55,.90,.60),2611:(.55,.90,.60),2613:(.55,.90,.60),7:(.55,.60,.60)},
'rhododendron-arboreum':{3446:(.55,.60,.60),3447:(.55,.60,.60),3449:(.55,.90,.60),3451:(.55,.90,.60)}}
HELD={'rhododendron-arboreum':(3448,3452)}
SAMPLED_FRAMES=(105,115,129)
def zipper(P,Q,shift):
 m=len(P);n=len(Q);Q=Q[shift:]+Q[:shift];j=k=0;faces=[]
 while j<m or k<n:
  p0=P[j%m];q0=Q[k%n];jn=(j+1)*n;kn=(k+1)*m
  if j<m and k<n and jn==kn:faces.append((p0,P[(j+1)%m],Q[(k+1)%n],q0));j+=1;k+=1
  elif j<m and (k==n or jn<kn):faces.append((p0,P[(j+1)%m],q0));j+=1
  else:faces.append((p0,Q[(k+1)%n],q0));k+=1
 return faces
def topology(skin):
 """Exact source local replacement topology and immutable interpolation recipes.
 NOT a new Skin.descriptors list: old owner/collar methods retain original Skin.
 Each new bark vertex uses four original parent ring vertices and bilinear
 weights; data fields can be interpolated from same exact source points.
 """
 selected=COLLARS[skin.slug];ids={d:j for j,d in enumerate(skin.descriptors)};old_count=len(ids)
 old_mixed={i:[]for i in selected};old_index={i:[]for i in selected}
 for fi,(f,i) in enumerate(zip(skin.faces,skin.face_axis)):
  if i in selected and len({skin.descriptors[j][0]for j in f})==2:old_mixed[i].append(f);old_index[i].append(fi)
 replacements={};recipes=[];tags=[]
 for i,(fz,fa,center) in selected.items():
  parent,h=skin.holes[i];p=skin.plans[parent];n=p['n'];r0,r1,j0,w=h['r0'],h['r1'],h['j0'],h['w']
  keys=([(r0,j0+k)for k in range(w+1)]+[(k,j0+w)for k in range(r0+1,r1+1)]+[(r1,j0+k)for k in range(w-1,-1,-1)]+[(k,j0)for k in range(r1-1,r0,-1)])
  P=[ids[parent,k,j%n]for k,j in keys];Q=[ids[i,0,j]for j in range(skin.plans[i]['n'])]
  phase=next(k for k in range(len(Q))if zipper(P,Q,k)==old_mixed[i])
  I=[]
  for k,j in keys:
   u=(p['us'][k]-p['us'][r0])/(p['us'][r1]-p['us'][r0]);v=(j-j0)/w
   u=center+(u-center)*fz;v=.5+(v-.5)*fa
   a=j0+w*v;j=int(math.floor(a));s=a-j
   corners=(ids[parent,r0,j%n],ids[parent,r0,(j+1)%n],ids[parent,r1,j%n],ids[parent,r1,(j+1)%n])
   # Reuse original operation order to match f115 candidate exactly.
   I.append(old_count+len(recipes));recipes.append((corners,s,u,parent,i))
   tags.append((parent,i))
  annulus=[(P[j],P[(j+1)%len(P)],I[(j+1)%len(P)],I[j])for j in range(len(P))]
  bridge=zipper(I,Q,phase)
  replacements[i]=(annulus+bridge,[parent]*len(annulus)+[i]*len(bridge),tuple(old_index[i]),tuple(I))
 # Original untouched faces preserve order; each patch is inserted in place
 # at its original first mixed face, no global reindexing of old vertices.
 out=[];owners=[];at={v[2][0]:i for i,v in replacements.items()};omit={j for v in replacements.values()for j in v[2]}
 for j,(f,owner) in enumerate(zip(skin.faces,skin.face_axis)):
  if j in at:
   F,O,_,_=replacements[at[j]];out.extend(F);owners.extend(O)
  elif j not in omit:out.append(f);owners.append(owner)
 return {'old_vertex_count':old_count,'recipes':recipes,'new_vertex_tags':tags,'faces':out,'face_axis':owners,'replacements':replacements,'removed_old_faces':len(omit)}
def lerp(a,b,t):return a*(1-t)+b*t
def apply_points(plan,raw,frame):
 """Bilinear physical parent surface, no change to any old coordinate."""
 assert frame in SAMPLED_FRAMES,'unsampled juvenile topology/date; full lifecycle not approved'
 assert len(raw)==plan['old_vertex_count']
 out=list(raw)
 for (a,b,c,d),s,u,pa,child in plan['recipes']:
  out.append(tuple(lerp(lerp(raw[a][k],raw[b][k],s),lerp(raw[c][k],raw[d][k],s),u)for k in range(3)))
 return out
def apply_point_field(plan,old,kind='FLOAT'):
 """Interpolate existing parent bark point fields with no new age clock.
 INT is only the exact original source_axis_id, never generic rounding.
 """
 assert len(old)==plan['old_vertex_count'];out=list(old)
 for (a,b,c,d),s,u,parent,child in plan['recipes']:
  if kind=='SOURCE_AXIS_ID':
   assert all(old[k]==parent for k in (a,b,c,d));v=parent
  elif kind=='FLOAT_VECTOR':
   v=tuple(lerp(lerp(old[a][k],old[b][k],s),lerp(old[c][k],old[d][k],s),u)for k in range(len(old[a])))
  elif kind=='FLOAT':v=lerp(lerp(old[a],old[b],s),lerp(old[c],old[d],s),u)
  else:raise ValueError(kind)
  out.append(v)
 return out
def topology_proof(plan):
 F=plan['faces'];N=plan['old_vertex_count']+len(plan['recipes']);edge=Counter();direct=Counter();adj={}
 for f in F:
  assert len(set(f))==len(f)>=3
  for a,b in zip(f,f[1:]+f[:1]):
   edge[tuple(sorted((a,b)))]+=1;direct[a,b]+=1;adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
 assert all(c==2 for c in edge.values())and all(direct[a,b]==direct[b,a]==1 for a,b in edge)
 seen={0};todo=[0]
 while todo:
  i=todo.pop()
  for j in adj[i]-seen:seen.add(j);todo.append(j)
 assert len(seen)==N and N-len(edge)+len(F)==2
 return dict(vertices=N,faces=len(F),edges=len(edge),euler_characteristic=2,connected_components=1,nonmanifold_edges=0,orientation_errors=0)
