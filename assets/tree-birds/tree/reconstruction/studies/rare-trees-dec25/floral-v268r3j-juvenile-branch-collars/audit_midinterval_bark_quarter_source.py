"""Actual calculated CC surface triangles, both quad diagonals, source
shell anchoring and physical relief across juvenile→adult dates."""
import argparse,sys,json,math
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();sys.path.insert(0,str(a.engine))
from plant_graph import graph,unit,cross,sub,norm
from vascular_skin_final import Skin
from physical_bark_flakes import FlakePlan,avg
from native_anatomy import shape_frames
from collections import Counter
def ray(t,o,d):
 q=np.array(t);v=q[0];e1=q[1]-v;e2=q[2]-v;h=np.cross(d,e2);den=e1@h
 if abs(den)<1e-14:return None
 ss=o-v;u=ss@h/den;x=np.cross(ss,e1);vv=x@d/den;tt=e2@x/den
 return float(tt) if u>=-1e-8 and vv>=-1e-8 and u+vv<=1+1e-8 else None
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');skin=Skin(c,axes,slug);plan=FlakePlan(skin,rho);assert plan.flakes
 rows=[];holds=[];edge=Counter()
 for face in plan.shell_faces:
  for x,y in zip(face,face[1:]+face[:1]):edge[tuple(sorted((x,y)))]+=1
 assert all(v==2 for v in edge.values()) and 14*len(plan.flakes)-len(edge)+len(plan.shell_faces)==2*len(plan.flakes)
 # Real native raw source date coordinates and actual linear shape-key
 # interpolation, not independently recomputed nonlinear interim shell.
 frames=[f for f in shape_frames()if f>=225];oldf=None;oldpts=None;oldvs=None;oldr=None
 for f in frames:
  pts0=skin.positions(f);v0,r0=plan.positions(pts0,f);assert len(v0)==14*len(plan.flakes)
  samples=[]
  if oldf is not None:
   def blend(A,B,w):return [tuple((1-w)*x+w*y for x,y in zip(u,v))for u,v in zip(A,B)]
   midf=(oldf+f)/2;ptsmid=blend(oldpts,pts0,.5)
   if f>=230 and f-oldf>=2:
    vsmid,rm=plan.positions(ptsmid,midf)
    for t,p0,p1,vv0,vv1,rr0,rr1 in ((.25,oldpts,ptsmid,oldvs,vsmid,oldr,rm),(.75,ptsmid,pts0,vsmid,v0,rm,r0)):
     rq=[dict(x,age=(x['age']+y['age'])*.5)for x,y in zip(rr0,rr1)]
     samples.append((oldf+(f-oldf)*t,blend(p0,p1,.5),blend(vv0,vv1,.5),rq))
    samples.append((midf,ptsmid,vsmid,rm))
   else:
    rm=[dict(x,age=(x['age']+y['age'])*.5)for x,y in zip(oldr,r0)]
    samples.append((midf,ptsmid,blend(oldvs,v0,.5),rm))
  samples.append((f,pts0,v0,r0));oldf=f;oldpts=pts0;oldvs=v0;oldr=r0
  for f,pts,vs,receipt in samples:
   fp=plan.face_points(pts)
   active=0;inside=[];height=[]
   for k,(row,r) in enumerate(zip(plan.flakes,receipt)):
    if r['age']<.20:continue
    active+=1;P=plan.triangle(pts,fp,row);n=np.array(unit(cross(sub(P[1],P[0]),sub(P[2],P[0]))));face=skin.faces[row['face']];v=row['vertex'];e=tuple(sorted((v,face[(row['corner']-1)%4])));prev=avg([pts[q]for q in e]+[fp[i]for i in plan.edgefaces[e]])
    quads=[(P[0],P[1],P[2]),(P[0],P[2],prev),(P[0],P[1],prev),(P[1],P[2],prev)]
    for j in range(7):
     for diag,tri in enumerate((quads[:2],quads[2:])):
      vals=[]
      for q in (vs[k*14+j],vs[k*14+7+j]):
       ts=[z for x in tri if (z:=ray(x,np.array(q),n)) is not None];vals.append(min(ts,key=abs)if ts else None)
      b,t=vals
      if b is None or t is None or b<-.00003 or t>.00003:holds.append(dict(frame=f,flake=k,axis=row['axis'],diagonal=diag,vertex=j,bottom_signed_depth=b,top_signed_depth=t))
      if b is not None:inside.append(b)
      if t is not None:height.append(-t)
   rows.append(dict(frame=f,actual_active_flakes=active,min_bottom_signed_depth_m=min(inside)if inside else None,min_top_relief_m=min(height)if height else None,max_top_relief_m=max(height)if height else None))
   print(slug,f,'active',active,'holds',len(holds),flush=True)
 results.append(dict(species=slug,actual_flake_count=len(plan.flakes),actual_size_range_m=[min(x['actual_half_size_m']for x in plan.flakes),max(x['actual_half_size_m']for x in plan.flakes)],dates=rows,holds=holds,actual_closed_shell_euler=14*len(plan.flakes)-len(edge)+len(plan.shell_faces)))
a.output.write_text(json.dumps(dict(scope='Pure calculated CC source both triangle diagonals, all mature native shape dates, exact shell midpoint keys and quarter-date linear interpolation, closed shell topology. Actual native subdivision and art pending. Holds retained.',species=results),indent=2,sort_keys=True)+'\n')
