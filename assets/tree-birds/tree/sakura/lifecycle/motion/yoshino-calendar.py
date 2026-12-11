"""Local seasonal model: weather context is explicit, not a global fixed-month clock.
Site-specific observation/thermal calibration precedes deployment. Schedule values
label authored visual stages; no claim that degree-day thresholds are calibrated.
"""
from dataclasses import dataclass
from math import isfinite
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def band(x,a,b):
 if not a<b:raise ValueError('Invalid authored band')
 return smooth((x-a)/(b-a))
@dataclass(frozen=True)
class SeasonalInput:
 chill_complete: bool
 spring_progress: float
 autumn_progress: float
 rain_or_freeze_suppressed: bool=False
 def __post_init__(self):
  if not all(isfinite(x) and 0<=x<=1 for x in (self.spring_progress,self.autumn_progress)):
   raise ValueError('Use calibrated local seasonal progress in [0,1]')
  if self.autumn_progress>0 and self.spring_progress<1:
   raise ValueError('Autumn input follows completed spring/leaf-out')
def state(cal):
 s=cal.spring_progress if cal.chill_complete else 0.
 f=cal.autumn_progress
 # Separate structural growth and season: no year counter drives instant flower births.
 # Cohort curvatures use these stages as continuous weights, not photo switches.
 bud=band(s,.06,.21)*(1.-band(s,.28,.44))
 petal_open=band(s,.19,.42)
 petal_pres=band(s,.16,.27)*(1.-band(s,.56,.69))
 leaf_deploy=band(s,.46,.75)
 leaf_hold=leaf_deploy*(1.-band(f,.66,.90))
 return {'bud_swelling':bud,'petal_opening':petal_open,'attached_petals':petal_pres,
         'leaf_deployment':leaf_deploy,'attached_foliage':leaf_hold,
         'autumn_tint':band(f,.19,.68)*leaf_hold,'fallen_leaves_fraction':band(f,.66,.90)*leaf_deploy,
         'gust_gain':.2 if cal.rain_or_freeze_suppressed else 1.}
def check():
 points=[state(SeasonalInput(True,i/1000,0)) for i in range(1001)]
 assert all(x['attached_petals']==0 and x['leaf_deployment']==0 for x in points[:160])
 assert max((i for i,p in enumerate(points) if p['attached_petals']>.9))<min(i for i,p in enumerate(points) if p['leaf_deployment']>.9)
 assert points[-1]['attached_petals']==0 and points[-1]['attached_foliage']==1
 assert state(SeasonalInput(True,1,1))['attached_foliage']==0
 assert state(SeasonalInput(False,.7,0))['leaf_deployment']==0
 # Verify transition continuity under independently offset holdout samples.
 points=[state(SeasonalInput(True,(i+.393)/1000,0)) for i in range(1000)]
 assert max(abs(p[k]-q[k]) for p,q in zip(points,points[1:]) for k in p)<.023
 return {'scope':'Authored phenology order and continuous weights only; the climate adapter and calibration are deployment prerequisites. No fixed-world dates or geometry proof.'}
if __name__=='__main__':
 import json
 print(json.dumps(check(),indent=2))
