"""Native static and time-sampled framing. The timeline is the tree’s own."""
from pathlib import Path
import json
cameras={
 'seam':'a year boundary', 'winter':'winter terminal', 'scar':'where a leaf was',
 'cup':'one cup','side':'from below','heart':'anthers','whorl':'crossing',
 'stalk':'a petiole parts','fork':'stem and gland','trace':'trace below a petiole',
 'fibre':'the underside','honey':'nectary on the blade','fan':'third leaf from the fork',
 'rest':'settling on grass','floor':'under the autumn crown','tip':'two summers',
 'wall':'at the garden wall','leader':'growing leader'}
cameras={k:'Yoshino | '+v for k,v in cameras.items()}
cameras['profile']='Profile | 390 × 844'
def frame_tag(frame):
 return '%04d'%int(frame) if int(frame)==frame else ('%.5f'%frame).rstrip('0')
def still_name(kind,frame):
 return f'{kind}-{frame_tag(frame)}.png'
def packet(kind,series,w,h,n):return [(kind,f,w,h,n)for f in series]
def detail(kind,*series):return packet(kind,series,704,528,8)

def listings(mode,measurements=None):
 if mode=='trial':
  return [(a,f,344,258,3)for a,f in [
   ('stalk',1456),('honey',1456),('fibre',1456),('stalk',1528),('trace',1567)]]
 if mode=='portrait':return packet('profile',[489,1382,1528,1702],390,844,5)
 if mode=='before':return detail('stalk',1456,1528)+detail('honey',1456)+detail('trace',1567)
 if mode=='wall':return packet('wall',[22,442,1072,1382,1522,1702],500,600,5)
 if mode=='branch':return packet('tip',[1327,1391,1403,1456,1522,1567,1623,1702],544,408,6)
 if mode=='macro':
  phases=measurements['pivot_frames']
  return (detail('stalk',1456,1508,1528,phases[2],phases[4],phases[6],1533,1567)
      +detail('trace',1528,1533,1567,1623)
      +detail('honey',1456,1522)+detail('fibre',1456,1522)
      +packet('rest',[1541,1542],640,480,7))
 if mode=='movie':
  p=measurements['pivot_frames']
  # Briefly slow the first millimetres of motion. Always render the real native
  # timeline, never transform or interpolate a 2-D source.
  times=[1456,1464,1472,1480,1488,1494,1499,1502,*range(1504,1520,2),
     1520,1521,1522,1523,1524,1525,1525.7,1526.3,1526.9,
     1527.35,1527.65,1527.9,1528.1,1528.24,1528.36,1528.425,1528.45]
  for a,b in zip(p,p[1:]):
   times.extend([a,round(a+(b-a)/3,6),round(a+2*(b-a)/3,6)])
  times.append(p[-1])
  t=p[-1]
  times.extend(round(t+(1533-t)*i/7.,5) for i in range(1,8))
  times.extend([1534,1536,1539,1543,1548,1553,1559,1567])
  assert len(set(times))==len(times) and times==sorted(times)
  return packet('stalk',times,448,336,4)
 raise KeyError(mode)
def read():
 return json.loads((Path(__file__).resolve().parent.parent/'Proof/Readback.json').read_text())
