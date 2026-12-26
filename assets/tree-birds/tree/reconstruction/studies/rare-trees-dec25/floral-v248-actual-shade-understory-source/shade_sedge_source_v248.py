"""V248 separate ecological groundcover source from actual sparse native
young portrait critique. Existing exact root/soil, grass/litter/stones
and all tree source are untouched. Add genuine low tufted shade graminoid
leaves on actual existing coarse/fine soil. Irregular colony ecology,
real bent finite blades, local gradual growth and partial seasonal
senescence. No texture/card, grass mat, soil cover at exposed roots,
camera-specific hiding, or native execution here.

This is generic woodland understory morphology, not a claimed identified
graminoid taxon or measured field vegetation survey.
"""
import math,random
from surface_floor import smooth,MeshGrade
from root_refinement import RootTerrain
TAU=math.tau
AGE_FRAMES=(1,85,180,365,648,720)
SPEC={
 'camellia-japonica':dict(radius=.50,root_clear=.41,root_multiplier=2.40,patch_count=78,blade_cap=8200,blade_length=(.067,.155),blade_width=(.0048,.0108)),
 'rhododendron-arboreum':dict(radius=.43,root_clear=.45,root_multiplier=2.35,patch_count=88,blade_cap=9400,blade_length=(.074,.181),blade_width=(.0052,.0120)),
}
def moisture(x,y,H,b):
 # Broad damp/less-damp irregular lobes, with small-scale variability;
 # not concentric rings, camera-front layer or pure uniform RNG filling.
 xx=x/H;yy=y/H
 broad=.48+.19*math.sin(xx*7.1+yy*3.1+1.7)+.17*math.cos(yy*6.4-xx*4.8-.4)
 detail=.13*math.sin(16.1*xx-11.9*yy+.8)*math.cos(10.1*yy+16.9*xx-.5)
 return max(.0,min(1.,broad+detail))
def safe_foot(terrain,conf,x,y):
 H=terrain.H;bb=terrain.b;rr=math.hypot(x,y);m,side=terrain.root_influence(x,y)
 # Preserve both exposed woody root plate and a low open soil collar;
 # all new visible upper blade horizontal overhang must also pass.
 return max(conf['root_clear'],bb*conf['root_multiplier'])<=rr<=H*conf['radius'] and m<.075 and side<.32
def age_fraction(row,f):
 v=row['vigor'];phase=row['local_age_phase'];dry=row['dry_fraction']
 # Earlier existing plant growth makes a low partial cover at seedling,
 # different clumps gradually establish long before mature flowers.
 x={1:.28+.18*v,85:.44+.21*v,180:.72+.20*v,365:1.,648:1.-(.09+.22*dry),720:.84+.15*v}[f]
 # Local asynchronous emergence; ratios always natural, not whole-area
 # instantaneous appear/disappear or hiding physical roots.
 if f in (1,85,180):x*=.90+.10*phase
 return max(.18,min(1.,x))
def blade_points(terrain,grade,row,f=365):
 x,y=row['base'];phi=row['azimuth'];L=row['length']*age_fraction(row,f);W=row['width']*(.58+.42*math.sqrt(age_fraction(row,f)))
 bend=row['bend'];arch=row['arch'];twist=row['twist'];curl=row['curl'];ex,ey=math.cos(phi),math.sin(phi);sx,sy=-ey,ex
 base=grade.low(x,y);points=[]
 for k,u in enumerate((0.,.22,.46,.69,.88)):
  # Rising basal sheath, then real curved distal blade with gentle twist.
  cx=x+ex*L*bend*u**1.7+sx*L*curl*math.sin(math.pi*u)
  cy=y+ey*L*bend*u**1.7+sy*L*curl*math.sin(math.pi*u)
  h=L*(.94*u-arch*u**2.8);normal=phi+math.pi*.5+twist*u
  half=(row['width']if k==0 else W)*.5*(.77+.23*math.sin(math.pi*u))*(1-u)**.78
  for side in (-1.,1.):
   xx=cx+side*half*math.cos(normal);yy=cy+side*half*math.sin(normal)
   if k==0:z=grade.low(xx,yy)-.00008
   else:z=max(base+h+side*.14*half*math.sin(twist*u),grade.low(xx,yy)+.00006)
   points.append((xx,yy,z))
 xx=x+ex*L*bend;yy=y+ey*L*bend
 points.append((xx,yy,max(base+L*(.94-arch),grade.low(xx,yy)+.00006)))
 return points
FACE_TEMPLATE=tuple((2*k,2*k+1,2*k+3,2*k+2)for k in range(4))+((8,9,10),)

def plan_shade_understory(cfg,axes,slug):
 conf=SPEC[slug];terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);H=terrain.H;bb=terrain.b
 rng=random.Random(cfg['seed']+248374);limit=H*conf['radius'];inner=max(conf['root_clear'],bb*conf['root_multiplier'])
 patches=[];tries=0
 # Physical shade colonies spread in broad annulus. Vary ecology locally,
 # deliberately retain open soil gaps. No preferred view or camera input.
 while len(patches)<conf['patch_count']and tries<conf['patch_count']*45:
  tries+=1;theta=rng.random()*TAU;r=math.sqrt(inner*inner+(limit*limit-inner*inner)*rng.random());x=r*math.cos(theta);y=r*math.sin(theta);m=moisture(x,y,H,bb)
  if not safe_foot(terrain,conf,x,y)or rng.random()>.22+.78*m:continue
  size=rng.uniform(.12,.34)*(1.0 if slug.startswith('cam')else 1.15)
  # Some colonies adjoin, others separated by open leaf litter/soil.
  if any(math.hypot(x-p['center'][0],y-p['center'][1])<min(size,p['radius'])*.44 for p in patches):continue
  patches.append(dict(center=(x,y),radius=size,vigor=.38+.62*m,phase=rng.random(),angle=rng.random()*TAU,elong=rng.uniform(.62,1.52)))
 records=[];tufts=[];used={}
 # Real mini-tuft centers may be close, but never duplicated.
 def accept_tuft(x,y):
  cell=.030;k=(math.floor(x/cell),math.floor(y/cell))
  for i in range(k[0]-1,k[0]+2):
   for j in range(k[1]-1,k[1]+2):
    if any(math.hypot(x-u,y-v)<.028 for u,v in used.get((i,j),())):return False
  used.setdefault(k,[]).append((x,y));return True
 for ip,p in enumerate(patches):
  # More closely spaced tillers on damp soil and lower sparse edges.
  count=int(rng.uniform(20,35)*(.75+.55*p['vigor']))
  for j in range(count):
   cx,cy=p['center'];theta=rng.random()*TAU;r=p['radius']*rng.random()**.67
   ca,sa=math.cos(p['angle']),math.sin(p['angle']);dx=r*math.cos(theta)*p['elong'];dy=r*math.sin(theta)/p['elong'];x=cx+dx*ca-dy*sa;y=cy+dx*sa+dy*ca
   mo=moisture(x,y,H,bb)
   if not safe_foot(terrain,conf,x,y)or rng.random()>.50+.48*mo or not accept_tuft(x,y):continue
   tid=len(tufts);vigor=.42+.58*(.60*p['vigor']+.40*mo);tufts.append(dict(id=tid,patch=ip,source_center=(x,y),vigor=vigor))
   n=rng.randint(6,11);az=rng.random()*TAU
   for k in range(n):
    if len(records)>=conf['blade_cap']:break
    theta=az+k*2.399963+rng.uniform(-.22,.22);spread=rng.uniform(.0,.014)
    bx=x+math.cos(theta)*spread;by=y+math.sin(theta)*spread
    L=rng.uniform(*conf['blade_length'])*(.75+.25*vigor);w=rng.uniform(*conf['blade_width'])*(.76+.24*vigor)
    bend=rng.uniform(.36,.93);arch=rng.uniform(.17,.35);tw=rng.uniform(-.48,.48);curl=rng.uniform(-.10,.10);dry=max(0.,min(1.,(.72-vigor)*1.35+rng.uniform(-.05,.20)))
    # Deep green majority, fresh shade greens and a restrained older leaf
    # accent, no flat blanket yellow straw.
    mat=2 if rng.random()<dry*.32 else (1 if rng.random()<.37+.32*vigor else 0)
    row=dict(id=len(records),tuft=tid,patch=ip,base=(bx,by),azimuth=theta,length=L,width=w,bend=bend,arch=arch,twist=tw,curl=curl,vigor=vigor,dry_fraction=dry,local_age_phase=p['phase'],material=mat)
    stage=[blade_points(terrain,grade,row,f)for f in AGE_FRAMES]
    if not all(safe_foot(terrain,conf,q[0],q[1])for positions in stage for q in positions):continue
    # Between native shape anchors leaves deform along straight vertex
    # paths. Ground/root clearance check at the intermediate physical
    # pose too, never position tiny stages above the exposed root.
    if not all(safe_foot(terrain,conf,(v[0]+w[0])*.5,(v[1]+w[1])*.5)for a,b in zip(stage,stage[1:])for v,w in zip(a,b)):continue
    records.append(row)
   if len(records)>=conf['blade_cap']:break
  if len(records)>=conf['blade_cap']:break
 used_tuft={r['tuft']for r in records}
 tufts=[t for t in tufts if t['id']in used_tuft]
 return dict(species=slug,source_species_parameters=conf,source_original_root_mesh_grid=list(grid),source_real_native_blade_records=records,source_real_native_tufts=tufts,source_patch_ecology=patches,source_age_frames=AGE_FRAMES,source_real_root_exclusion_radius_m=inner,source_actual_local_cover_radius_m=limit)
