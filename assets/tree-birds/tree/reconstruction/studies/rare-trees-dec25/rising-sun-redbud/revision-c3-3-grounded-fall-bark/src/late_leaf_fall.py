"""Height-aware late developmental abscission; preserve actual source fixed seats."""
import math
import numpy as np
from cambial_wood import settled_release_anchor,ground_grade
TARGET_GROUPS=('young heart','age-fill leaf','leader juvenile leaf')
def correction(slug,row,anchor):
 if slug!='rising-sun-redbud' or not 235.<=row['drop']<=282.:return None
 x,y,z=np.asarray(anchor,float);h=max(.025,z-ground_grade(slug,float(x),float(y)))
 # Editorial-frame descent time, based on actual release-to-soil distance,
 # not all small and tall leaves falling for the same fixed 21 frames.
 # Retain flutter phase / direction / genuine full-size lamina.
 duration=min(float(row['fall']),max(5.,4.4+5.2*math.sqrt(h)+1.1*math.sin(row['flutter'])))
 dx,dy,dz=row['drift'];factor=min(2.45,.80+.55*math.sqrt(h)+.12*h)
 return {'fall':duration,'drift':(dx*factor,dy*factor,dz),'actualReleaseHeightAboveGradeM':h,'driftMultiplier':factor}
def apply_height_aware_fall(slug,rows,point_decks,dates):
 notes=[]
 for key in TARGET_GROUPS:
  for i,row in enumerate(rows.get(key,())):
   if not 235.<=row['drop']<=282.:continue
   anchor=settled_release_anchor([p[i] for p in point_decks[key]],dates,row['drop'])
   result=correction(slug,row,anchor)
   if result is None:continue
   old_fall=row['fall'];old_drift=row['drift']
   row['fall']=result['fall'];row['drift']=result['drift']
   notes.append({'group':key,'station':i,'oldFall':old_fall,'newFall':row['fall'],'oldDrift':old_drift,'newDrift':row['drift'],'heightM':result['actualReleaseHeightAboveGradeM'],'driftMultiplier':result['driftMultiplier']})
 return notes
