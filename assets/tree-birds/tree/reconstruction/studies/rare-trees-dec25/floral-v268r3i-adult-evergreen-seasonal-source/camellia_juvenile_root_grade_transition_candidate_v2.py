"""Separate f115 root-to-grade transition candidate, no AP4 changes.
Only actual root axes4/6 outer ring segment, after protected first root ring.
Original trunk/zipper/root host/old vertices and biological clocks untouched.
New local root cross-sections descend earlier into original true terrain.
No native/full lifecycle or topology integration.
"""
import math
AXES=(4,6)
PROFILES=((.25,.18),(.50,.015)) # original ring interval fraction, crest/basal radius
def lerp(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def plan_root_transition(skin,old,b,frame):
 assert skin.slug=='camellia-japonica' and frame==115
 ids={d:j for j,d in enumerate(skin.descriptors)};N=len(old);assert N==len(ids)
 out=list(old);replacements={};witness=[];recipes=[]
 for i in AXES:
  n=skin.plans[i]['n'];assert skin.axes[i].kind=='root'and n==16
  R0=[ids[i,0,j]for j in range(n)];R1=[ids[i,1,j]for j in range(n)]
  original=[]
  for fi,(f,a) in enumerate(zip(skin.faces,skin.face_axis)):
   if a==i and {skin.descriptors[j][1]for j in f}=={0,1} and all(skin.descriptors[j][0]==i for j in f):original.append((fi,f))
  exact=[(R0[j],R0[(j+1)%n],R1[(j+1)%n],R1[j])for j in range(n)]
  assert [f for fi,f in original]==exact
  rings=[R0]
  for fraction,crest in PROFILES:
   q=[lerp(old[a],old[c],fraction)for a,c in zip(R0,R1)]
   before=max(v[2]-skin.root_grade.low(v[0],v[1])for v in q)
   dz=max(0.,before-crest*b);P=[(v[0],v[1],v[2]-dz)for v in q];I=list(range(len(out),len(out)+n));out.extend(P);rings.append(I)
   recipes.extend((a,c,fraction,dz,i)for a,c in zip(R0,R1))
   after=max(v[2]-skin.root_grade.low(v[0],v[1])for v in P)
   witness.append(dict(axis=i,interval_fraction=fraction,old_interpolated_max_crest_m=before,new_crest_m=after,lowering_m=dz,root_grade_target_m=b*crest,new_indices=I))
  rings.append(R1);F=[]
  for r,s in zip(rings,rings[1:]):
   F.extend((r[j],r[(j+1)%n],s[(j+1)%n],s[j])for j in range(n))
  replacements[i]=dict(old_indices=[fi for fi,f in original],old_faces=exact,new_faces=F,protected_first_ring=R0)
 at={v['old_indices'][0]:i for i,v in replacements.items()};omit={j for v in replacements.values()for j in v['old_indices']}
 # All mixed trunk-root zipper faces pass unchanged; all unrelated faces too.
 faces=[];owners=[]
 for j,(f,i) in enumerate(zip(skin.faces,skin.face_axis)):
  if j in at:
   F=replacements[at[j]]['new_faces'];faces.extend(F);owners.extend([i]*len(F))
  elif j not in omit:faces.append(f);owners.append(i)
 assert out[:N]==old
 return dict(points=out,faces=faces,face_axis=owners,replacements=replacements,witnesses=witness,point_recipes=recipes,old_vertex_count=N)
