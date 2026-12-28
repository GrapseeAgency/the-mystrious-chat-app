"""Actual original Redbud fruit actor local maturation. The old shared
pod material uses global green weights .82,.72,.52,0 at 400/450/478/522,
but actual different flowering-linked fruits reach full size at different
real original frames. Map the first three existing source artist keys
onto each actual fruit birth/full interval; keep original dry anchor 522,
actual paired fruit geometry/size/host/drop/end and every clock unchanged.
No new pollination, dehiscence, leaf event or unsupported exact cultivar
color; smooth source color trajectory only, no native shader claim.
USDA NRCS describes green-to-brown Eastern Redbud pods.
https://plants.usda.gov/DocumentLibrary/plantguide/pdf/pg_ceca4.pdf
"""
SOURCE_KEYS=((400.,.82),(450.,.72),(478.,.52),(522.,0.))
def keys(record):
 fruit=record['actualOriginalFruit'];birth=float(fruit['birth']);full=float(record['actualOriginalFruitFull']);end=float(fruit['end']);assert birth<full<SOURCE_KEYS[-1][0]<end
 mid=birth+(full-birth)*(SOURCE_KEYS[1][0]-SOURCE_KEYS[0][0])/(SOURCE_KEYS[2][0]-SOURCE_KEYS[0][0]);return ((birth,.82),(mid,.72),(full,.52),(522.,0.),(end,0.))
def value(K,f):
 if f<=K[0][0]:return K[0][1]
 for (a,u),(b,v) in zip(K[:-1],K[1:]):
  if f<=b:
   t=(f-a)/(b-a);w=t*t*(3-2*t);return (1-w)*u+w*v
 return K[-1][1]
