"""Original Skin constructor replay from full exact serialized constructor
inputs. In-memory pristine self state, fresh deserialized independent
copy for every invocation. No reduced geometry or modified predicates.
Downstream exact original source world/face hashes still mandatory."""
import pickle,hashlib
from vascular_skin_final import Skin
def install():
 original=Skin.__init__;cache={};counts={'hits':0,'misses':0}
 def init(self,*a,**kw):
  data=pickle.dumps((a,kw),protocol=5);key=hashlib.sha256(data).digest()
  rec=cache.get(key)
  if rec is not None:
   assert rec[0]==data
   self.__dict__.update(pickle.loads(rec[1]));counts['hits']+=1
  else:
   original(self,*a,**kw);cache[key]=(data,pickle.dumps(self.__dict__,protocol=5));counts['misses']+=1
 Skin.__init__=init
 return counts
