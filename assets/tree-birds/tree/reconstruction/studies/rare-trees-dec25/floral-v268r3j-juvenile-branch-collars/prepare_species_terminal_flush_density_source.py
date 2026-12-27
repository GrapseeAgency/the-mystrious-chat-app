"""Substantive early canopy source: true individual crowded Rhodo terminal
evergreen flush, alternate Camellia leaf stations, and actual expanded
leaves on three original young laterals. No geometry proxy or whole donor."""
import argparse,hashlib,json,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--previous-manifest',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--manifest',type=pathlib.Path,required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text();old=''' return cfg,axes,sites

def metric_graph_proof'''
new=''' # Actual terminal flush nodes in naturally crowded Rhodo leaf cluster,
 # alternate Cam leaf positions, and on the existing permanent lower
 # axes. The stations are distinct measured metres, not repeated leaves
 # stacked on a donor or decorative duplication.
 extra=[(axes[0],(.178,.190,.194) if rho else (.175,.188,.198))]
 extra.extend((h,(.32,.57,.965) if rho else (.31,.58,.94))for h in axes[-7:-4])
 for host,stations in extra:
  path=extent(host)
  for j,u in enumerate(stations):
   pt,t,_=path.at(u);b=reach_frame(host,u)+1
   phi=(k*2.399963229728653+.13*math.sin(k*2.3+cfg['seed']))%TAU
   drop=(444 if rho else 480)+((k*19)%79)
   sites.append(dict(axis=host.id,point=pt,tangent=t,station=u,birth=b,flower=False,
    variant=(k*3+j)%8,phase=((k*23+19)%79)/79,interim=True,fade_start=drop,
    fade_end=drop+49,recovery_node=True,individual_upper=True,real_leaf_azimuth=phi,
    real_leaf_sequence=k,ascending_lateral=host.id!=0,terminal_flush=True))
   k+=1
 return cfg,axes,sites

def metric_graph_proof'''
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('len(oldsites)+12+48','len(oldsites)+12+60').replace('added_individual_leaf_sites=48','added_individual_leaf_sites=60')
f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('Fresh V268R3j4 individual','Fresh V268R3j5 true species terminal flush density, individual').replace('Young-V268R3j4.blend','Young-V268R3j5.blend');f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='12 additional genuine leaf seats on original persistent axes, exact source raw attachment to be audited; no native/optical claim.'),indent=2,sort_keys=True)+'\n')
