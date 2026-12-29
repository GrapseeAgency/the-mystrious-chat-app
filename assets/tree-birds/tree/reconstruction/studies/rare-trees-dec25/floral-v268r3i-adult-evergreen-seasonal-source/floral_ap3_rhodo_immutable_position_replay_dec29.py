"""Exact in-memory original Skin.positions replay. Each original class
method + full pristine serialized self state + frame is key. Fresh
independent result from own memory, original graph geometry unchanged."""
import pickle,hashlib
from vascular_skin_final import Skin
def install():
 original=Skin.positions;cache={};counts=dict(hits=0,misses=0)
 def positions(self,frame):
  raw=pickle.dumps((self.__dict__,frame),protocol=5);key=hashlib.sha256(raw).digest();rec=cache.get(key)
  if rec is not None:
   assert raw==rec[0];counts['hits']+=1;return pickle.loads(rec[1])
  P=original(self,frame);cache[key]=(raw,pickle.dumps(P,protocol=5));counts['misses']+=1;return P
 Skin.positions=positions
 return counts
