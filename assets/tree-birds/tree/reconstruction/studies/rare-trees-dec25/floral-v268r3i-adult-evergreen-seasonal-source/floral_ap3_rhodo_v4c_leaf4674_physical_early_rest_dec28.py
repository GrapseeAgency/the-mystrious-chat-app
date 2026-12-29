"""V4c one existing finite leaf4674 local rest flex; actual V4 contact lies
16–40% along blade and neighbor is below its dorsal normal. Keep petiole
18 vertices, actor, clock, face topology unchanged, bend earlier part of
lamina gently upward to physically separate two existing leaves.
"""
import math
from floral_ap3_source_vector_double_dec28 import Vector as V
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def apply(g,i,st,w,frame):
 if i!=4674:return g
 assert st['axis']==3452 and st.get('individual_upper')
 if frame<st['birth']or w<=.06:return g
 t=smooth((w-.06)/.35);pitch=.34*t
 a=sum((V(v)for v in g.v[:6]),V((0,0,0)))/6;p=sum((V(v)for v in g.v[12:18]),V((0,0,0)))/6
 X=(p-a).normalized();Y=V((-X[1],X[0],0.)).normalized();Z=X.cross(Y).normalized()
 L=max((V(v)-p).dot(X)for v in g.v[18:]);before=list(g.v[:18]);faces=list(g.f)
 for j in range(18,len(g.v)):
  q=V(g.v[j])-p;x=q.dot(X);y=q.dot(Y);z=q.dot(Z);aa=pitch*smooth((x/L-.02)/.18)
  if aa:g.v[j]=tuple(p+X*(x*math.cos(aa)-z*math.sin(aa))+Y*y+Z*(x*math.sin(aa)+z*math.cos(aa)))
 assert before==g.v[:18]and faces==g.f
 return g
