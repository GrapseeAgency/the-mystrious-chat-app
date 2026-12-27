"""Distinct natural pliable distal lobe clearance in actual crowded truss.
Preserves actual basal flower positions, pouches and source lifecycle clocks."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
o=a.output/'organs.py';s=o.read_text();token='def rho_truss(cfg,variant,M):';assert s.count(token)==1
s=s.replace(token,'''def rho_crowded_truss_lobe_flex(g):
 # Real neighboring flower axes and bases define natural available distal
 # tissue space. Crowded fleshy lobes yield inward along their local radial
 # direction, never clip/delete geometry or move root seats, nectary pouches
 # or any reproductive structures. Maximum local yield is 35% of radius.
 # Both actual wall vertices move together; thickness and smooth fold retain.
 metas=g.rho_bell_bases;assert len(metas)==19
 for i,(first,origin,direction,scale,roll) in enumerate(metas):
  O=V(origin);Z=V(direction).normalized();spaces=[]
  for j,(_,po,dj,_,_) in enumerate(metas):
   if i==j:continue
   D=V(dj).normalized()
   if Z.dot(D)<.48:continue
   N=(D-Z).normalized();mid=(O+V(po))*.5
   spaces.append((N,mid))
  for k in range(0,800,2):
   ix=first+k;t=g.rho_bell_uv[ix][0]
   weight=smooth_cam((t-.20)/.47)
   if weight<=0.:continue
   A=V(g.v[ix]);B=V(g.v[ix+1]);q=(A+B)*.5;axial=Z*(q-O).dot(Z);center=O+axial
   rad=q-center;r=rad.length
   if r<1e-9:continue
   unit=rad/r;bound=r
   for N,mid in spaces:
    dot=unit.dot(N)
    if dot>.06:
     allowed=((mid-center).dot(N)-.00025)/dot
     bound=min(bound,allowed)
   move=max(0.,min(r*.35,r-bound))*weight
   if move<=1e-10:continue
   delta=unit*move
   F=V(g.folded_v[ix]);G=V(g.folded_v[ix+1]);fc=(F+G)*.5
   fr=(fc-O-Z*(fc-O).dot(Z)).length
   folded_delta=delta*(fr/r)
   for v in (ix,ix+1):
    g.v[v]=tuple(V(g.v[v])-delta);g.folded_v[v]=tuple(V(g.folded_v[v])-folded_delta)
    t,a,X,Y,axis,origin,scale,roll=g.rho_bell_frames[v];point=V(g.v[v])-V(origin)
    g.rho_bell_metres[v]=(point.dot(V(X)),point.dot(V(Y)),point.dot(V(axis)))

'''+token)
needle='''  rose_bell(g,base,direction,rng,M,rng.uniform(.88,1.10),rng.random()*TAU)
 return g'''
assert s.count(needle)==1;s=s.replace(needle,'''  rose_bell(g,base,direction,rng,M,rng.uniform(.88,1.10),rng.random()*TAU)
 rho_crowded_truss_lobe_flex(g)
 return g''');o.write_text(s)
