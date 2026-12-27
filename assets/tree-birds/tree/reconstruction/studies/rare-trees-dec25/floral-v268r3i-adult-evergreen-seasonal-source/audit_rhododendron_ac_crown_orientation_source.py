"""Actual original Rhodo leaf frames and rigid source branch roll audit.
No native, no Skin/date evaluations, no rendering."""
import argparse,hashlib,importlib.util,json,math,pathlib,re,sys,types,collections
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:h(p)for p in sorted(a.base.glob('*.py'))};new={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [k for k in old if old[k]!=new[k]]==['author.py','organs.py'];assert set(new)-set(old)=={'rhododendron_crown_orientation.py'}
# Removing only new frame metadata yields literally identical prior generator.
s=(a.candidate/'organs.py').read_text()
s=s.replace('self.rho_mature_leaf_frames={};','').replace('  g.rho_mature_leaf_frames[first_leaf_vertex]=(tuple(x),tuple(y),tuple(z),L,W,tuple(base))\n','').replace(' for i,(x,y,z,L,W,base) in source.rho_mature_leaf_frames.items():\n  o=fn(V((0,0,0)))\n  target.rho_mature_leaf_frames[off+i]=(tuple(fn(V(x))-o),tuple(fn(V(y))-o),tuple(fn(V(z))-o),L,W,tuple(fn(V(base))))\n','')
assert s==(a.base/'organs.py').read_text()
spec=importlib.util.spec_from_file_location('stub',a.stub);stub=importlib.util.module_from_spec(spec);spec.loader.exec_module(stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from organs import adult_annual_foliage_geo
from rhododendron_crown_orientation import rho_cluster_signature,rho_crown_roll,rho_crown_score,align_z,local_roll
from animation_plan import seasonal_renewal_site
cfg,axes,sites=graph('rhododendron-arboreum')
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
sig=[];max_frame_error=0.;samples=0;subordinate=0
for v in range(8):
 g,L=adult_annual_foliage_geo(True,cfg,v,M);sig.append(rho_cluster_signature(g))
 keys=list(g.rho_mature_leaf_frames)
 assert len(keys)==g.leaf_count
 subordinate+=len(keys)-len(g.leaf_pivots)
 for lo,(X,Y,Z,ll,w,base) in g.rho_mature_leaf_frames.items():
  # all actual local geometry points reconstruct from stored per-leaf metric fields
  for k in (lo,lo+17,lo+41,lo+90,lo+130):
   q=g.rho_mature_leaf_metres[k];r=tuple(base[j]+q[0]*X[j]+q[1]*Y[j]+q[2]*Z[j]for j in range(3))
   max_frame_error=max(max_frame_error,math.dist(r,g.v[k]));samples+=1
 assert all(math.hypot(x[2][0],x[2][1])<1.e-12 for x in g.leaf_pivots)
assert max_frame_error<1.e-12
before=[];after=[];rows=[];leaves=0;renewal=0;counts=collections.Counter();ax=set()
for i,s in enumerate(sites):
 g=sig[s['variant']];a0=rho_crown_roll(s,g)
 if s.get('interim')or s.get('juvenile')or s.get('individual_upper')or s.get('flower'):
  assert a0==0;counts['protected']+=1;continue
 b=rho_crown_score(g,s,0.);c=rho_crown_score(g,s,a0);before.append(b);after.append(c)
 assert abs(a0)<=.78 and c>=b-1.e-12
 if not a0:continue
 counts['rolled']+=1;ax.add(s['axis']);leaves+=len(g);renewal+=bool(seasonal_renewal_site(s,True));rows.append([i,s['axis'],s['variant'],a0,b,c])
 assert c-b>=.004-1.e-12
assert counts['rolled']>50
r={'source_only':True,'native_or_optical_acceptance':False,'source_sha256':new,'prior_generator_exact_after_metadata_removal':True,'actual_leaf_frame_samples':samples,'actual_frame_max_reconstruction_error_m':max_frame_error,'actual_variant_leaf_counts':[len(x)for x in sig],'actual_subordinate_leaf_frames':subordinate,'actual_source_sites':len(sites),'actual_eligible_mature_nonflower_sites':len(before),'protected_original_sites':counts['protected'],'actual_rolled_sites':counts['rolled'],'actual_rolled_leaf_blades':leaves,'actual_rolled_renewal_sites':renewal,'actual_rolled_source_axes':len(ax),'mean_modeled_crown_score_before':sum(before)/len(before),'mean_modeled_crown_score_after':sum(after)/len(after),'minimum_rolled_score_gain':min(r[-1]-r[-2]for r in rows),'max_abs_roll_radians':max(abs(r[3])for r in rows),'rows':rows}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k not in ('rows','source_sha256')})
