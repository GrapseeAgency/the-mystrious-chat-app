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

cameras.update(swell='Yoshino | from a single bud',echo='Yoshino | the other side of the shoot',
                arch='Yoshino | length of a new branch',pan='Yoshino | out into the light',
                early='Yoshino | the early lateral',late='Yoshino | a higher fork',
                face='Yoshino | last white petals',corymb='Yoshino | one corymb')
# One camera from first flush through two mature springs. Sample successive
# summers while the scaffolds grow; take shorter steps around bloom and fall.
garden_dates=[
 1,6,11,17,22,49,64,81,113,127,224,337,442,489,510,547,652,757,862,967,1072,1177,1282,
 1291,1298,1304,1327,1358,1362,1368,1373,1378,1382,1388,1393,1397,1403,1409,
 1415,1428,1441,1456,1482,1498,1507,1514,1519,1522,1528,1533,1545,1567,1607,
 1613,1618,1623,1629,1634,1640,1646,1655,1684,1702]
cameras['angle-echo']=cameras['echo']
cameras['angle-late']=cameras['late']
def listings(mode,measurements=None):
 if mode=='angles':
  return detail('angle-echo',173,204,208,234)+detail('angle-late',643,653,655,732)
 if mode=='garden':
  cached={f for k,f,*_ in listings('wall')}
  return packet('wall',[t for t in garden_dates if t not in cached],500,600,5)
 if mode=='trial':
  return [(k,f,328,246,3)for k,f in [('swell',173),('swell',203),('swell',219),('echo',203),('pan',216),('early',116)]]
 if mode=='portrait':return packet('profile',[113,234,489,1382,1528,1702],390,844,5)
 if mode=='wall':return packet('wall',[22,224,442,736,1072,1382,1522,1702],500,600,5)
 if mode=='branch':return packet('tip',[1327,1391,1456,1522,1567,1623],544,408,6)+packet('face',[1393.35,1397.5],544,408,6)
 if mode=='before':return detail('swell',173,203,207,234,391)+detail('echo',204)
 if mode=='macro':
  return (detail('swell',87,173,193,199,201.5,203,204,205,207,211,219,234,307,391,454)+
          detail('echo',173,204,208,234)+
          detail('early',70,113,117,122)+detail('late',643,653,655,732)+
          detail('arch',80,173,207,219,234,278,307,338,391,448)+
          detail('pan',193,207,216,228,334))
 assert mode=='movie'
 # Native frames at selected fractions of nursery time. The camera pulls
 # back with the growing branch rather than replacing it with a larger one.
 def steps(a,b,n):
  return [round(a+x*(b-a)/(n-1),5) for x in range(n)]
 return packet('pan', [168,173,178,182,185]+steps(187,199,10)+steps(199.4,206,26)+steps(206.38,211.42,14)+steps(211.93,225,21)+[227,229,232,234,240,244,251,258,265,278,284,291,299,307],448,336,6)
