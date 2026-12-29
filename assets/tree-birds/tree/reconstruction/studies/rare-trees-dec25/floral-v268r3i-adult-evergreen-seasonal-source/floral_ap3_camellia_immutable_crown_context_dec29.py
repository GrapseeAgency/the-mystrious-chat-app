"""Replay exact common f188 living crown context once. Fresh independent
geometry, axis, site, material dictionary copies; donor module/rotation
are pure source functions and shared read-only references. All existing
source hashes reverified by downstream composition."""
import copy,functools,sys
import floral_ap3_camellia_parent10_five_legacy_crown_dec29 as parent10
def install():
 original=parent10.context
 @functools.lru_cache(maxsize=1)
 def pristine():return original()
 def context():
  cfg,axes,sites,skin,M,org,rotation,W,F,prior=pristine()
  cfg,axes,sites,skin,M=copy.deepcopy((cfg,axes,sites,skin,M))
  return cfg,axes,sites,skin,M,org,rotation,W.copy(),list(F),copy.deepcopy(prior)
 context.cache_info=pristine.cache_info
 patched=[]
 for name,m in tuple(sys.modules.items()):
  if name.startswith('floral_ap3_') and m is not None and getattr(m,'context',None) is original:setattr(m,'context',context);patched.append(name)
 assert len(patched)>=3
 return context,patched
