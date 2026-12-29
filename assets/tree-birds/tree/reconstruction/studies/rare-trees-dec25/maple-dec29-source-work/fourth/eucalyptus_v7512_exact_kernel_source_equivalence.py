"""Same real seven source sheets, exact existing V702 kernel comparison.
No native launch or native source read. Independently verifies equality of
closest positions/normals/indices and self count on every original chart.
"""
import argparse,ast,hashlib,json,sys,time
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def main(one,six,out):
 root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));from eucalyptus_actual_exact_spatial_kernel_v7512 import closest_spatial,selfcontacts_spatial
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();ns={'__file__':str(p)};exec(compile(s[:s.index('for id in chosen:')],str(p),'exec'),ns);p=R/'audit_v702_current_actual_three_lip_signed_self.py';t=ast.parse(p.read_text());m=ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name in {'closest','selfcontacts'}],type_ignores=[]);exec(compile(m,str(p),'exec'),ns)
 a=one.read_bytes();b=six.read_bytes();assert H(a)=='08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f'and H(b)=='020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989';rows=json.loads(a)+json.loads(b);B=ns['B'];bole=ns['bole'];tri=ns['triang'];report=[];oldtime=newtime=0.
 for r in rows:
  v=np.asarray(r['actual_vertices'],'f8');f=[tuple(k)for k in r['faces']];T=tri(f,0);t=time.monotonic();old=ns['selfcontacts'](v,T,np.ones(len(v),bool));oldtime+=time.monotonic()-t;t=time.monotonic();new=selfcontacts_spatial(v,T,np.ones(len(v),bool),ns['sat']);newtime+=time.monotonic()-t;assert old==new;x=dict(id=r['id'],selfcontact_count=old,closest=[])
  for d in (0,1):
   G=bole[tri(B['faces'],d)];lo=v.min(0);hi=v.max(0);G=G[np.all(G.max(1)>=lo-.05,axis=1)&np.all(G.min(1)<=hi+.05,axis=1)];t=time.monotonic();old=ns['closest'](v,G);oldtime+=time.monotonic()-t;t=time.monotonic();new=closest_spatial(v,G,ns['closest']);newtime+=time.monotonic()-t;assert all(np.array_equal(i,j)for i,j in zip(old,new)),(r['id'],d,[float(np.max(np.abs(i-j)))for i,j in zip(old,new)]);x['closest'].append(dict(fan=d,actual_old_triangles=len(G),all_original_indices_normals_points_byte_exact=True))
  report.append(x);print(r['id'],'exact local numerical equality',round(oldtime,3),round(newtime,3),flush=True)
 q=dict(scope='Exact numerical equivalence for actual seven source sheets and same original V702 source host, both fans, every original closest result and self contacts count identical. Native validation still required. No cap/predicate changes.',actual_old_source_hashes=[H(a),H(b)],actual_results=report,old_wall_s=oldtime,new_wall_s=newtime);out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='actual_results'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('one','six','out')];a=p.parse_args();main(a.one,a.six,a.out)
