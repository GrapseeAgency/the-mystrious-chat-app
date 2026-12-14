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

cameras.update(corymb='Yoshino | one corymb',face='Yoshino | last white petals',rim='Yoshino | after the corolla',air='Yoshino | one petal in the breeze')
def listings(mode,measurements=None):
 if mode=='trial':return packet('face',[1382,1392,1394,1396],336,252,3)
 if mode=='portrait':return packet('profile',[489,1382,1528,1702],390,844,5)
 if mode=='wall':return packet('wall',[22,442,1072,1382,1522,1702],500,600,5)
 if mode=='branch':return packet('tip',[1327,1391,1403,1456,1522,1567,1623,1702],544,408,6)
 if mode in ('before','macro','movie'):
  if not measurements:measurements=read()
  return floral(mode,measurements)
 raise KeyError(mode)
def read():
 return json.loads((Path(__file__).resolve().parent.parent/'Proof/Readback.json').read_text())

def floral(mode,measurements):
 assert measurements['release_order']['450/1']['spring']==[5,1,3,4,2]
 assert measurements['release_order']['450/1']['returning']==[3,4,2,5,1]
 if mode=='before':
  return detail('face',1382,1394.1,1397.5,1406)+detail('rim',1395.75)+detail('corymb',1409)
 if mode=='macro':
  return (detail('face',1362,1374,1382,1392,1393.35,1394.1,1395.25,1396.5,1397.5,1406,1623,1634.4,1637.8)+
          detail('rim',1382,1395.75,1397.5)+packet('corymb',[1358,1456,1522,1567,1623],544,408,6)+detail('corymb',1391,1397.5,1409,1414)+
          detail('air',1393.2,1393.55,1394.1,1396,1401,1411,1417,1419.3))
 assert mode=='movie'
 # The camera is aimed at the flower in the first take and at the first
 # departing petal in the second. Every exposure is native Blender time.
 def steps(a,b,n):
  return [round(a+x*(b-a)/(n-1),5) for x in range(n)]
 return (packet('face',steps(1359,1386,10)+[1389,1391,1392]+steps(1393,1397.55,25)+[1398.5,1400,1401,1403,1406],448,336,5)+
         packet('air',steps(1393.1151,1394.08,10)+steps(1394.3,1396.45,7)+steps(1397,1417,22)+[1417.8,1418.4,1418.9,1419.12,1419.6,1420.2],448,336,5))
