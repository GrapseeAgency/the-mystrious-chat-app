"""V243 local ground optical source candidate. A real older native view showed
an abrupt artificial flat ground horizon and nearby uniform needle-like grass.
Preserve the exact existing root terrain 129x129 mesh and all contact/leaf
ground evidence. Add only a distinct continuous distant annulus beyond the
exact existing terrain square; keep its innermost edge position identical.
Optionally use the existing reviewed curved blade geometry for same old
nearby grass positions and original dimensions, no new blade count/coverage,
no false image/card or foreground root concealment. No native launch.
"""
import math
from surface_floor import add_curved_local_grass,smooth

def outer_floor_source(terrain):
 g=terrain.grid();extent=g[-1];n=len(g)
 assert n==129 and g[0]==-extent
 # CCW perimeter at exactly every original boundary vertex, no duplicate
 # corner or overlap. Outer quad edges share corresponding exact coordinates.
 rim=[(x,g[0])for x in g[:-1]]+[(extent,y)for y in g[:-1]]+[(x,extent)for x in g[::-1][:-1]]+[(g[0],y)for y in g[::-1][:-1]]
 assert len(rim)==4*(n-1) and len(set(rim))==len(rim)
 steps=(1.,1.32,1.84,2.60,3.65);H=terrain.H;vertices=[];faces=[];N=len(rim)
 for scale in steps:
  for x,y in rim:
   xx=x*scale;yy=y*scale
   # Existing exact soil grade continues. Distant subtle relief becomes
   # dominant only beyond original edge; zero height AND slope at join.
   roll=H*.016*smooth((scale-1.)/1.5)*(math.sin(xx/H*.74+yy/H*.33+.7)*math.cos(yy/H*.68-.41))
   vertices.append((xx,yy,terrain.height(xx,yy)+roll))
 for ring in range(len(steps)-1):
  for i in range(N):
   j=(i+1)%N;faces.append((ring*N+i,(ring+1)*N+i,(ring+1)*N+j,ring*N+j))
 # Exact inner ring matches prior source continuous physical soil mesh.
 assert all(vertices[i]==(x,y,terrain.height(x,y))for i,(x,y) in enumerate(rim))
 return vertices,faces

def add_existing_near_floor_blade(geo,Vector,terrain,grade,species_height,base,px,py,phi,L,w,mat):
 """Same old actual source grass seed/position/size/material, not another
 layer of filler. Use existing V23 actual 11-vertex bent leaf geometry only
 for the nearest original blades. Far source 5-vertex shape remains exact.
 No root-mask removal, no extra blade count, and no altered RNG."""
 if math.hypot(px,py)<=species_height*.30 and math.hypot(px,py)>base*1.8:
  add_curved_local_grass(geo,px,py,grade.low(px,py)-.00008,phi,L,w,mat)
  return True
 e=Vector((math.cos(phi),math.sin(phi),0));perp=Vector((-e.y,e.x,0));p=Vector((px,py,terrain.height(px,py)))
 a0=geo.vertex(p+perp*w/2);a1=geo.vertex(p-perp*w/2);b=geo.vertex(p+e*L*.19+Vector((0,0,L*.58))+perp*w*.38);c=geo.vertex(p+e*L*.19+Vector((0,0,L*.58))-perp*w*.38);d=geo.vertex(p+e*L*.51+Vector((0,0,L*.9)))
 geo.quad(a0,a1,c,b,mat);geo.face((b,c,d),mat)
 return False
