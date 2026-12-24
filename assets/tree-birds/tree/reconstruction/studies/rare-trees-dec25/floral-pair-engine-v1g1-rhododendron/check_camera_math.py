"""Conservative physical organ/wood envelope projection in fixed authored portrait.
This is geometry math, not a Blender raster or device test.
"""
import math,json
from plant_graph import graph,sub,unit,add
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
out=[]
for slug in ('rhododendron-arboreum',):
 c,axes,sites=graph(slug);H=c['adult_height_m'];cam=(H*.82,-H*2.68,H*.68);target=(0,0,H*.51)
 forward=unit(sub(target,cam));right=unit(cross(forward,(0,0,1)));up=cross(right,forward)
 # Exact vertical camera fit of 24mm sensor height, per-species portrait lens.
 lens=46 if slug.startswith("rhodo") else 43;Y=24/(2*lens);X=Y*360/640
 corners=[]
 def add_box(p,r):
  for j in range(8):corners.append(add(p,tuple(r if j>>k&1 else -r for k in range(3))))
 for ax in axes:
  for p,r in zip(ax.points,ax.radii):add_box(p,r)
 # A deliberately conservative axis-aligned envelope around each living shoot,
 # covering maximum whole blade + stem + petiole and finite-angle breeze.
 # Plant proportions & prototype extents were separately checked in organ audit.
 bound=.420 # complete subordinate stem/leaf/central floral envelope, including finite breeze
 for st in sites:add_box(st['point'],bound)
 def project(p):
  dp=sub(p,cam);dep=dot(dp,forward);assert dep>0
  return dot(dp,right)/(dep*X),dot(dp,up)/(dep*Y)
 a=list(map(project,corners));lo=[min(x[0] for x in a),min(x[1] for x in a)];hi=[max(x[0] for x in a),max(x[1] for x in a)]
 assert all(-1<v<1 for v in lo+hi)
 out.append(dict(species=slug,camera_m=cam,target_m=target,frame_px=[360,640],focal_length_mm=lens,sensor_height_mm=24,conservative_shoot_box_radius_m=bound,ndc_lower=lo,ndc_upper=hi,minimum_margin_px=min((1+lo[0])*180,(1-hi[0])*180,(1+lo[1])*320,(1-hi[1])*320),samples=len(corners)))
print(json.dumps(dict(scope="Conservative fixed-lens arithmetic, no render or app viewport claim",results=out),indent=2))
