"""Additive Rhododendron juvenile art; S2 Camellia and all graph paths retained."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
o=a.output/'organs.py';s=o.read_text();token='def local_anthesis_donor(cfg,variant,rho,M):';assert s.count(token)==1
s=s.replace(token,'''def juvenile_upper_leaf_geo(rho,cfg,variant,M):
 # Keep the permanent adult second-year donor and exact 18 petiole vertices.
 # Juvenile R. arboreum displays crowded broad leathery oblong/oblanceolate
 # blades rather than the narrow, arrow-like previous upper donor.
 g=upper_individual_leaf_geo(rho,cfg,variant,M)
 if not rho:return g
 rng=random.Random(cfg['seed']+variant*3011+93037)
 L=rng.uniform(.073,.119);W=L*rng.uniform(.285,.34);lp=rng.uniform(.011,.018);tilt=rng.uniform(-.42,.22)
 # Same actual petiole frame; local x along the length, y across blade.
 x=V((1,0,tilt)).normalized();y=V((0,1,0));z=x.cross(y).normalized()
 # Subtle relative broadening to 0.35–0.40 aspect, maximum width above
 # middle; short rounded distal acumen, entire softly revolute margins.
 target=min(.045,L*(.355+.038*(.5+.5*math.sin(variant*2.12))))
 for i,p in enumerate(g.v):
  if i<18:continue
  q=V(p);xx=q.dot(x);yy=q.dot(y);zz=q.dot(z)
  u=max(0.,min(1.,(xx-lp)/L));edge=math.sin(PI*u)**.55
  broaden=1+(target/W-1)*edge*(.91+.18*u)
  # Supple distal droop, maximum on the terminal half, not on the seat.
  sag=L*(.045+.026*(.5+.5*math.sin(variant*2.41)))*u**2.1
  roll=.017*target*edge*(abs(yy)/max(W*.5,.0001))**1.6
  # A rounded blade broadens in the distal shoulder and closes naturally
  # at the original acuminate apex, with all actual veins moving together.
  shoulder=1+.09*math.sin(PI*u)*max(0.,(u-.37)/.63)
  g.v[i]=tuple(x*xx+y*(yy*broaden*shoulder)+z*(zz-sag-roll))
 return g

'''+token)
o.write_text(s)
o=a.output/'author.py';s=o.read_text();s=s.replace('shell_grid,upper_individual_leaf_geo,local_anthesis_donor','shell_grid,upper_individual_leaf_geo,juvenile_upper_leaf_geo,local_anthesis_donor');old='UPPER.append(upper_individual_leaf_geo(rho,cfg,j,M).mesh';assert s.count(old)==1;s=s.replace(old,'UPPER.append(juvenile_upper_leaf_geo(rho,cfg,j,M).mesh');o.write_text(s)
o=a.output/'vascular_skin_final.py';s=o.read_text();old='''     r*=d*(.09+.91*smooth((front-live_u)/w))
    else:r*=d'''
new='''     taper=.09+.91*smooth((front-live_u)/w)
     if self.rho and frame<235:
      # Young terminal tissue has a short rounded green woody leader, not
      # a long conical needle. Preserve the actual measured center path,
      # complete welded ring IDs, root flare, collar and adult radial field.
      age=smooth((frame-45)/28)*(1-smooth((frame-180)/55))
      if i==0:
       shortened=min(w,max(.012,front*.30))
       revised=.17+.83*smooth((front-live_u)/shortened)
       taper=taper+(revised-taper)*age
      elif a.kind=='wood' and hasattr(a,'_living_parent_support') and k>1:
       shortened=min(w,max(.012,front*.28))
       revised=.15+.85*smooth((front-live_u)/shortened)
       locality=smooth((live_u-.52)/.25)
       taper=taper+(revised-taper)*age*locality
     r*=d*taper
    else:r*=d'''
assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
