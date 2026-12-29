"""Exact replay acceleration: retain one pristine graph by original slug,
return independent deep copies to each prior source caller. No graph
geometry/identity/clocks changed; every prior world+face hash is checked
by composition. Scope limited to already imported source modules."""
import sys,copy,functools
import plant_graph
def install():
 original=plant_graph.graph
 @functools.lru_cache(maxsize=None)
 def pristine(*a,**kw):return original(*a,**kw)
 def graph(*a,**kw):return copy.deepcopy(pristine(*a,**kw))
 graph.cache_info=pristine.cache_info
 patched=[]
 # Imported aliases used by all exact source functions point to the
 # same original graph function. Replace strictly those identical refs.
 for name,m in tuple(sys.modules.items()):
  if m is None:continue
  if name=='plant_graph' or name.startswith('floral_ap3_'):
   if getattr(m,'graph',None) is original:setattr(m,'graph',graph);patched.append(name)
 assert len(patched)>3
 return graph,patched
