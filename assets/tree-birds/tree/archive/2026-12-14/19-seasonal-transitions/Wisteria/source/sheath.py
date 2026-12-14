"""Bud-scale laminae and the surface the old leaf uncovers.
Intrinsic mm. X is outward from the cane, Z follows its local pith.
Use three native controls, not frame handlers. Topology is shared by all states.
"""
from math import cos,sin,pi
import numpy as np
def sheath(form,leaf,wake):
 # (1,0) leaf present, (0,0) winter scar, (0,1) opening spring scales.
 # A broad heel with a flat face fits across the grain. Keep the first
 # control ring centred on the original axis a millimetre below the node.
 curl=(-.31,-.11,.18,.37)[form%4]
 k=(.94,1.03,1.,.97)[form%4]
 verts=[];faces=[];slots=[];islands={}
 def point(x,y,z):verts.append((x,y,z))
 def face(ids,slot):faces.append(tuple(ids));slots.append(slot)
 def tube(name,series,n):
  base=len(verts)
  for j,(x,y,z,w,h,s,slot)in enumerate(series):
   for i in range(n):
    a=2*pi*i/n
    # Slightly narrower under the lip; flattened lower curve.
    q=sin(a);g=cos(a)
    # Low oval curl, interrupted lip and ragged vascular impressions.
    taper=max(0.,min(1.,(x-2.3)/1.55))
    if name in ('heel','pad'):
     bite=.118*cos(3.*a+.65+curl*4.)-.053*sin(5.*a+1.5)
     point(x+s*q+taper*(.059*bite+.048*g-.057*g*g),
           y+w*g*(1.+.084*q+taper*.36*bite),
           z+h*q*(1.-.063*taper+.54*taper*bite)+taper*(.249*g*g-.084*g))
    else:
     dent=1.+.15*cos(3.*a+y)-.062*sin(5.*a+2.*z)
     point(x+s*q+.012*g,y+w*g*dent,z+h*q*dent+w*.21*g*(1 if y<0 else -1))
    if j:
     a0=base+(j-1)*n+i;b=base+(j-1)*n+(i+1)%n
     face((a0,b,b+n,a0+n),slot)
  face(range(base+n-1,base-1,-1),series[0][-1])
  face(range(len(verts)-n,len(verts)),series[-1][-1])
  islands[name]=(base,len(verts))
 r=4.1+.27*curl
 # The start rings enter the branch on both sides of the trace.
 tube('heel',[(0,0,-1.13,1.76,1.32,0,0),(.80,0,-1.17,2.031,2.589,-.31,0),
  (1.46,.18*curl,-1.11,2.174,2.853,-.631,0),(2.34,.18*curl,-.819,2.195,2.314,-.527,0),
  (3.19,.12*curl,-.409,2.104,1.764,-.302,0),(3.68,.06*curl,-.14,1.99,1.483,-.18,0),
  (r-.12,0,-.131,1.871,1.334,-.13,1),(r+.086,0,-.124,1.74,1.19,-.08,1),
  (r+.103,0,-.12,1.607,1.054,-.068,1),(r-.041,0,-.114,1.516,.965,-.061,2),
  (r-.12,0,-.104,1.119,.674,-.035,2),(r-.102,0,-.105,.627,.364,-.022,2)],9)
 # Surface of the petiolar pad. It withdraws behind the scar, not into
 # a zero-sized triangle. Three vascular traces emerge from under it.
 h=r-.713+leaf*.906
 tube('pad',[(r-.891,0,-.109,1.56,1.,-.06,0),(h-.08,0,-.1,1.56,.992,-.061,6),
  (h+.224*leaf,0,-.062,1.41,.85,-.05,6),(h+.47*leaf+.05,0,-.006,.813,.673,-.038,6)],10)
 for i in (-1,0,1):
  y=i*(.851-.076*curl)+.033*curl+.061*(not i)
  z=-.389+.414*abs(i)+.094*curl*i-.053*i
  w=.831+.163*i*curl-.093*i
  a=r-.083+.043*(not i)
  tube('bundle'+str(i),[(a-.23,y,z,.264*w,.144,0,2),(a+.059,y,z,.27*w,.139,0,2),
    (a+.115,y,z,.234*w,.122,0,3),(a+.122,y,z,.17*w,.073,0,4),(a+.081,y,z,.084*w,.055,0,4)],7)
 # Folded green apex between the three scales. The outer tissue can
 # retreat without exposing an empty hollow at the end of the branch.
 scale=(1.-.505*leaf)
 length=(5.76+2.41*wake)*k*scale
 base=len(verts)
 for j in range(8):
  t=j/7;roundness=sin(pi*t)**.68
  rad=(.119+.982*roundness-.052*t)*scale*(1.+.073*wake)
  x=2.535+(1.68+.823*wake)*scale*t+curl*t*t*.366
  z=.705+length*t
  for i in range(9):
   a=i*2*pi/9+.36*t
   bulge=rad*(1.+.201*cos(3.*a+5.*t))
   point(x+.83*bulge*cos(a),(.36*curl+.11)*t+bulge*sin(a),z-.147*bulge*cos(a))
   if j:
    aa=base+(j-1)*9+i;b=base+(j-1)*9+(i+1)%9
    face((aa,b,b+9,aa+9),6 if i not in (1,4,7) else 7)
 face(range(base+8,base-1,-1),6);face(range(len(verts)-9,len(verts)),7)
 islands['core']=(base,len(verts))
 # Three staggered sepia bud scales. Each thin shell has an individual
 # shoulder, edge, amount of reflex and lean. No radial extrusion.
 for i in range(3):
  a0=(.688,2.809,4.931)[i]+curl
  b=len(verts)
  height=(7.335-.441*i)*scale*k
  for j in range(9):
   t=j/8;w=sin(pi*t)
   for h0 in range(9):
    v=(h0-4.)*.25
    flare=wake*(1.-.121*i)*(1.+.056*v)
    width=(1.536-.546*t**3+.196*t**7)*(1.-.212*flare*t)
    alpha=a0+width*v+.324*t-.162*w+curl*t*t*.19
    rad=(1.208+1.216*w**.838-1.024*t**2)*(1.-.119*i)*scale
    rad*=1.-.163*v*v+.042*sin(3.4*v+curl)*w+.074*abs(v)**6
    rad+=flare*(.33*w+2.11*t*t+.086*t*v)
    x=2.48+(1.949+.073*i)*t*scale+curl*t*t*.264
    side=.346*curl*t**2+.093*t
    z=.385+.092*i+height*(t-.108*v*v*w-.022*t**5*v*v+.024*v*w)
    z-=flare*(.838*t*t+.19*t**4)
    z+=.146*w*sin(4.*v+t*3.+2.21*i)*(abs(v)**3)
    point(x+.873*rad*cos(alpha),side+rad*sin(alpha),z-.263*rad*cos(alpha))
    if j and h0:
     aa=len(verts)-11
     face((aa,aa+1,aa+10,aa+9),8 if h0 in (1,8) or j==8 else (9 if i==1 else 5))
  islands['scale'+str(i)]=(b,len(verts))
 return np.array(verts)*.001,faces,slots,islands
