"""Petal pigment/optical coordinates derived from exact finite native
corolla shell topology; same material coordinates travel with genuine bud
folding. No geometry, actor, pose or seasonal clocks changed. Pigment scales
are restrained illustrative art parameters, not field measurements."""
import math,hashlib,struct
from array import array
MASK='V266 genuine petal tissue';UV='V266 petal axial side lobe';METRIC='V266 original open tissue metric';CROSS='V266 finite radial transverse'
ATTRS={MASK:1,UV:3,METRIC:3,CROSS:1}
REFERENCES={
 'rhododendron-arboreum':dict(primary='Flora of China, Rhododendron arboreum species account',url='https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337',art='Corolla five-lobed with basal black-blotched nectar pouches and dark spotting; continuous throat pigment and real clustered small flecks replace artificial whole-face spots.'),
 'camellia-japonica':dict(primary='Flora of China, Camellia japonica species account',url='https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034',art='Wild-type few broad, obovate fleshy petals; gentle tissue-aligned optical variation rather than colored radial stripes or extra cultivar petals.')}
def need(v,s):
 if not v:raise RuntimeError(s)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
 d=math.sqrt(dot(a,a));need(d>1e-9,'nonzero actual petal tissue axis required');return mul(a,1/d)
def mean(pts):
 n=len(pts);need(n>0,'nonempty actual petal ring required');return tuple(sum(p[i]for p in pts)/n for i in range(3))
def fhash(fields):return {n:hashlib.sha256(memoryview(v).cast('B')).hexdigest()for n,v in fields.items()}
def layouts(rho,variant):
 # 18 pedicel + 15 sepal + 800 fused corolla + 10*(15 filament+
 # 23 anther) + 18 style + 23 stigma =1254 vertices per original real flower.
 return [dict(start=i*1254+33,rows=8,cols=50)for i in range(19)] if rho else [dict(start=720+i*288,rows=16,cols=9)for i in range(6+variant%2)]
def actual_fields(slug,variant,pos,fold,faces,mi,M):
 rho=slug.startswith('rho');need(slug in REFERENCES and 0<=variant<8 and len(pos)==len(fold)and len(faces)==len(mi),'actual original finite flower data required')
 lay=layouts(rho,variant);N=len(pos);fs={k:array('f',[0.])*(a*N)for k,a in ATTRS.items()};valid=set();rows=[]
 need(N==19*1254 if rho else N>lay[-1]['start']+288,'actual original finite flower geometry extent differs')
 for k,r in enumerate(lay):
  a,n,m=r['start'],r['rows'],r['cols'];q=lambda i,j,s=0:a+2*(i*m+j)+s
  ids=set(range(a,a+2*n*m));need(not ids&valid and max(ids)<N,'actual petal finite shell overlap');valid|=ids
  if rho:
   centers=[mean([pos[q(i,j)]for j in range(m)])for i in range(n)];z=unit(sub(centers[-1],centers[0]));r0=sub(pos[q(0,0)],centers[0]);x=unit(sub(r0,mul(z,dot(r0,z))));y=unit(cross(z,x));origin=centers[0]
  else:
   c=m//2;centers=[mean([pos[q(i,c)],pos[q(i,c,1)]])for i in range(n)];x=unit(sub(centers[-1],centers[0]));r0=sub(pos[q(n//2,m-1)],pos[q(n//2,0)]);y=unit(sub(r0,mul(x,dot(r0,x))));z=unit(cross(x,y));origin=centers[0]
  moved=0;maxfold=0.;thick=[];axislen=0.;prev=centers[0];crosswidth=[]
  for i in range(n):
   u=i/(n-1);axislen+=math.dist(prev,centers[i]);prev=centers[i]
   crosswidth.append(math.dist(pos[q(i,0)],pos[q(i,m//2 if rho else m-1)]))
   for j in range(m):
    d=math.dist(pos[q(i,j)],pos[q(i,j,1)]);need(0.00020<d<.0012,'actual original finite two-sided petal thickness differs');thick.append(d)
    lobe=math.cos(5*2*math.pi*j/m) if rho else 0.
    transverse=2*j/(m-1)-1 if not rho else 0.
    for s in (0,1):
     p=q(i,j,s);d=math.dist(pos[p],fold[p]);moved+=d>1e-8;maxfold=max(maxfold,d);v=sub(pos[p],origin)
     fs[MASK][p]=1.;fs[UV][3*p:3*p+3]=array('f',[u,1. if s==0 else -1.,lobe]);fs[METRIC][3*p:3*p+3]=array('f',[dot(v,x),dot(v,y),dot(v,z)]);fs[CROSS][p]=transverse
  need(maxfold>.010 and moved>=.75*len(ids)and .025<axislen<.065,'actual original folded petal motion and metric extent differ')
  rows.append(dict(real_shell_index=k,source_vertex_range=[a,a+len(ids)],actual_shell_points=len(ids),actual_moving_original_petal_points=moved,actual_original_max_fold_displacement_m=maxfold,actual_open_central_axis_length_m=axislen,actual_open_shell_thickness_range_m=[min(thick),max(thick)],actual_open_transverse_diameter_or_width_range_m=[min(crosswidth),max(crosswidth)],actual_baseline_fold_closed_geometry_preserved=True))
 # Every native petal material face must be entirely within its true
 # finite shell. Every shell face remains original actual ring topology.
 fam={'rho_petals','rho_petals_inside','rho_throat','rho_fleck'}if rho else {'cam_petal','cam_petal_light','cam_petal_back'};ma={M[k]for k in fam};counts={k:0 for k in fam};rev={M[k]:k for k in fam}
 for f,v in zip(faces,mi):
  actual=all(p in valid for p in f);partial=any(p in valid for p in f)
  need(actual==(v in ma)and not(partial and not actual),'actual original petal shell/material support mismatch')
  if actual:counts[rev[v]]+=1
 need(sum(counts.values())==(19*800 if rho else len(lay)*286),'actual original finite petal topology face count differs')
 need(all(math.dist(p,q)==0 for i,(p,q)in enumerate(zip(pos,fold))if i not in valid),'actual old noncorolla geometry moved by original closed position')
 return fs,dict(real_native_shells=rows,actual_original_corolla_vertex_count=len(valid),actual_original_corolla_face_count=sum(counts.values()),actual_original_corolla_material_face_counts=counts,actual_original_noncorolla_points_masked=N-len(valid),actual_original_closed_shape_and_all_noncorolla_coordinates_exact=True)
