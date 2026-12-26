"""Optional distinct physical landscape complement; not silently enabled.

The actual older f180 portrait horizon is nearly a straight grey line.
Preserve exact local soil grid and existing outer annulus footprint and
inner 512 vertex seam. Only the distant existing annulus elevations
become a gentle natural low rolling terrain grade. No vertical world
backdrop, fake image, added secondary trees, root or camera edit.
"""
import math
from floor_continuation import outer_floor_source
from surface_floor import smooth
def candidate_rolling_outer_grade(terrain):
 old,faces=outer_floor_source(terrain);extent=terrain.grid()[-1];H=terrain.H;vertices=[]
 assert len(old)==2560 and len(faces)==2048
 for i,(x,y,z)in enumerate(old):
  if i<512:vertices.append((x,y,z));continue
  # Existing landscape annulus begins beyond actual local soil grid.
  # Genuine normal slope blends smoothly from zero at its inner seam.
  r=max(abs(x),abs(y))/extent;f=smooth((r-1.)/2.65)
  xx=x/(H*2.2);yy=y/(H*2.2)
  # broad hills and saddles; sub-metre to modest metre-scale rises,
  # not a steep artificial ring wall. No camera direction input.
  relief=H*f*(.095+.105*math.sin(xx*.83+yy*.47+.6)*math.cos(yy*.69-xx*.24-.3)+.055*math.sin(xx*.47-yy*.81+1.2))
  vertices.append((x,y,z+relief))
 assert vertices[:512]==old[:512]
 assert all(v[:2]==u[:2]for v,u in zip(vertices,old))
 return vertices,faces
