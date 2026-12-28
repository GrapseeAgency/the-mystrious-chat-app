import numpy as np
def phase(r,age,day):
 f0,f1=r['flower_day_window'];g0,g1=r['samara_growth_day_window'];r0,r1=r['samara_release_day_window']
 if age<r['source_birth_year']:return 0.,0.,[False,False]
 ss=float(smooth((day-f0)/(g0-f0)));ff=float(smooth((day-g0)/(g1-g0)))
 rel0=r0+(r1-r0-2)*((r['id']*.6180339887498949)%1);rel1=rel0+2
 if day>rel1:ss*=1-float(smooth((day-rel1)/(r1-rel1)))if rel1<r1 else 0.
 return ss,ff,[g0<day<r for r in[rel0,rel1]]
def attached_pose(D,host,V0,age,day):
 rr,C,j=source[host];oldc=np.array(D['wood_vertices'])[D['axis_records'][host]['mesh_rings'][-1]].mean(0)
 stages={r['id']:phase(r,age,day)for r in rr};stalk=max(x[0]for x in stages.values())
 if stalk<=0:return None
 disk=living_cap_disk(D,V0,host,tri,unit);center,U,rad=disk['center'],disk['axis'],disk['radius'];v,f=j;v=v.copy();Q=v[:50].reshape(5,10,3)
 for k in(0,1):
  c=Q[k].mean(0);factor=rad/.00034+(1-rad/.00034)*float(smooth(k/2));Q[k]=c+(Q[k]-c)*factor
 delta=v-oldc;ax=delta@U;rv=delta-ax[:,None]*U;P=center+stalk*rv+np.where(ax<0,ax,stalk*ax)[:,None]*U
 parts={(-1,'stalk'):(P,f)}
 for r in rr:
  id=r['id'];s,ff,live=stages[id];O=np.array(r['source_ovary']);O1=center+(O-oldc)*stalk
  if s>0:
   w,g=C[id,'ovary'];parts[id,'ovary']=(O1+(w-O)*stalk,g)
  for k in(0,1):
   if live[k]and ff>0:
    w,g=C[id,'mer'+str(k)];parts[id,'mer'+str(k)]=(O1+(w-O)*ff,g)
 return parts
