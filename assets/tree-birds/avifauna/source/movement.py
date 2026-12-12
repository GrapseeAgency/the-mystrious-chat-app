"""Authoring axes: right-handed X across perch, +Y bird forward, +Z surface up.
Output frames are in glTF +Y up, -Z forward; all translations in metres."""
import numpy as np, math, hashlib
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from sculpt import MORPHS,sw
M=np.array([[1.,0,0],[0,0,1.],[0,-1.,0]])
def xyz(v):return M@np.asarray(v)
def q(e):
 a=Rotation.from_euler('xyz',e,degrees=True).as_matrix()
 return Rotation.from_matrix(M@a@M.T).as_quat()
def ex(t,p):return float(np.interp(t,[k for k,v in p],[v for k,v in p]))
def bell(t,ct,width):return math.exp(-((t-ct)/width)**2)
def bump(t,ct,plateau,ramp):
 return sw(ct-plateau/2-ramp,ct-plateau/2,t)*(1-sw(ct+plateau/2,ct+plateau/2+ramp,t))
def blink(t,ct,dur):return bump(t,ct,.018,dur)
CLIPS={'arrive':1.55,'perch_idle':5.6,'depart':1.15}
# Flight cadence, gaze amplitude, inspection pitch, tail compensation and
# beat asymmetry. These are animation choices, not field measurements.
MANNER={
 'ordinary':(11,15,-9,4,.12), 'palila':(9,12,-7,2,.14),
 'iiwi':(13,19,-13,5,.08), 'akiapolaau':(10,12,-16,4,.10),
 'black_robin':(12,22,-14,7,.13), 'hihi':(11,18,-6,12,.12),
 'mauritius_fody':(13,16,-12,5,.10),'gouldian_finch':(12,17,-8,3,.09),
 'araripe_manakin':(10,20,-4,3,.14),'golden_cheeked_warbler':(14,21,5,6,.08),
 'marvelous_spatuletail':(36,22,-3,2,.02)
}
# Approach height, bank and release slope in body lengths/degrees.
# Perch actions act only above the planted toes.
PATHS={
 'ordinary':(.73,9,.78),'gouldian_finch':(.58,-10,.65),
 'iiwi':(.97,14,1.04),'akiapolaau':(.61,-7,.80),
 'hihi':(.86,12,1.03),'mauritius_fody':(.75,-9,.72),
 'black_robin':(.36,6,.47),'palila':(.64,6,.73),
 'araripe_manakin':(.48,-13,.57),'golden_cheeked_warbler':(.87,15,1.12),
 'marvelous_spatuletail':(.40,-7,.78)
}

def frames(b,name):
 altitude,bank,climb=PATHS[b.k]
 hz,scan,dip,flick,asym=MANNER[b.k]
 hum=b.hum; dur=CLIPS[name];rate=(160 if hum else 72) if name!='perch_idle' else 36
 times=np.linspace(0,dur,int(math.ceil(dur*rate))+1)
 seed=int.from_bytes(hashlib.sha256(b.k.encode()).digest()[:4],'big')/4294967296.
 out={'time':times};qs={};ts={};ws=[]
 for n in b.skinNames:
  qs[n]=[];ts[n]=[]
 for secs in times:
  t=secs/dur;opening={};pitch=yaw=bodyz=bodyy=roll=headroll=headpitch=headyaw=tailP=tailZ=tipP=tipZ=tailspread=0.;footreach=0.;root=np.zeros(3);flapR=flapL=wr=freq=0.;swing=0.;leftblink=rightblink=0
  amp=0.; toe=0.;travel=0.; phase=0.; twist=0.;R=np.zeros(3);leftfoot=rightfoot=0.;span=b.s['length']/b.factor # design bill-tip to furthest tail.
  shift=.075*(seed-.5)
  if name=='perch_idle':
   # Two quick, asymmetric gazes with still holds; minute breast/tail/balance motion.
   k1=bump(t,.25+shift,.065,.017);k2=bump(t,.685-shift,.105,.027);k3=bump(t,.81,.02,.029);en=math.sin(t*math.pi)**2
   breath=(.50*math.sin(t*math.pi*8+seed*5)+.15*math.sin(t*math.pi*12-.4))*en
   bodyz=breath*.28; pitch=.38*breath-.32*k2;roll=.55*k1-.24*k2
   # A short inspection, then a held gaze. Neck counters the lean.
   inspect=bump(t,.45+shift,.045,.042)
   rebound=bump(t,.54+shift,.015,.024)
   pitch+=dip*.22*inspect
   headyaw=-scan*k1+.78*scan*k2+3*k3
   headpitch=dip*.78*inspect-1.6*rebound
   headroll=4*inspect
   tailP=-flick*(.42*inspect+rebound)
   tipP=.32*flick*inspect
   headpitch+=-1.8*k1+2.1*k2+1.4*k3-.25*breath;headroll+=2.1*k1-1.65*k2
   tailP+=.95*breath+.9*k1-1.2*k2+1.7*k3;tailZ=.7*k1-1.2*k2;tipP+=.40*breath+.3*k1
   # Different foraging and balance strategies at the same foot contact.
   watch=bump(t,.14,.025,.037)
   stretch=bump(t,.906,.027,.044)
   if b.k=='ordinary':
    pitch-=4*watch;headpitch-=11*watch;headroll+=6*watch
   elif b.k=='gouldian_finch':
    headpitch-=7*watch+9*stretch;tailZ+=5*stretch
   elif b.k=='black_robin':
    pitch-=6*stretch;headroll-=11*stretch;headpitch-=15*stretch
   elif b.k=='mauritius_fody':
    headyaw+=16*stretch;headroll+=9*watch;headpitch-=7*stretch
   elif b.k=='iiwi':
    pitch-=5*stretch;headpitch-=14*stretch;headyaw-=8*stretch
   elif b.k=='akiapolaau':
    probe=bump(t,.89,.008,.019)+bump(t,.943,.01,.018)
    headpitch-=17*probe;pitch-=4*probe;tailP-=4*probe
   elif b.k=='hihi':
    tailP-=15*watch+12*stretch;tipP-=6*watch;tailspread=.23*stretch
   elif b.k=='araripe_manakin':
    headyaw+=16*watch;headroll-=7*watch;pitch+=3*stretch
   elif b.k=='golden_cheeked_warbler':
    headpitch+=14*watch+9*stretch;headroll+=11*watch;headyaw-=13*stretch
   elif b.k=='palila':
    headyaw+=9*watch;headpitch-=6*stretch;tailP-=3*watch
   elif hum:
    headyaw-=18*watch;tipZ=8*math.sin(t*math.tau*3)*en;tipP=5*math.sin(t*math.tau*4)*en
   leftblink=blink(secs,dur*(.32+shift),.053)+blink(secs,dur*(.83-shift),.050)
   rightblink=blink(secs,dur*(.32+shift)+.012,.048)+blink(secs,dur*(.83-shift)+.008,.047)
  elif name=='arrive':
   contact=.68 if not hum else .73
   # Last free-flight toe extension precedes touchdown; root stops at contact. Body may still compress.
   u=1-sw(.0,contact,t); y=-2.85*span*(1-t/contact)**1.42 if t<contact else 0.
   z=(altitude*span*max(0,1-t/contact)**1.55 + .18*span*bell(t,.40,.13)*u) if not hum else (altitude*span*u+.032*span*math.sin(t*19)*u)
   x=span*(bank*.026*math.sin(t*5+.55)+shift)*u
   if hum:
    # Brake to a suspended hold before the short vertical drop.
    y=-span*(2.58*(1-sw(0,.39,t))+.27*(1-sw(.53,contact,t)))
    z=span*(.19*(1-sw(.52,contact,t))+.21*u+.013*math.sin(44*t)*u)
   root=np.array([x,y,z])
   active=1-sw(contact+.025,contact+.185,t);open_=active*(.96 if hum else 1.)
   settle=bell(t,contact+.055,.042)*sw(contact-.01,contact+.03,t)
   pitch=(-18 if hum else -23)*u + (13 if not hum else 4)*bell(t,contact-.09,.14)-7.7*settle
   bodyz=-3.3*settle+(.85*bell(t,contact+.14,.026))
   headpitch=-.40*pitch+2.4*settle;headyaw=signbias(seed)*6.5*u;roll=bank*u*math.sin(t*6+.5)+settle;yaw=-bank*u*.68
   tailspread=.94*bell(t,contact-.065,.14);tailP=9*u+12*bell(t,contact-.08,.15)-4*settle;tipP=-.18*tailP
   toe=sw(.03,.31,t)*(1-sw(contact-.007,contact+.083,t));footreach=(1-sw(contact-.23,contact-.072,t))
   amp=active;phase=math.tau*hz*secs*(.90+.09*t)+seed
   opening={s:np.clip(open_*(.97 if hum else .83+.15*math.sin(phase-(.09 if s=='R' else 0))),0,1) for s in ('L','R')}
   leftblink=blink(secs,dur*(contact+.16),.046);rightblink=blink(secs,dur*(contact+.16)+.01,.042)
  else:
   liftoff=.27 if not hum else .255
   crouch=bump(t,.16,.018,.079);launch=sw(liftoff,1,t)
   flight=max(0,t-liftoff)/(1-liftoff); y=span*(2.85*flight**1.06);z=span*(climb*flight+.12*math.sin(flight*math.pi));x=span*(signbias(seed)*.34*flight**1.5)
   root=np.array([x,y,z]);pitch=-10*crouch-18*sw(liftoff-.095,liftoff+.1,t)-5.3*flight
   bodyz=-3.5*crouch+2.4*bell(t,liftoff,.041)*sw(.15,.22,t);bodyy=2*crouch;roll=-bank*flight;yaw=bank*.7*flight
   headpitch=-.38*pitch;headyaw=signbias(seed)*2.2*sw(.04,.17,t);tailP=-7.*crouch+9.5*sw(.23,.45,t);tipP=-.24*tailP
   tailspread=.41*bell(t,liftoff+.025,.11);toe=sw(liftoff-.027,liftoff+.067,t);footreach=sw(liftoff+.028,liftoff+.18,t)
   active=sw(liftoff-.12,liftoff+.025,t);phase=(t-liftoff)*dur*hz*math.tau+.76*math.pi
   amp=active;opening={s:np.clip(active*((.98 if hum else .83)+(.018 if hum else .14)*math.sin(phase-(.09 if s=='R' else 0))),0,1) for s in ('L','R')}
  angs={n:np.zeros(3) for n in b.skinNames};deltas={n:np.zeros(3) for n in b.skinNames}
  deltas['Mount']=root;deltas['Torso']=np.array([0,bodyy,bodyz]);angs['Torso']=[pitch,roll,yaw];angs['Head']=[headpitch,headroll,headyaw];angs['Tail']=[tailP,0,tailZ];angs['TailTip']=[tipP,0,tipZ]
  for sign,sd in [(1,'L'),(-1,'R')]:
   # Shorter recovery with a flexed wrist, longer loaded downstroke.
   pp=phase-(.10 if sd=='R' else 0)
   pp+=asym*math.sin(2*pp)
   w=math.sin(pp);v=math.cos(pp);lag=math.sin(pp-.53)
   if not hum and amp:
    opening[sd]=active*(.99-.29*max(v,0)**2)
    # Steer with differential wing extension through the bank.
    opening[sd]*=1-min(.12,max(0,sign*roll*.009))
    root[2]+=span*.004*amp*math.cos(pp)*(sw(0,.12,.68-t) if name=='arrive' else sw(0,.12,t-.27))
   if hum:
    # Distinct hummer: shallow heave, wide horizontal sweep and pronation on reversal.
    angs['Wing.'+sd]=[amp*20*v,-sign*amp*(9+16*w),sign*amp*(43*w)]
    angs['Wrist.'+sd]=[amp*13*math.sin(pp+.41),sign*amp*6*lag,-sign*amp*7*v]
   else:
    angs['Wing.'+sd]=[amp*(7*v+3),-sign*amp*(14+53*w),sign*amp*(-6*v+3)]
    angs['Wrist.'+sd]=[amp*(6*math.cos(pp-.28)),sign*amp*(16*lag-3),sign*amp*(5+10*v)]
   deltas['Foot.'+sd]=np.array([0,-5.1*footreach,8.4*footreach])
   angs['Foot.'+sd]=[-43*footreach,0,sign*3.4*footreach]
  row=[opening.get('L',0),opening.get('R',0),toe,min(1,toe*(.997+.003*math.cos(t*4))),min(1,leftblink),min(1,rightblink),tailspread,0.,0.,0.]
  ws.append(row)
  for n in b.skinNames:
   rot=q(angs[n]); ps=b.posj[n]-(b.posj[b.parents[n]] if b.parents[n] else np.zeros(3)); trans=xyz((ps+deltas[n])*b.factor)
   if qs[n] and np.dot(qs[n][-1],rot)<0:rot=-rot
   qs[n].append(rot);ts[n].append(trans)
 out['rot']={n:np.array(a) for n,a in qs.items()};out['trans']={n:np.array(a) for n,a in ts.items()};out['weights']=np.asarray(ws);return out
def signbias(seed):return 1 if seed>=.5 else -1

