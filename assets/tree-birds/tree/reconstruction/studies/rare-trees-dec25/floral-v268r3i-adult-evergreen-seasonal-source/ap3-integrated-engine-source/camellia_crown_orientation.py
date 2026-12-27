"""Species-specific natural evergreen crown roll, not modified donor geometry.
Camellia glossy alternate leaves unfold on irregular spreading branchlets;
light-facing mature leaf normals and distal extension guide modest shoot roll.
All stem bases/axes, original source variants, phyllotaxis and clocks remain.
"""
import math
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
 n=math.sqrt(dot(a,a))
 return tuple(x/n for x in a) if n>1.e-10 else (0.,0.,1.)
def local_roll(p,a):
 c,s=math.cos(a),math.sin(a);x,y,z=p
 return c*x-s*y,s*x+c*y,z
def align_z(v,tangent):
 # Exact shortest-arc orientation from positive z, matching native seat frame.
 t=unit(tangent);k=cross((0.,0.,1.),t);d=t[2]
 if d<-1+1.e-9:return v[0],-v[1],-v[2]
 q=cross(k,v);qq=cross(k,q)
 return tuple(v[i]+q[i]+qq[i]/(1+d)for i in range(3))
def cluster_signature(g):
 # The actual S2 leaf-frame metadata, not a fake idealized paper leaf.
 # Blade area weighting retains original dimensions and relative ages.
 return tuple((X,Z,L*W,base)for lo,hi,base in g.leaf_pivots for X,Y,Z,L,W,phase in (g.cam_leaf_frames[lo],))
def exposure(signature,site,angle):
 tangent=site['tangent'];p=site['point'];rad=unit((p[0],p[1],0.))
 # Broad glossy upper surfaces favor the diffuse overhead skylight, with
 # mild outward-facing gradient. No hard uniform horizontal flattening.
 target=unit((.18*rad[0],.18*rad[1],1.))
 total=0.;area=0.
 for X,Z,A,base in signature:
  x=align_z(local_roll(X,angle),tangent);z=align_z(local_roll(Z,angle),tangent)
  sky=max(-.35,dot(z,target))
  outward=dot(x,rad)
  total+=A*(sky+.10*outward+.08*min(0.,z[2]));area+=A
 return total/area
def camellia_crown_roll(site,signature):
 # Flower/bud/fruit variants and nearby supporting native sprays remain
 # identical. Individual juvenile leaf emergence has exact proven seats
 # and is explicitly excluded. Branch/root sites never change coordinates.
 if site.get('flower')or site.get('interim')or site.get('juvenile')or site.get('individual_upper'):return 0.
 if not signature:return 0.
 # Axis-coherent modest roll with a small local phase term creates uneven
 # neighboring fans, not identical cloned rosettes. A zero candidate is
 # always permitted. Require a real increase in upper-light exposure.
 ax=site['axis'];u=site.get('station',1.);phase=site['phase']
 pref=.60*math.sin(ax*2.399963+u*1.73)+.22*math.sin(phase*math.tau)
 candidates=(0.,-.88,-.60,-.30,.30,.60,.88,max(-.88,min(.88,pref)))
 baseline=exposure(signature,site,0.)
 best=max(candidates,key=lambda a:exposure(signature,site,a)-.022*abs(a-pref)-.012*abs(a))
 return best if exposure(signature,site,best)>=baseline+.004 else 0.
