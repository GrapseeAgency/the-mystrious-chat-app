"""Pure conservative swept metric seed envelope against real opened valve
triangles. Candidate actual source witnesses, no native world motion.
A seed's true triangulated polyhedron is enclosed by a slightly expanded
oriented ellipsoid; transform shell triangles into that seed frame and
measure continuous translational segment clearance. No sampled-only mesh
claim, no artificial oversized seed or disappearance.
"""
import math
from species_capsule_dehiscence import sub,add,mul,dot,cross,norm,unit,valve_points

def sq(v):return dot(v,v)
def pseg(p,a,b):
 d=sub(b,a);k=sq(d)
 return sq(sub(p,add(a,mul(d,max(0.,min(1.,dot(sub(p,a),d)/k))))))if k>1e-24 else sq(sub(p,a))
def ptri(p,a,b,c):
 ab=sub(b,a);ac=sub(c,a);ap=sub(p,a);d1=dot(ab,ap);d2=dot(ac,ap)
 if d1<=0 and d2<=0:return sq(ap)
 bp=sub(p,b);d3=dot(ab,bp);d4=dot(ac,bp)
 if d3>=0 and d4<=d3:return sq(bp)
 vc=d1*d4-d3*d2
 if vc<=0 and d1>=0 and d3<=0:return sq(sub(p,add(a,mul(ab,d1/(d1-d3)))))
 cp=sub(p,c);d5=dot(ab,cp);d6=dot(ac,cp)
 if d6>=0 and d5<=d6:return sq(cp)
 vb=d5*d2-d1*d6
 if vb<=0 and d2>=0 and d6<=0:return sq(sub(p,add(a,mul(ac,d2/(d2-d6)))))
 va=d3*d6-d5*d4
 if va<=0 and d4-d3>=0 and d5-d6>=0:
  w=(d4-d3)/((d4-d3)+(d5-d6));return sq(sub(p,add(b,mul(sub(c,b),w))))
 den=va+vb+vc
 if abs(den)<1e-22:return min(pseg(p,a,b),pseg(p,b,c),pseg(p,c,a))
 n=cross(ab,ac);return dot(ap,n)**2/sq(n)

def segseg(a,b,c,d):
 u=sub(b,a);v=sub(d,c);w=sub(a,c);uu=sq(u);vv=sq(v);uv=dot(u,v);uw=dot(u,w);vw=dot(v,w);D=uu*vv-uv**2
 ans=min(pseg(a,c,d),pseg(b,c,d),pseg(c,a,b),pseg(d,a,b))
 if D>1e-20:
  x=(uv*vw-vv*uw)/D;y=(uu*vw-uv*uw)/D
  if 0<=x<=1 and 0<=y<=1:ans=min(ans,sq(sub(add(a,mul(u,x)),add(c,mul(v,y)))))
 return ans

def segtri(p,q,a,b,c):
 n=cross(sub(b,a),sub(c,a));u=sub(q,p);den=dot(n,u)
 if abs(den)>1e-18:
  t=dot(n,sub(a,p))/den
  if 0<=t<=1:
   w=add(p,mul(u,t))
   if ptri(w,a,b,c)<1e-16:return 0.
 return min(ptri(p,a,b,c),ptri(q,a,b,c),segseg(p,q,a,b),segseg(p,q,b,c),segseg(p,q,c,a))

def seed_basis(seed):
 verts=seed['source_seed_vertices'];center=seed['source_seed_center_m'];z=unit(sub(verts[-1],verts[0]));p=sub(verts[1],center);x=unit(sub(p,mul(z,dot(p,z))));y=unit(cross(z,x));r=tuple(k*1.036 for k in seed['source_seed_body_semiaxes_m'])
 def normalized(p):return tuple(dot(sub(p,center),d)/r[i]for i,d in enumerate((x,y,z)))
 assert max(sq(normalized(p))for p in verts)<=1.0+1e-10
 return center,(x,y,z),r,normalized

def prepare_shell(mesh,fraction):
 p=valve_points(mesh,fraction);faces=[]
 for f in mesh.faces:
  for j in range(1,len(f)-1):
   a,b,c=(p[i]for i in (f[0],f[j],f[j+1]))
   lo=tuple(min(x[i]for x in (a,b,c))for i in range(3));hi=tuple(max(x[i]for x in (a,b,c))for i in range(3))
   faces.append((a,b,c,lo,hi))
 return faces

def clearance(seed,triangles,path):
 center,basis,r,tx=seed_basis(seed)
 assert path[0]==center
 # World donor-oriented upper bounding box for entire conservative swept
 # ellipsoid; only provably disjoint shell triangles excluded.
 m=tuple(math.sqrt(sum((d[i]*rv)**2 for d,rv in zip(basis,r)))for i in range(3));lo=tuple(min(p[i]for p in path)-m[i]*1.4 for i in range(3));hi=tuple(max(p[i]for p in path)+m[i]*1.4 for i in range(3))
 normtris=[];n=0
 for a,b,c,al,ah in triangles:
  if any(ah[i]<lo[i]or al[i]>hi[i]for i in range(3)):continue
  normtris.append(tuple(map(tx,(a,b,c))))
 w=list(map(tx,path));v=1.4**2
 for a,b in zip(w,w[1:]):
  for p,q,r0 in normtris:
   v=min(v,segtri(a,b,p,q,r0));n+=1
   if v<.05:return math.sqrt(v),n
 return math.sqrt(v),n

def path_candidates(seed,rho):
 C,basis,r,tx=seed_basis(seed);x,y,z=basis
 # Actual seed local radial x and capsule longitudinal z. Free upper
 # meridian opens first. In Cam a mature seed leaves the open locule;
 # in Rhodo small oblong seeds move through actual upper capsule gap.
 L=.027 if rho else .044
 # Keep original seed orientation throughout conservative test; actual
 # subsequent world motion can rotate only once clear of shell.
 for sh in (0.,-.15,-.30,.12,.3,-.55,.55):
  for lat in (0.,-.2,.2):
   q=add(C,add(mul(z,L),add(mul(x,sh*L),mul(y,lat*L))))
   yield [C,q]
 # A curved release path through center before the long final lift, if
 # existing true locule requires slight independent lateral movement.
 for sh in (-.15,-.3,.15,.3):
  q=add(C,add(mul(z,L*.22),mul(x,sh*L*.18)));e=add(C,add(mul(z,L),mul(x,sh*L*.45)));yield [C,q,e]

def choose_path(seed,triangles,rho):
 best=(-1,None,None)
 for p in path_candidates(seed,rho):
  c,n=clearance(seed,triangles,p)
  if c>best[0]:best=(c,p,n)
  if c>=1.005:return c,p,n
 return best
