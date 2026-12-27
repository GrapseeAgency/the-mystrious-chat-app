"""Additive metric Camellia art source; no native author invocation."""
import argparse, pathlib, shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
assert not a.output.exists()
shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
o=a.output/'organs.py';s=o.read_text()
old='''  profile=(math.sin(PI*u)**(.78 if rho else .66))*(.83+.34*u if rho else 1.03-.10*u)
  half=W*.5*max(.009,profile)
  if not rho:
   margin_amp=.0008*math.sin(PI*u)**.4*(1 if i%2==0 else -.86)
   half=max(.0002,half+margin_amp*abs(v)**5)
  else:
   half*=1+.017*math.sin(u*TAU*2+phase)*abs(v)**3'''
new='''  if rho:
   profile=(math.sin(PI*u)**.78)*(.83+.34*u)
   half=W*.5*max(.009,profile)
   half*=1+.017*math.sin(u*TAU*2+phase)*abs(v)**3
  else:
   # Broad cuneate lower shoulder, elliptic body and short blunt acumen.
   # Fine, uneven rounded denticulation is a physical edge, not a texture.
   profile=_cam_leaf_profile(u)
   half=W*.5*max(.009,profile)
   side=1 if v>=0 else -1
   margin_amp=.00041*math.sin(PI*u)**.8*(1 if i%2==0 else -.60)
   margin_amp*=.84+.16*math.sin(phase+u*19+side*.8)
   half=max(.00016,half*(1+side*.025*math.sin(PI*u)*math.sin(phase+u*5))+margin_amp*abs(v)**5)'''
assert s.count(old)==1;s=s.replace(old,new)
insert='''def _cam_leaf_profile(u):
 # Monotonic cubic interpolation with slope limiting, no outline oscillation.
 knots=((0,.009),(.08,.28),(.18,.60),(.32,.88),(.46,1.),(.58,.97),(.72,.80),(.84,.55),(.91,.31),(.97,.08),(1.,.009))
 d=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(knots,knots[1:])]
 m=[d[0]]+[0. if x*y<=0 else 2*x*y/(x+y) for x,y in zip(d,d[1:])]+[d[-1]]
 for i,((x,y),(xx,yy)) in enumerate(zip(knots,knots[1:])):
  if u<=xx:
   h=xx-x;t=(u-x)/h
   return (2*t**3-3*t*t+1)*y+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*yy+(t**3-t*t)*h*m[i+1]
 return knots[-1][1]

'''
s=s.replace('def leaf(g,rho,',insert+'def leaf(g,rho,',1)
old='''  # Camellia globose flower bud with imbricate, brown-tipped green scales.
  ellipsoid(g,(0,0,.013),(.011,.011,.013),M["bud_cam"],18,8)
  for k in range(9):
   a=TAU*k/9
   def sep(u,v,i):
    r=.003+.008*math.sin(PI*u)**.7
    w=max(.000045,.0046*math.sin(PI*u))
    return(r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),.0008+.022*u)
   shell_grid(g,sep,8,5,M["bud_cam"],M["sepal"],.0004,lambda p:V(p))'''
new='''  # Actual imbricate perules wrap a globose/ovoid bud on its curved surface.
  # Every short, rounded protective scale is independently closed in thickness.
  H=rng.uniform(.0195,.0230);rx=rng.uniform(.0097,.0113);ry=rx*rng.uniform(.95,1.04)
  c=.001+H*.5
  ellipsoid(g,(0,0,c),(rx,ry,H*.5),M["bud_cam"],24,14)
  g.cam_bud_body_shape=(rx,ry,H,c,len(g.v))
  g.cam_bud_scale_groups=[]
  phase=rng.uniform(0,TAU)
  for tier,(N,lo,hi,offset) in enumerate(((5,.018,.47,.00072),(6,.24,.76,.00051),(5,.51,.972,.00036))):
   mt=M["cam_bud_outer_scale"] if tier==0 else M["cam_bud_inner_scale"]
   for k in range(N):
    a=phase+TAU*(k+.45*tier)/N+rng.uniform(-.035,.035)
    stop=hi+rng.uniform(-.012,.012);start=lo+rng.uniform(-.009,.009)
    first=len(g.v);up=[];dn=[]
    for i in range(9):
     u=i/8
     # Width narrows to a rounded (not needle-pointed) free tip.
     width=.10+.48*math.sin(PI*u)**.64+.08*(1-u)
     zr=start+(stop-start)*u
     A=2*zr-1;R=math.sqrt(1-A*A)
     U=[];D=[]
     for j in range(7):
      v=j/3-1;theta=a+v*width
      # Rounded tip margin: the shoulder terminates below the central apex.
      zz=zr-.020*(abs(v)**2)*math.sin(PI*u/2)**5
      A=2*zz-1;R=math.sqrt(1-A*A)
      q=(rx*R*math.cos(theta),ry*R*math.sin(theta),c+(zz-.5)*H)
      n=V((q[0]/rx**2,q[1]/ry**2,(q[2]-c)/(H*.5)**2)).normalized()
      seat=min(1.,u/.25);seat=seat*seat*(3-2*seat)
      lip=-.00034+(offset+.00034)*seat+.00017*u**4*(1-.4*abs(v))
      U.append(g.vertex(V(q)+n*(lip+.00009)))
      D.append(g.vertex(V(q)+n*(lip-.00009)))
     up.append(U);dn.append(D)
    for i in range(8):
     for j in range(6):
      g.quad(up[i][j],up[i][j+1],up[i+1][j+1],up[i+1][j],mt)
      g.quad(dn[i][j],dn[i+1][j],dn[i+1][j+1],dn[i][j+1],M["cam_bud_inner_scale"])
     g.quad(up[i][0],up[i+1][0],dn[i+1][0],dn[i][0],mt)
     g.quad(up[i+1][-1],up[i][-1],dn[i][-1],dn[i+1][-1],mt)
    for j in range(6):
     g.quad(up[0][j+1],up[0][j],dn[0][j],dn[0][j+1],mt)
     g.quad(up[-1][j],up[-1][j+1],dn[-1][j+1],dn[-1][j],M["cam_bud_scale_edge"])
    g.cam_bud_scale_groups.append((tier,first,len(g.v),start,stop))'''
assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
o=a.output/'author.py';s=o.read_text();token='stage("materials_ready",materials=len(materials))';assert s.count(token)==1
s=s.replace(token,'''if not rho:
 material("cam_bud_outer_scale","756a47",.68,.25,noise=(21,"514937","89905a"),bump=(85,.11,.00008),metric_colour=True)
 material("cam_bud_inner_scale","8b965a",.63,.27,noise=(24,"67723f","a5ad73"),bump=(95,.10,.00006),metric_colour=True)
 material("cam_bud_scale_edge","786045",.70,.23)
'''+token);o.write_text(s)
