"""Fresh V268R1 physical cambial support correction on the exact previous
prepared ordinary engine. Not a native execution. The first recovered graph
had 0.897/1.098 young child/parent radius peaks. Only newly appended
juvenile laterals' independent radial schedule is constrained by the
actual supporting parent ring's developing radius. Real old source paths,
adult geometry, root grade, branch seats and every organ clock unchanged.
"""
import argparse,hashlib,json,ast,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r-grounded-young-reconstruction-source'
PRE_PIN='ef7a8b6f2eef9e53d5d84ac3941c06fb38ac61fc49ec83ed4ea7fdbd5b62fc3e'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exactly(s,a,b):
 if s.count(a)!=1:raise RuntimeError('exact old source scope mismatch: '+a[:100])
 return s.replace(a,b,1)
def graph_patch(s):
 old="""def depth_fraction(a,f):
 if a.kind=='trunk':
  return eased(((1,.026),(35,.043),(65,.065),(85,.095),(115,.145),
    (140,.205),(180,.36),(205,.51),(a.end,.81),(365,.965),(720,1.)),f)
"""
 new="""def trunk_depth(f,end):
 return eased(((1,.026),(35,.043),(65,.065),(85,.095),(115,.145),
   (140,.205),(180,.36),(205,.51),(end,.81),(365,.965),(720,1.)),f)

def actual_parent_station_radius(a,f):
 r,base,length,end=a._living_parent_support
 front=eased(((1,.017),(36,.043),(60,.071),(85,.108),(115,.195),
   (140,.292),(180,.495),(205,.68),(235,.895),(end,1.)),f)
 taper_width=max(.008,min(.10,3*base/length))
 # Same actual Skin.positions advancing parent ring meristem taper; a
 # newly emerging lateral cannot have nearly the radius of the young host.
 d=trunk_depth(f,end)
 if front<.999999:d*=.09+.91*smooth((front-a.station)/taper_width)
 return r*d

def depth_fraction(a,f):
 if a.kind=='trunk':return trunk_depth(f,a.end)
 if hasattr(a,'_living_parent_support'):
  allowable=actual_parent_station_radius(a,f)*.46/a.radii[0]
  return min(prev.depth_fraction(a,f),allowable)
"""
 s=exactly(s,old,new)
 oldret=" return Axis(len(axes),0,station,1,P,radius,birth,birth+span,False,'wood')"
 newret=""" a=Axis(len(axes),0,station,1,P,radius,birth,birth+span,False,'wood')
 # Ephemeral graph-derived metadata, deterministically reconstructed from
 # the original parent metric path whenever the author/reopen calls graph.
 # The old dataclass/graph schema and actor identities are unchanged.
 a._living_parent_support=(r,parent.radii[0],extent(parent).length,parent.end)
 return a"""
 s=exactly(s,oldret,newret)
 needle="  early.append(dict(axis=a.id,host_station=a.station,birth=a.birth,full_wood=a.end,"
 s=exactly(s,needle,"""  ratios=[a.radii[0]*depth_fraction(a,q/4)/actual_parent_station_radius(a,q/4) for q in range(a.birth*4,365*4+1)]
  assert max(ratios)<=.46000000001
  early.append(dict(axis=a.id,actual_developing_collar_parent_radius_ratio_peak=max(ratios),
   actual_developing_collar_parent_radius_ratio_f115=a.radii[0]*depth_fraction(a,115)/actual_parent_station_radius(a,115),
   host_station=a.station,birth=a.birth,full_wood=a.end,""")
 return s
def main():
 p=argparse.ArgumentParser();p.add_argument('--previous-engine',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();src=a.previous_engine.resolve();out=a.output.resolve()
 ref=PRE/'prepared-source-hashes.json'
 if sha(ref)!=PRE_PIN:raise SystemExit('exact prior source manifest changed')
 old=json.loads(ref.read_text());pins=old['prepared_source_sha256']
 if out.exists():raise SystemExit('new additive source directory only')
 if not all(sha(src/n)==h for n,h in pins.items()):raise SystemExit('exact previous stage pin mismatch')
 out.mkdir(parents=True,exist_ok=False)
 for n,h in pins.items():
  p=out/n
  if n=='plant_graph.py':
   p.write_text(graph_patch((src/n).read_text()),encoding='utf-8')
  elif n=='author.py':
   s=(src/n).read_text()
   s=exactly(s,'Rhododendron-Arboreum-Grounded-Young-V268R.blend','Rhododendron-Arboreum-Grounded-Young-V268R1.blend')
   s=exactly(s,'Camellia-Japonica-Grounded-Young-V268R.blend','Camellia-Japonica-Grounded-Young-V268R1.blend')
   s=exactly(s,'Fresh V268R rooted young source reconstruction','Fresh V268R1 parent-supported rooted young source reconstruction')
   p.write_text(s,encoding='utf-8')
  else:shutil.copyfile(src/n,p)
  ast.parse(p.read_text(),filename=n)
 doc=dict(old);doc['scope']='Pure V268R1 recovery source: actual parent station coupled early lateral radial development, no native launch';doc['previous_prepared_source_manifest_sha256']=PRE_PIN
 doc['previous_prepared_source_sha256']=pins;doc['prepared_source_sha256']={n:sha(out/n) for n in pins}
 (out/'V268R1-source-stage.json').write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
 print(json.dumps(doc,indent=2,sort_keys=True))
if __name__=='__main__':main()
