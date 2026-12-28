"""Distinct source topology candidate. Restore the original true trunk skin
above the measured Camellia root6 juvenile collar aperture, rather than
lowering or moving the old bridge through itself. Preserve every existing
raw vertex, root ring, organ and clock. Only added trunk ring vertices are
evaluated by the original vascular source. Compact juvenile collar must be
qualified at the current date; no general adult or full-life claim."""
from copy import copy
def compact_skin(original):
 assert original.slug=='camellia-japonica'
 s=copy(original);s.descriptors=list(original.descriptors);ids={d:i for i,d in enumerate(s.descriptors)}
 assert len(ids)==len(s.descriptors)
 def vid(k,c):
  d=(0,k,c)
  if d not in ids:ids[d]=len(s.descriptors);s.descriptors.append(d)
  return ids[d]
 old_bridge=[j for j,f in enumerate(original.faces)if any(original.descriptors[v][0]==0 for v in f)and any(original.descriptors[v][0]==6 for v in f)]
 assert len(old_bridge)==40
 assert {original.descriptors[v][1]for j in old_bridge for v in original.faces[j]if original.descriptors[v][0]==0}==set(range(1,11))
 # Exact old aperture sectors38..42 and original ring1 retained.
 # Reduce high upper boundary from ring10 to ring3, returning actual
 # existing upper trunk strips to the continuous bole.
 restored=[(vid(k,c),vid(k,c+1),vid(k+1,c+1),vid(k+1,c))for k in range(3,10)for c in range(38,42)]
 p=[vid(1,c)for c in range(38,43)]+[vid(k,42)for k in range(2,4)]+[vid(3,c)for c in range(41,37,-1)]+[vid(2,38)]
 q=[ids[(6,0,c)]for c in list(range(2,16))+[0,1]]
 m,n=len(p),len(q);j=k=0;bridge=[]
 # Same original directed monotone stitch, same first child sector2,
 # but a physically compact parent opening with actual new tissue.
 while j<m or k<n:
  p0=p[j%m];q0=q[k%n];jn=(j+1)*n;kn=(k+1)*m
  if j<m and k<n and jn==kn:bridge.append((p0,p[(j+1)%m],q[(k+1)%n],q0));j+=1;k+=1
  elif j<m and(k==n or jn<kn):bridge.append((p0,p[(j+1)%m],q0));j+=1
  else:bridge.append((p0,q[(k+1)%n],q0));k+=1
 old=set(old_bridge)
 s.faces=[f for j,f in enumerate(original.faces)if j not in old]+restored+bridge
 s.face_axis=[a for j,a in enumerate(original.face_axis)if j not in old]+[0]*len(restored)+[6]*len(bridge)
 assert s.descriptors[:len(original.descriptors)]==original.descriptors
 return s,restored,bridge,old_bridge
