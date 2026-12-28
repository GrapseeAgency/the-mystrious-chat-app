from scipy.spatial.transform import Rotation
import numpy as np,math
def flower_stage(r,day,scale,worldO):
 O=np.array(r['source_ovary']);tips=np.array(r['source_flower_small_petal_tips']);U=unit(np.cross(tips[0]-O,tips[1]-O))
 C=flower(r);f0,f1=r['flower_day_window'];g0=r['samara_growth_day_window'][0]
 if day<f0:return {},{}
 open0=float(smooth((day-f0)/(g0-f0)));active={};detached={}
 for k,(v,f)in C.items():
  role,i=k
  rel=({'petal':117.5+.7*i,'sepal':120+.8*i,'filament':118.5+.5*i,'anther':118.5+.5*i,'style':124+.4*i})[role]
  assert g0<=rel<=f1
  t=min(day,rel);sen=float(smooth((t-g0)/(rel-g0)))
  if role=='anther':base=C['filament',i][0][:8].mean(0);tip=C['filament',i][0][-8:].mean(0)
  else:
   n=8 if role in('filament','style')else 12;base=v[:n].mean(0);tip=v[-n:].mean(0)
  radial=tip-base-U*((tip-base)@U);radial=unit(radial);axis=unit(np.cross(radial,-U))
  bend=math.radians({'petal':12,'sepal':8,'filament':9,'anther':9,'style':4}[role])*sen-math.radians({'petal':36,'sepal':22,'filament':9,'anther':9,'style':3}[role])*(1-open0)
  W=base+Rotation.from_rotvec(axis*bend).apply(v-base);q=worldO+(W-O)*scale
  if day<rel:active[k]=(q,f)
  else:detached[k]=(q,f,rel)
 return active,detached
