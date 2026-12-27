"""Install exact bounded ring-lowering ordinary data derived from real raw
face samples in established juveniles. The native author's own shape
key interpolation uses the same linear date weights. No runtime solver."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','rhodo-table','cam-table','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
d={}
for p in a.rhodo_table,a.cam_table:
 q=json.loads(p.read_text());assert all(x['actual_unresolved_parent_only_samples']==0 and x['after_outside_grade_max_m']<=1e-8 and x['max_extra_ring_burial_m']<=.020 for x in q['root_face_constraint_receipts'])
 d[q['species']]={int(f):{tuple(map(int,k.split(','))):v for k,v in row.items()}for f,row in q['shape_frame_root_ring_translation_table'].items()}
 d[q['species']][57]={};d[q['species']][263]={}
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text();s=s.replace('import math,collections','import math,collections,bisect',1)
s=s.replace('TAU=math.tau','TAU=math.tau\n# Exact actual source ring corrections, emitter tables archived separately.\nBOUNDED_ROOT_GRADE_RING_TRANSLATION='+repr(d),1)
s=s.replace("self.cfg=cfg;self.axes=axes;self.rho=slug.startswith('rhodo');","self.cfg=cfg;self.axes=axes;self.slug=slug;self.rho=slug.startswith('rhodo');",1)
old="""  out=[]
  for i,k,j in self.descriptors:
   u=self.plans[i]['us'][k];theta=TAU*j/self.plans[i]['n'];q,x,y,r=cache[(i,k)];out.append(add(q,self.radial(i,u,theta,x,y,r)))
  return out"""
new="""  out=[]
  # Exact source correction is zero before f57 and from f263, linearly
  # interpolated from the actual native shape dates. This is a complete
  # root ring translation, not painted soil or selective vertex crumpling.
  extra={}
  if 57<frame<263:
   table=BOUNDED_ROOT_GRADE_RING_TRANSLATION[self.slug];fs=sorted(table)
   lo=max(0,bisect.bisect_right(fs,frame)-1);hi=min(len(fs)-1,lo+1);a,b=fs[lo],fs[hi]
   t=(frame-a)/(b-a) if b>a else 0.
   extra={key:table[a].get(key,0.)*(1-t)+table[b].get(key,0.)*t for key in set(table[a])|set(table[b])}
  for i,k,j in self.descriptors:
   u=self.plans[i]['us'][k];theta=TAU*j/self.plans[i]['n'];q,x,y,r=cache[(i,k)];p=add(q,self.radial(i,u,theta,x,y,r))
   dz=extra.get((i,k),0.)
   out.append((p[0],p[1],p[2]-dz) if dz else p)
  return out"""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3h genuine early ramification','V268R3h1 actual bounded root face grade, genuine early ramification').replace('Young-V268R3h.blend','Young-V268R3h1.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),actual_root_face_tables_sha256={a.rhodo_table.name:sha(a.rhodo_table),a.cam_table.name:sha(a.cam_table)},previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual source raw root face-grade data; age f65..262, maximum correction measured below 20mm, no topology/XY/non-root change. Mature from f263 exact. Independent interpolation/optics pending.'),indent=2,sort_keys=True)+'\n')
