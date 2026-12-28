"""Independent double-precision vector operations for source geometry audit.
Not Blender mathutils, not a native substitute or byte-identical claim.
The exact original organ equations can be evaluated against this explicit
ordinary vector algebra; conservative numeric clearance is required and
native float32 readback remains separate."""
import math
class Vector:
 def __init__(self,v):self.v=[float(x)for x in v];assert len(self.v)==3
 def __iter__(self):return iter(self.v)
 def __len__(self):return 3
 def __getitem__(self,k):return self.v[k]
 def __setitem__(self,k,v):self.v[k]=float(v)
 @property
 def x(self):return self.v[0]
 @x.setter
 def x(self,v):self.v[0]=float(v)
 @property
 def y(self):return self.v[1]
 @y.setter
 def y(self,v):self.v[1]=float(v)
 @property
 def z(self):return self.v[2]
 @z.setter
 def z(self,v):self.v[2]=float(v)
 def __add__(self,o):return Vector(a+b for a,b in zip(self,o))
 def __sub__(self,o):return Vector(a-b for a,b in zip(self,o))
 def __mul__(self,s):return Vector(a*s for a in self)
 __rmul__=__mul__
 def __truediv__(self,s):return self*(1/s)
 def __neg__(self):return self*(-1)
 def copy(self):return Vector(self)
 def dot(self,o):return sum(a*b for a,b in zip(self,o))
 def cross(self,o):
  a,b,c=self;d,e,f=o;return Vector((b*f-c*e,c*d-a*f,a*e-b*d))
 @property
 def length(self):return math.sqrt(self.dot(self))
 def normalized(self):
  n=self.length;return self/n if n else Vector((0,0,0))
 def lerp(self,o,t):return self*(1-t)+o*t
